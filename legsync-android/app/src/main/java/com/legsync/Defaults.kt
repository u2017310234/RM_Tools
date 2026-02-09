package com.legsync

/**
 * Default configuration values for LegSync.
 * All tunable parameters in one place.
 */
object Defaults {
    // Sensor sampling
    const val SAMPLE_RATE_HZ = 50
    const val SAMPLE_RATE_HIGH_HZ = 100
    
    // Frequency detection
    const val MIN_FREQ_HZ = 0.8
    const val MAX_FREQ_HZ = 8.0
    const val PEAK_THRESHOLD_K = 1.2
    const val MIN_PEAK_INTERVAL_SEC = 0.12
    
    // Smoothing
    const val STABILIZE_ALPHA = 0.2
    
    // Confidence thresholds
    const val CONFIDENCE_LOW = 0.35
    const val CONFIDENCE_HIGH = 0.6
    
    // Audio
    const val AUDIO_SAMPLE_RATE = 48000
    const val AUDIO_SAMPLE_RATE_FALLBACK = 44100
    const val FADE_MS = 200
    const val MOD_DEPTH_DEFAULT = 0.6
    
    // Guide mode
    const val GUIDE_OFFSET_DEFAULT = -0.05  // -5%
    
    // Calibration
    const val CALIBRATION_DURATION_SEC = 10
    
    // State machine timing
    const val LOW_CONFIDENCE_TRIGGER_MS = 500L
    const val HIGH_CONFIDENCE_TRIGGER_MS = 700L
}
