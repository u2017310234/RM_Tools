package com.legsync.ui

/**
 * UI events from user interactions.
 */
sealed class UiEvent {
    // Onboarding
    object CompleteOnboarding : UiEvent()
    
    // Calibration
    object StartCalibration : UiEvent()
    object CancelCalibration : UiEvent()
    object RetryCalibration : UiEvent()
    object AcceptCalibration : UiEvent()
    
    // Session control
    object StartSession : UiEvent()
    object StopSession : UiEvent()
    object SaveSession : UiEvent()
    object DiscardSession : UiEvent()
    
    // Session settings
    data class SetMode(val mode: com.legsync.session.SessionMode) : UiEvent()
    data class SetNoiseType(val type: com.legsync.audio.NoiseGenerator.NoiseType) : UiEvent()
    data class SetModType(val type: com.legsync.audio.AudioEngineManager.ModulationType) : UiEvent()
    data class SetVolume(val volume: Float) : UiEvent()
    data class SetModDepth(val depth: Float) : UiEvent()
    
    // Ratings
    data class SetFocusRating(val rating: Int) : UiEvent()
    data class SetComfortRating(val rating: Int) : UiEvent()
    
    // Settings
    data class ToggleBpmDisplay(val show: Boolean) : UiEvent()
    data class SetSampleRate(val hz: Int) : UiEvent()
    data class SetGuideOffset(val percent: Int) : UiEvent()
    data class SetMaxVolume(val volume: Float) : UiEvent()
    data class ToggleAutoDowngrade(val enabled: Boolean) : UiEvent()
    data class ToggleDebugOverlay(val enabled: Boolean) : UiEvent()
    
    // Navigation
    object NavigateToHistory : UiEvent()
    object NavigateToSettings : UiEvent()
    object NavigateBack : UiEvent()
    
    // History
    data class DeleteSession(val id: String) : UiEvent()
    object ClearHistory : UiEvent()
}
