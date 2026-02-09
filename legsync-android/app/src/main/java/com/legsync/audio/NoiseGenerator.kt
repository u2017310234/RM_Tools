package com.legsync.audio

import kotlin.random.Random

/**
 * Generates noise samples for audio playback.
 * Pure Kotlin - no Android dependencies.
 */
class NoiseGenerator {
    
    enum class NoiseType {
        WHITE,
        PINK,   // Future
        BROWN   // Future
    }
    
    // Pink noise state (for future use)
    private var pinkB0 = 0.0
    private var pinkB1 = 0.0
    private var pinkB2 = 0.0
    private var pinkB3 = 0.0
    private var pinkB4 = 0.0
    private var pinkB5 = 0.0
    private var pinkB6 = 0.0
    
    // Brown noise state (for future use)
    private var brownLast = 0.0
    
    /**
     * Generate a single white noise sample.
     * @return Sample value in range [-1.0, 1.0]
     */
    fun whiteNoiseSample(): Float {
        return (Random.nextFloat() * 2f - 1f)
    }
    
    /**
     * Generate a single pink noise sample using Voss-McCartney algorithm.
     * @return Sample value in range [-1.0, 1.0]
     */
    fun pinkNoiseSample(): Float {
        val white = Random.nextDouble() * 2.0 - 1.0
        
        pinkB0 = 0.99886 * pinkB0 + white * 0.0555179
        pinkB1 = 0.99332 * pinkB1 + white * 0.0750759
        pinkB2 = 0.96900 * pinkB2 + white * 0.1538520
        pinkB3 = 0.86650 * pinkB3 + white * 0.3104856
        pinkB4 = 0.55000 * pinkB4 + white * 0.5329522
        pinkB5 = -0.7616 * pinkB5 - white * 0.0168980
        
        val pink = pinkB0 + pinkB1 + pinkB2 + pinkB3 + pinkB4 + pinkB5 + pinkB6 + white * 0.5362
        pinkB6 = white * 0.115926
        
        // Normalize to [-1, 1] range
        return (pink / 10.0).coerceIn(-1.0, 1.0).toFloat()
    }
    
    /**
     * Generate a single brown (red) noise sample.
     * @return Sample value in range [-1.0, 1.0]
     */
    fun brownNoiseSample(): Float {
        val white = Random.nextDouble() * 2.0 - 1.0
        brownLast = (brownLast + 0.02 * white) / 1.02
        return (brownLast * 3.5).coerceIn(-1.0, 1.0).toFloat()
    }
    
    /**
     * Generate a noise sample of the specified type.
     */
    fun sample(type: NoiseType): Float = when (type) {
        NoiseType.WHITE -> whiteNoiseSample()
        NoiseType.PINK -> pinkNoiseSample()
        NoiseType.BROWN -> brownNoiseSample()
    }
    
    /**
     * Reset internal state (useful when switching noise types).
     */
    fun reset() {
        pinkB0 = 0.0
        pinkB1 = 0.0
        pinkB2 = 0.0
        pinkB3 = 0.0
        pinkB4 = 0.0
        pinkB5 = 0.0
        pinkB6 = 0.0
        brownLast = 0.0
    }
}
