package com.legsync.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.legsync.Defaults
import com.legsync.audio.AudioEngineManager
import com.legsync.audio.NoiseGenerator
import com.legsync.data.SessionRecordEntity
import com.legsync.data.SessionRepository
import com.legsync.detection.DetectionState
import com.legsync.detection.FrequencyEstimator
import com.legsync.sensor.SensorService
import com.legsync.session.SessionManager
import com.legsync.session.SessionMode
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.*

/**
 * Main ViewModel for the LegSync app.
 * Coordinates between sensor, detection, audio, and UI.
 */
class MainViewModel(
    application: Application,
    private val sensorService: SensorService,
    private val audioEngine: AudioEngineManager,
    private val sessionManager: SessionManager,
    private val repository: SessionRepository
) : AndroidViewModel(application) {
    
    // UI State
    private val _uiState = MutableStateFlow(UiState())
    val uiState: StateFlow<UiState> = _uiState.asStateFlow()
    
    // History
    private val _history = MutableStateFlow<List<SessionRecordEntity>>(emptyList())
    val history: StateFlow<List<SessionRecordEntity>> = _history.asStateFlow()
    
    // Frequency estimator
    private var frequencyEstimator = createEstimator()
    
    // Jobs
    private var calibrationJob: Job? = null
    private var sessionJob: Job? = null
    private var durationJob: Job? = null
    
    init {
        // Load history
        viewModelScope.launch {
            repository.getAllSessions().collect { sessions ->
                _history.value = sessions
            }
        }
        
        // Initialize audio engine
        audioEngine.initialize()
    }
    
    /**
     * Handle UI events.
     */
    fun onEvent(event: UiEvent) {
        when (event) {
            // Onboarding
            is UiEvent.CompleteOnboarding -> {
                _uiState.update { it.copy(hasCompletedOnboarding = true) }
            }
            
            // Calibration
            is UiEvent.StartCalibration -> startCalibration()
            is UiEvent.CancelCalibration -> cancelCalibration()
            is UiEvent.RetryCalibration -> startCalibration()
            is UiEvent.AcceptCalibration -> {
                _uiState.update { it.copy(appState = AppSessionState.IDLE) }
            }
            
            // Session control
            is UiEvent.StartSession -> startSession()
            is UiEvent.StopSession -> stopSession()
            is UiEvent.SaveSession -> saveSession()
            is UiEvent.DiscardSession -> discardSession()
            
            // Session settings
            is UiEvent.SetMode -> {
                sessionManager.mode = event.mode
                _uiState.update { it.copy(mode = event.mode) }
            }
            is UiEvent.SetNoiseType -> {
                sessionManager.noiseType = event.type
                audioEngine.setNoiseType(event.type)
                _uiState.update { it.copy(noiseType = event.type) }
            }
            is UiEvent.SetModType -> {
                sessionManager.modType = event.type
                audioEngine.setModulationType(event.type)
                _uiState.update { it.copy(modType = event.type) }
            }
            is UiEvent.SetVolume -> {
                val maxVol = _uiState.value.settings.maxVolume
                val clampedVol = event.volume.coerceIn(0f, maxVol)
                audioEngine.setVolume(clampedVol)
                _uiState.update { it.copy(volume = clampedVol) }
            }
            is UiEvent.SetModDepth -> {
                audioEngine.setModDepth(event.depth)
                _uiState.update { it.copy(modDepth = event.depth) }
            }
            
            // Ratings
            is UiEvent.SetFocusRating -> {
                sessionManager.ratingFocus = event.rating
                _uiState.update { it.copy(ratingFocus = event.rating) }
            }
            is UiEvent.SetComfortRating -> {
                sessionManager.ratingComfort = event.rating
                _uiState.update { it.copy(ratingComfort = event.rating) }
            }
            
            // Settings
            is UiEvent.ToggleBpmDisplay -> {
                _uiState.update { 
                    it.copy(
                        showBpm = event.show,
                        settings = it.settings.copy(showBpm = event.show)
                    )
                }
            }
            is UiEvent.SetSampleRate -> {
                _uiState.update {
                    it.copy(settings = it.settings.copy(sampleRateHz = event.hz))
                }
                frequencyEstimator = createEstimator()
            }
            is UiEvent.SetGuideOffset -> {
                sessionManager.guideOffset = event.percent / 100f
                _uiState.update {
                    it.copy(settings = it.settings.copy(guideOffsetPercent = event.percent))
                }
            }
            is UiEvent.SetMaxVolume -> {
                _uiState.update {
                    it.copy(settings = it.settings.copy(maxVolume = event.volume))
                }
            }
            is UiEvent.ToggleAutoDowngrade -> {
                _uiState.update {
                    it.copy(settings = it.settings.copy(autoDowngradeEnabled = event.enabled))
                }
            }
            is UiEvent.ToggleDebugOverlay -> {
                _uiState.update {
                    it.copy(
                        showDebugOverlay = event.enabled,
                        settings = it.settings.copy(debugOverlayEnabled = event.enabled)
                    )
                }
            }
            
            // History
            is UiEvent.DeleteSession -> {
                viewModelScope.launch {
                    repository.deleteSession(event.id)
                }
            }
            is UiEvent.ClearHistory -> {
                viewModelScope.launch {
                    repository.clearAllSessions()
                }
            }
            
            // Navigation handled by NavController
            else -> {}
        }
    }
    
    private fun createEstimator(): FrequencyEstimator {
        return FrequencyEstimator(
            sampleRateHz = _uiState.value.settings.sampleRateHz,
            minFreqHz = Defaults.MIN_FREQ_HZ,
            maxFreqHz = Defaults.MAX_FREQ_HZ
        )
    }
    
    private fun startCalibration() {
        calibrationJob?.cancel()
        
        _uiState.update {
            it.copy(
                appState = AppSessionState.CALIBRATING,
                calibrationProgress = 0f,
                calibrationResult = null
            )
        }
        
        frequencyEstimator.reset()
        frequencyEstimator.startCalibration()
        
        val sampleRate = _uiState.value.settings.sampleRateHz
        sensorService.start(sampleRate)
        
        calibrationJob = viewModelScope.launch {
            val calibrationDurationMs = 10_000L
            val startTime = System.currentTimeMillis()
            
            // Collect samples for calibration
            launch {
                sensorService.samples.collect { sample ->
                    frequencyEstimator.processSample(
                        sample, 
                        sensorService.isUsingLinearAcceleration
                    )
                }
            }
            
            // Update progress
            while (System.currentTimeMillis() - startTime < calibrationDurationMs) {
                val progress = (System.currentTimeMillis() - startTime).toFloat() / calibrationDurationMs
                _uiState.update { it.copy(calibrationProgress = progress) }
                delay(100)
            }
            
            // End calibration
            sensorService.stop()
            val result = frequencyEstimator.endCalibration()
            
            _uiState.update {
                it.copy(
                    calibrationProgress = 1f,
                    calibrationResult = CalibrationUiResult(
                        success = result.success,
                        message = result.message,
                        primaryAxis = result.primaryAxis.name
                    )
                )
            }
        }
    }
    
    private fun cancelCalibration() {
        calibrationJob?.cancel()
        sensorService.stop()
        frequencyEstimator.reset()
        _uiState.update { it.copy(appState = AppSessionState.IDLE) }
    }
    
    private fun startSession() {
        sessionManager.startSession()
        audioEngine.start()
        
        val sampleRate = _uiState.value.settings.sampleRateHz
        sensorService.start(sampleRate)
        
        _uiState.update {
            it.copy(
                appState = AppSessionState.RUNNING,
                detectionState = DetectionState.TRACKING,
                sessionDurationSec = 0.0
            )
        }
        
        // Start sensor processing
        sessionJob = viewModelScope.launch(Dispatchers.Default) {
            sensorService.samples.collect { sample ->
                val output = frequencyEstimator.processSample(
                    sample,
                    sensorService.isUsingLinearAcceleration
                )
                
                output?.let { detection ->
                    // Update audio with adjusted frequency
                    val adjFreq = sessionManager.processDetection(detection)
                    adjFreq?.let { audioEngine.setTargetFrequencyHz(it) }
                    
                    // Handle auto-downgrade
                    val autoDowngrade = _uiState.value.settings.autoDowngradeEnabled
                    if (autoDowngrade) {
                        when (detection.state) {
                            DetectionState.LOW_CONFIDENCE,
                            DetectionState.PAUSED_DUE_TO_MOTION -> {
                                audioEngine.fadeOutAndPause()
                            }
                            DetectionState.TRACKING -> {
                                audioEngine.fadeInAndResume()
                            }
                            else -> {}
                        }
                    }
                    
                    // Update UI state (must be on Main)
                    withContext(Dispatchers.Main) {
                        _uiState.update {
                            it.copy(
                                detectionState = detection.state,
                                currentFreqHz = detection.freqHz,
                                stability = detection.stability,
                                confidence = detection.confidence,
                                debugInfo = detection.debugInfo
                            )
                        }
                    }
                }
            }
        }
        
        // Update duration periodically
        durationJob = viewModelScope.launch {
            while (isActive) {
                delay(500)
                _uiState.update {
                    it.copy(sessionDurationSec = sessionManager.getDurationSec())
                }
            }
        }
    }
    
    private fun stopSession() {
        _uiState.update { it.copy(appState = AppSessionState.STOPPING) }
        
        sessionJob?.cancel()
        durationJob?.cancel()
        sensorService.stop()
        audioEngine.stop()
        sessionManager.stopSession()
        
        val summary = sessionManager.getSummary()
        
        _uiState.update {
            it.copy(
                appState = AppSessionState.SHOWING_SUMMARY,
                sessionSummary = SessionSummaryUi(
                    durationSec = summary.durationSec,
                    avgFreqHz = summary.avgFreqHz,
                    minFreqHz = summary.minFreqHz,
                    maxFreqHz = summary.maxFreqHz,
                    avgStability = summary.avgStability,
                    avgConfidence = summary.avgConfidence,
                    mode = summary.mode.name
                ),
                ratingFocus = 3,
                ratingComfort = 3
            )
        }
    }
    
    private fun saveSession() {
        viewModelScope.launch {
            sessionManager.ratingFocus = _uiState.value.ratingFocus
            sessionManager.ratingComfort = _uiState.value.ratingComfort
            sessionManager.saveSession()
            
            sessionManager.reset()
            frequencyEstimator.reset()
            
            _uiState.update {
                it.copy(
                    appState = AppSessionState.IDLE,
                    sessionSummary = null,
                    currentFreqHz = null,
                    sessionDurationSec = 0.0
                )
            }
        }
    }
    
    private fun discardSession() {
        sessionManager.reset()
        frequencyEstimator.reset()
        
        _uiState.update {
            it.copy(
                appState = AppSessionState.IDLE,
                sessionSummary = null,
                currentFreqHz = null,
                sessionDurationSec = 0.0
            )
        }
    }
    
    override fun onCleared() {
        super.onCleared()
        sensorService.stop()
        audioEngine.release()
    }
}
