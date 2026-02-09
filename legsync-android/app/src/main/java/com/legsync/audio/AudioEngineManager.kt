package com.legsync.audio

import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioManager
import android.media.AudioTrack
import com.legsync.Defaults
import kotlinx.coroutines.*
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicReference
import kotlin.math.PI
import kotlin.math.sin

/**
 * Manages audio generation and playback with modulation.
 * 
 * Generates continuous noise and applies amplitude modulation (AM) or gating
 * synchronized to the leg shake frequency.
 */
class AudioEngineManager {
    
    enum class ModulationType {
        AM,     // Amplitude modulation
        GATE    // Gated pulses with attack/decay envelope
    }
    
    // Audio configuration
    private var sampleRate = Defaults.AUDIO_SAMPLE_RATE
    private var bufferSize = 0
    private var audioTrack: AudioTrack? = null
    
    // Playback state
    private val isPlaying = AtomicBoolean(false)
    private var audioJob: Job? = null
    private val scope = CoroutineScope(Dispatchers.Default + SupervisorJob())
    
    // Audio parameters (atomic for thread safety)
    private val volumeAtomic = AtomicReference(0.5f)
    private val noiseTypeAtomic = AtomicReference(NoiseGenerator.NoiseType.WHITE)
    private val modTypeAtomic = AtomicReference(ModulationType.AM)
    private val modDepthAtomic = AtomicReference(Defaults.MOD_DEPTH_DEFAULT.toFloat())
    private val targetFreqAtomic = AtomicReference(2.0f)  // Hz
    
    // Fade state
    private val isFadingOut = AtomicBoolean(false)
    private val isFadingIn = AtomicBoolean(false)
    private val isPaused = AtomicBoolean(false)
    
    // Noise generator
    private val noiseGenerator = NoiseGenerator()
    
    // Phase for modulation
    private var phase = 0.0
    
    // Frequency ramping for smooth transitions
    private var currentFreq = 2.0f
    private var targetFreq = 2.0f
    private val freqRampSamples = (sampleRate * 0.15).toInt()  // 150ms ramp
    
    // Fade parameters
    private val fadeSamples = (sampleRate * Defaults.FADE_MS / 1000.0).toInt()
    private var fadeProgress = 0
    private var fadeMultiplier = 1.0f
    
    // Gate envelope state
    private var gateEnvelope = 0.0f
    private var gatePhase = 0.0
    private val attackSamples = (sampleRate * 0.010).toInt()  // 10ms attack
    private val decaySamples = (sampleRate * 0.080).toInt()   // 80ms decay
    private var gateState = GateState.OFF
    
    private enum class GateState { OFF, ATTACK, SUSTAIN, DECAY }
    
    /**
     * Initialize the audio engine.
     * @return true if initialization successful
     */
    fun initialize(): Boolean {
        try {
            // Try preferred sample rate, fallback if not supported
            sampleRate = if (isNativeSampleRateSupported(Defaults.AUDIO_SAMPLE_RATE)) {
                Defaults.AUDIO_SAMPLE_RATE
            } else {
                Defaults.AUDIO_SAMPLE_RATE_FALLBACK
            }
            
            val channelConfig = AudioFormat.CHANNEL_OUT_MONO
            val audioFormat = AudioFormat.ENCODING_PCM_FLOAT
            
            val minBufferSize = AudioTrack.getMinBufferSize(sampleRate, channelConfig, audioFormat)
            bufferSize = minBufferSize * 2  // Double for stability
            
            audioTrack = AudioTrack.Builder()
                .setAudioAttributes(
                    AudioAttributes.Builder()
                        .setUsage(AudioAttributes.USAGE_MEDIA)
                        .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                        .build()
                )
                .setAudioFormat(
                    AudioFormat.Builder()
                        .setEncoding(audioFormat)
                        .setSampleRate(sampleRate)
                        .setChannelMask(channelConfig)
                        .build()
                )
                .setBufferSizeInBytes(bufferSize * 4)  // 4 bytes per float
                .setTransferMode(AudioTrack.MODE_STREAM)
                .build()
            
            return true
        } catch (e: Exception) {
            e.printStackTrace()
            return false
        }
    }
    
    /**
     * Start audio playback.
     */
    fun start() {
        if (isPlaying.get()) return
        
        if (audioTrack == null) {
            if (!initialize()) return
        }
        
        isPlaying.set(true)
        isPaused.set(false)
        fadeMultiplier = 1.0f
        
        audioTrack?.play()
        
        // Start audio generation in background
        audioJob = scope.launch {
            generateAudio()
        }
    }
    
    /**
     * Stop audio playback.
     */
    fun stop() {
        isPlaying.set(false)
        audioJob?.cancel()
        audioJob = null
        
        audioTrack?.stop()
        audioTrack?.flush()
    }
    
    /**
     * Release audio resources.
     */
    fun release() {
        stop()
        audioTrack?.release()
        audioTrack = null
        scope.cancel()
    }
    
    /**
     * Set the master volume.
     * @param volume Volume level 0.0 to 1.0
     */
    fun setVolume(volume: Float) {
        volumeAtomic.set(volume.coerceIn(0f, 1f))
    }
    
    /**
     * Set the noise type.
     */
    fun setNoiseType(type: NoiseGenerator.NoiseType) {
        noiseTypeAtomic.set(type)
    }
    
    /**
     * Set the modulation type.
     */
    fun setModulationType(type: ModulationType) {
        modTypeAtomic.set(type)
    }
    
