package com.legsync.detection

/**
 * State of the leg shake detection system.
 */
enum class DetectionState {
    /** Initial state, not started */
    IDLE,
    
    /** Calibration phase - determining primary axis and signal characteristics */
    CALIBRATING,
    
    /** Actively tracking leg shake with good confidence */
    TRACKING,
    
    /** Low confidence - possibly stopped shaking or signal weak */
    LOW_CONFIDENCE,
    
    /** Paused due to large motion (walking, large movements) */
    PAUSED_DUE_TO_MOTION
}
