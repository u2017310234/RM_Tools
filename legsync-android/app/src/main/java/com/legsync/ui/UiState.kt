package com.legsync.ui

import com.legsync.audio.AudioEngineManager
import com.legsync.audio.NoiseGenerator
import com.legsync.detection.DetectionOutput
import com.legsync.detection.DetectionState
import com.legsync.session.SessionMode

/**
 * App-wide session state.
 */
enum class AppSessionState {
    IDLE,
    CALIBRATING,
    RUNNING,
    STOPPING,
    SHOWING_SUMMARY
}

/**
 * Main UI state for the app.
 */
data class UiState(
    // App state
    val appState: AppSessionState = AppSessionState.IDLE,
    val hasCompletedOnboarding: Boolean = false,
    
    // Calibration
    val calibrationProgress: Float = 0f,
    val calibrationRms: Float = 0f,
    val calibrationPeriodicity: Float = 0f,
    val calibrationResult: CalibrationUiResult? = null,
    
    // Session
    val mode: SessionMode = SessionMode.MIRROR,
    val noiseType: NoiseGenerator.NoiseType = NoiseGenerator.NoiseType.WHITE,
    val modType: AudioEngineManager.ModulationType = AudioEngineManager.ModulationType.AM,
    val volume: Float = 0.5f,
    val modDepth: Float = 0.6f,
    
    // Detection
    val detectionState: DetectionState = DetectionState.IDLE,
    val currentFreqHz: Double? = null,
    val stability: Double = 0.0,
    val confidence: Double = 0.0,
    
    // Display preferences
    val showBpm: Boolean = false,
    
    // Session summary
    val sessionSummary: SessionSummaryUi? = null,
    val sessionDurationSec: Double = 0.0,
    
    // Ratings
    val ratingFocus: Int = 3,
    val ratingComfort: Int = 3,
    
    // Settings
    val settings: SettingsState = SettingsState(),
    
    // Debug
    val showDebugOverlay: Boolean = false,
    val debugInfo: DetectionOutput.DebugInfo? = null
)

/**
 * Calibration result for UI display.
 */
data class CalibrationUiResult(
    val success: Boolean,
    val message: String,
    val primaryAxis: String
)

/**
 * Session summary for display.
 */
data class SessionSummaryUi(
    val durationSec: Double,
    val avgFreqHz: Double?,
    val minFreqHz: Double?,
    val maxFreqHz: Double?,
    val avgStability: Double,
    val avgConfidence: Double,
    val mode: String
)

/**
 * Settings state.
 */
data class SettingsState(
    val showBpm: Boolean = false,
    val sampleRateHz: Int = 50,
    val guideOffsetPercent: Int = -5,  // -10 to +10
    val maxVolume: Float = 1.0f,
    val autoDowngradeEnabled: Boolean = true,
    val debugOverlayEnabled: Boolean = false
)