    /**
     * Set the modulation depth.
     * @param depth Modulation depth 0.0 to 1.0
     */
    fun setModDepth(depth: Float) {
        modDepthAtomic.set(depth.coerceIn(0f, 1f))
    }
    
    /**
     * Set the target modulation frequency.
     * The frequency will ramp smoothly to avoid pops/clicks.
     * @param freqHz Target frequency in Hz
     */
    fun setTargetFrequencyHz(freqHz: Double) {
        targetFreqAtomic.set(freqHz.toFloat().coerceIn(0.5f, 10f))
    }
    
    /**
     * Fade out and pause modulation.
     */
    fun fadeOutAndPause() {
        if (isPaused.get() || isFadingOut.get()) return
        
        isFadingOut.set(true)
        isFadingIn.set(false)
        fadeProgress = 0
    }
    
    /**
     * Fade in and resume modulation.
     */
    fun fadeInAndResume() {
        if (!isPaused.get() && !isFadingOut.get()) return
        
        isFadingIn.set(true)
        isFadingOut.set(false)
        isPaused.set(false)
        fadeProgress = 0
    }
    
    // --- Private methods ---
    
    private suspend fun generateAudio() = withContext(Dispatchers.Default) {
        val buffer = FloatArray(bufferSize / 4)  // Samples count
        
        while (isPlaying.get() && isActive) {
            // Fill buffer
            for (i in buffer.indices) {
                buffer[i] = generateSample()
            }
            
            // Write to audio track
            audioTrack?.write(buffer, 0, buffer.size, AudioTrack.WRITE_BLOCKING)
        }
    }
    
    private fun generateSample(): Float {
        // Get current parameters
        val volume = volumeAtomic.get()
        val noiseType = noiseTypeAtomic.get()
        val modType = modTypeAtomic.get()
        val modDepth = modDepthAtomic.get()
        targetFreq = targetFreqAtomic.get()
        
        // Smooth frequency ramping
        if (currentFreq != targetFreq) {
            val rampSpeed = (targetFreq - currentFreq) / freqRampSamples
            currentFreq += rampSpeed
            if (kotlin.math.abs(currentFreq - targetFreq) < 0.001f) {
                currentFreq = targetFreq
            }
        }
        
        // Generate noise sample
        val noise = noiseGenerator.sample(noiseType)
        
        // Calculate envelope based on modulation type
        val envelope = when (modType) {
            ModulationType.AM -> calculateAmEnvelope(modDepth)
            ModulationType.GATE -> calculateGateEnvelope(modDepth)
        }
        
        // Apply envelope to noise
        var sample = noise * envelope * volume
        
        // Handle fading
        sample = applyFade(sample)
        
        // Update phase
        phase += 2.0 * PI * currentFreq / sampleRate
        if (phase > 2.0 * PI) {
            phase -= 2.0 * PI
        }
        
        return sample.coerceIn(-1f, 1f)
    }
    
    private fun calculateAmEnvelope(depth: Float): Float {
        // AM: envelope = (1 - depth) + depth * 0.5 * (1 + sin(phase))
        val sinValue = sin(phase).toFloat()
        return (1f - depth) + depth * 0.5f * (1f + sinValue)
    }
    
    private fun calculateGateEnvelope(depth: Float): Float {
        // Detect phase crossing zero (positive going)
        val prevPhase = gatePhase
        gatePhase = phase
        
        // Trigger on positive zero crossing
        if (prevPhase > PI && gatePhase < PI) {
            // Phase wrapped - trigger gate
            gateState = GateState.ATTACK
            gateEnvelope = 0f
        }
        
        // Update gate envelope
        when (gateState) {
            GateState.OFF -> {
                gateEnvelope = 0f
            }
            GateState.ATTACK -> {
                gateEnvelope += 1f / attackSamples
                if (gateEnvelope >= 1f) {
                    gateEnvelope = 1f
                    gateState = GateState.SUSTAIN
                }
            }
            GateState.SUSTAIN -> {
                // Very short sustain, immediately go to decay
                gateState = GateState.DECAY
            }
            GateState.DECAY -> {
                gateEnvelope -= 1f / decaySamples
                if (gateEnvelope <= 0f) {
                    gateEnvelope = 0f
                    gateState = GateState.OFF
                }
            }
        }
        
        // Apply depth: full envelope when depth=1, constant 1 when depth=0
        return (1f - depth) + depth * gateEnvelope
    }
    
    private fun applyFade(sample: Float): Float {
        if (isFadingOut.get()) {
            fadeProgress++
            fadeMultiplier = 1f - (fadeProgress.toFloat() / fadeSamples)
            if (fadeProgress >= fadeSamples) {
                fadeMultiplier = 0f
                isFadingOut.set(false)
                isPaused.set(true)
            }
        } else if (isFadingIn.get()) {
            fadeProgress++
            fadeMultiplier = fadeProgress.toFloat() / fadeSamples
            if (fadeProgress >= fadeSamples) {
                fadeMultiplier = 1f
                isFadingIn.set(false)
            }
        } else if (isPaused.get()) {
            fadeMultiplier = 0f
        }
        
        return sample * fadeMultiplier
    }
    
    private fun isNativeSampleRateSupported(sampleRate: Int): Boolean {
        return try {
            val minBufferSize = AudioTrack.getMinBufferSize(
                sampleRate,
                AudioFormat.CHANNEL_OUT_MONO,
                AudioFormat.ENCODING_PCM_FLOAT
            )
            minBufferSize > 0
        } catch (e: Exception) {
            false
        }
    }
}
