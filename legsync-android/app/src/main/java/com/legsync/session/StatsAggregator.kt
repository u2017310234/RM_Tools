package com.legsync.session

import kotlin.math.max
import kotlin.math.min

/**
 * Aggregates statistics during a session.
 * Pure Kotlin - no Android dependencies.
 */
class StatsAggregator {
    
    private var freqSum = 0.0
    private var freqCount = 0
    private var freqMin: Double? = null
    private var freqMax: Double? = null
    
    private var stabilitySum = 0.0
    private var stabilityCount = 0
    
    private var confidenceSum = 0.0
    private var confidenceCount = 0
    
    /**
     * Add a frequency reading.
     */
    fun addFrequency(freqHz: Double?) {
        if (freqHz == null) return
        
        freqSum += freqHz
        freqCount++
        
        freqMin = freqMin?.let { min(it, freqHz) } ?: freqHz
        freqMax = freqMax?.let { max(it, freqHz) } ?: freqHz
    }
    
    /**
     * Add a stability reading.
     */
    fun addStability(stability: Double) {
        stabilitySum += stability
        stabilityCount++
    }
    
    /**
     * Add a confidence reading.
     */
    fun addConfidence(confidence: Double) {
        confidenceSum += confidence
        confidenceCount++
    }
    
    /**
     * Get average frequency.
     */
    fun getAvgFrequency(): Double? {
        return if (freqCount > 0) freqSum / freqCount else null
    }
    
    /**
     * Get minimum frequency.
     */
    fun getMinFrequency(): Double? = freqMin
    
    /**
     * Get maximum frequency.
     */
    fun getMaxFrequency(): Double? = freqMax
    
    /**
     * Get average stability.
     */
    fun getAvgStability(): Double {
        return if (stabilityCount > 0) stabilitySum / stabilityCount else 0.0
    }
    
    /**
     * Get average confidence.
     */
    fun getAvgConfidence(): Double {
        return if (confidenceCount > 0) confidenceSum / confidenceCount else 0.0
    }
    
    /**
     * Get total reading count.
     */
    fun getReadingCount(): Int = freqCount
    
    /**
     * Reset all statistics.
     */
    fun reset() {
        freqSum = 0.0
        freqCount = 0
        freqMin = null
        freqMax = null
        stabilitySum = 0.0
        stabilityCount = 0
        confidenceSum = 0.0
        confidenceCount = 0
    }
    
    /**
     * Get a summary of the aggregated stats.
     */
    fun getSummary(): StatsSummary {
        return StatsSummary(
            avgFreqHz = getAvgFrequency(),
            minFreqHz = freqMin,
            maxFreqHz = freqMax,
            avgStability = getAvgStability(),
            avgConfidence = getAvgConfidence(),
            readingCount = freqCount
        )
    }
    
    data class StatsSummary(
        val avgFreqHz: Double?,
        val minFreqHz: Double?,
        val maxFreqHz: Double?,
        val avgStability: Double,
        val avgConfidence: Double,
        val readingCount: Int
    )
}
