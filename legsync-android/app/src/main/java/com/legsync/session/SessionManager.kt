package com.legsync.session

import com.legsync.audio.AudioEngineManager
import com.legsync.audio.NoiseGenerator
import com.legsync.data.SessionRecordEntity
import com.legsync.data.SessionRepository
import com.legsync.detection.DetectionOutput
import java.util.UUID

/**
 * Session mode types.
 */
enum class SessionMode {
    MIRROR,     // Direct frequency mapping
    STABILIZE,  // EMA-smoothed frequency
    GUIDE       // Slightly adjusted frequency to encourage change
}

/**
 * Manages a single session lifecycle.
 * Coordinates between detection, audio, and data storage.
 */
class SessionManager(
    private val repository: SessionRepository
) {
    
    // Session state
    private var sessionId: String? = null
    private var startTimeMs: Long = 0
    private var endTimeMs: Long = 0
    
    // Current settings
    var mode: SessionMode = SessionMode.MIRROR
    var noiseType: NoiseGenerator.NoiseType = NoiseGenerator.NoiseType.WHITE
    var modType: AudioEngineManager.ModulationType = AudioEngineManager.ModulationType.AM
    
    // Stats aggregator
    private val statsAggregator = StatsAggregator()
    
    // Ratings (set before save)
    var ratingFocus: Int? = null
    var ratingComfort: Int? = null
    
    // Guide mode offset
    var guideOffset: Float = -0.05f  // Default -5%
    
    // Running state
    var isRunning: Boolean = false
        private set
    
    /**
     * Start a new session.
     */
    fun startSession() {
        sessionId = UUID.randomUUID().toString()
        startTimeMs = System.currentTimeMillis()
        statsAggregator.reset()
        ratingFocus = null
        ratingComfort = null
        isRunning = true
    }
    
    /**
     * Stop the current session.
     */
    fun stopSession() {
        endTimeMs = System.currentTimeMillis()
        isRunning = false
    }
    
    /**
     * Process a detection output, updating stats.
     * @return The adjusted frequency for audio (based on mode)
     */
    fun processDetection(output: DetectionOutput): Double? {
        if (!isRunning) return null
        
        // Add to aggregator
        statsAggregator.addFrequency(output.freqHz)
        statsAggregator.addStability(output.stability)
        statsAggregator.addConfidence(output.confidence)
        
        // Calculate adjusted frequency based on mode
        return when (mode) {
            SessionMode.MIRROR -> output.freqHz
            SessionMode.STABILIZE -> {
                // The FrequencyEstimator already provides EMA-smoothed freq
                output.freqHz
            }
            SessionMode.GUIDE -> {
                // Apply offset to encourage frequency change
                output.freqHz?.let { it * (1 + guideOffset) }
            }
        }
    }
    
    /**
     * Get session duration in seconds.
     */
    fun getDurationSec(): Double {
        val end = if (isRunning) System.currentTimeMillis() else endTimeMs
        return (end - startTimeMs) / 1000.0
    }
    
    /**
     * Get current session summary.
     */
    fun getSummary(): SessionSummary {
        val stats = statsAggregator.getSummary()
        return SessionSummary(
            durationSec = getDurationSec(),
            avgFreqHz = stats.avgFreqHz,
            minFreqHz = stats.minFreqHz,
            maxFreqHz = stats.maxFreqHz,
            avgStability = stats.avgStability,
            avgConfidence = stats.avgConfidence,
            mode = mode,
            noiseType = noiseType,
            modType = modType
        )
    }
    
    /**
     * Save the session to the database.
     */
    suspend fun saveSession(): SessionRecordEntity {
        val summary = getSummary()
        
        val entity = SessionRecordEntity(
            id = sessionId ?: UUID.randomUUID().toString(),
            startAt = startTimeMs,
            endAt = endTimeMs,
            durationSec = summary.durationSec,
            mode = mode.name,
            noiseType = noiseType.name,
            modType = modType.name,
            avgFreqHz = summary.avgFreqHz,
            minFreqHz = summary.minFreqHz,
            maxFreqHz = summary.maxFreqHz,
            avgStability = summary.avgStability,
            avgConfidence = summary.avgConfidence,
            ratingFocus = ratingFocus,
            ratingComfort = ratingComfort
        )
        
        repository.saveSession(entity)
        return entity
    }
    
    /**
     * Reset session state without saving.
     */
    fun reset() {
        sessionId = null
        startTimeMs = 0
        endTimeMs = 0
        statsAggregator.reset()
        ratingFocus = null
        ratingComfort = null
        isRunning = false
    }
    
    data class SessionSummary(
        val durationSec: Double,
        val avgFreqHz: Double?,
        val minFreqHz: Double?,
        val maxFreqHz: Double?,
        val avgStability: Double,
        val avgConfidence: Double,
        val mode: SessionMode,
        val noiseType: NoiseGenerator.NoiseType,
        val modType: AudioEngineManager.ModulationType
    )
}
