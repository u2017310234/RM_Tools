package com.legsync.detection

/**
 * Output from the frequency detection algorithm.
 * Pure data class, no Android dependencies.
 */
data class DetectionOutput(
    /** Estimated frequency in Hz. Null if no periodic signal detected. */
    val freqHz: Double?,
    
    /** Stability of the frequency (0-1). Higher = more stable period. */
    val stability: Double,
    
    /** Confidence in the detection (0-1). Higher = more reliable. */
    val confidence: Double,
    
    /** Current detection state */
    val state: DetectionState,
    
    // Debug info
    val debugInfo: DebugInfo? = null
) {
    /**
     * Get frequency in BPM (beats per minute).
     */
    fun freqBpm(): Double? = freqHz?.let { it * 60.0 }
    
    /**
     * Check if tracking is active with good confidence.
     */
    fun isTracking(): Boolean = state == DetectionState.TRACKING && freqHz != null
    
    data class DebugInfo(
        val selectedAxis: String,
        val rms: Double,
        val threshold: Double,
        val peakCount: Int,
        val rawFreq: Double?,
        val smoothFreq: Double?
    )
}
