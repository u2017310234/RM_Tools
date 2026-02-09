package com.legsync

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.legsync.audio.AudioEngineManager
import com.legsync.sensor.SensorService
import com.legsync.session.SessionManager
import com.legsync.ui.*
import com.legsync.ui.screens.*

class MainActivity : ComponentActivity() {
    
    private lateinit var sensorService: SensorService
    private lateinit var audioEngine: AudioEngineManager
    private lateinit var sessionManager: SessionManager
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        
        val app = application as LegSyncApplication
        
        // Initialize services
        sensorService = SensorService(this)
        audioEngine = AudioEngineManager()
        sessionManager = SessionManager(app.sessionRepository)
        
        setContent {
            LegSyncTheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    LegSyncApp(
                        application = app,
                        sensorService = sensorService,
                        audioEngine = audioEngine,
                        sessionManager = sessionManager,
                        repository = app.sessionRepository
                    )
                }
            }
        }
    }
    
    override fun onDestroy() {
        super.onDestroy()
        sensorService.stop()
        audioEngine.release()
    }
}

@Composable
fun LegSyncApp(
    application: LegSyncApplication,
    sensorService: SensorService,
    audioEngine: AudioEngineManager,
    sessionManager: SessionManager,
    repository: com.legsync.data.SessionRepository
) {
    val navController = rememberNavController()
    
    val viewModel: MainViewModel = viewModel(
        factory = ViewModelFactory(
            application = application,
            sensorService = sensorService,
            audioEngine = audioEngine,
            sessionManager = sessionManager,
            repository = repository
        )
    )
    
    val uiState by viewModel.uiState.collectAsState()
    val history by viewModel.history.collectAsState()
    
    // Determine start destination based on onboarding status
    val startDestination = if (uiState.hasCompletedOnboarding) {
        Screen.Session.route
    } else {
        Screen.Onboarding.route
    }
    
    NavHost(
        navController = navController,
        startDestination = startDestination
    ) {
        composable(Screen.Onboarding.route) {
            OnboardingScreen(
                onNext = {
                    viewModel.onEvent(UiEvent.CompleteOnboarding)
                    viewModel.onEvent(UiEvent.StartCalibration)
                    navController.navigate(Screen.Calibration.route)
                }
            )
        }
        
        composable(Screen.Calibration.route) {
            CalibrationScreen(
                progress = uiState.calibrationProgress,
                result = uiState.calibrationResult,
                onRetry = { viewModel.onEvent(UiEvent.RetryCalibration) },
                onAccept = {
                    viewModel.onEvent(UiEvent.AcceptCalibration)
                    navController.navigate(Screen.Session.route) {
                        popUpTo(Screen.Onboarding.route) { inclusive = true }
                    }
                },
                onCancel = {
                    viewModel.onEvent(UiEvent.CancelCalibration)
                    navController.popBackStack()
                }
            )
        }
        
        composable(Screen.Session.route) {
            // Handle showing summary when session ends
            LaunchedEffect(uiState.appState) {
                if (uiState.appState == AppSessionState.SHOWING_SUMMARY) {
                    navController.navigate(Screen.Summary.route)
                }
            }
            
            SessionScreen(
                appState = uiState.appState,
                detectionState = uiState.detectionState,
                currentFreqHz = uiState.currentFreqHz,
                stability = uiState.stability,
                confidence = uiState.confidence,
                sessionDurationSec = uiState.sessionDurationSec,
                mode = uiState.mode,
                noiseType = uiState.noiseType,
                modType = uiState.modType,
                volume = uiState.volume,
                modDepth = uiState.modDepth,
                showBpm = uiState.showBpm,
                showDebugOverlay = uiState.showDebugOverlay,
                debugInfo = uiState.debugInfo,
                onStart = { viewModel.onEvent(UiEvent.StartSession) },
                onStop = { viewModel.onEvent(UiEvent.StopSession) },
                onSetMode = { viewModel.onEvent(UiEvent.SetMode(it)) },
                onSetModType = { viewModel.onEvent(UiEvent.SetModType(it)) },
                onSetVolume = { viewModel.onEvent(UiEvent.SetVolume(it)) },
                onSetModDepth = { viewModel.onEvent(UiEvent.SetModDepth(it)) },
                onNavigateToHistory = { navController.navigate(Screen.History.route) },
                onNavigateToSettings = { navController.navigate(Screen.Settings.route) }
            )
        }
        
        composable(Screen.Summary.route) {
            SummaryScreen(
                summary = uiState.sessionSummary,
                ratingFocus = uiState.ratingFocus,
                ratingComfort = uiState.ratingComfort,
                showBpm = uiState.showBpm,
                onFocusRatingChange = { viewModel.onEvent(UiEvent.SetFocusRating(it)) },
                onComfortRatingChange = { viewModel.onEvent(UiEvent.SetComfortRating(it)) },
                onSave = {
                    viewModel.onEvent(UiEvent.SaveSession)
                    navController.navigate(Screen.Session.route) {
                        popUpTo(Screen.Session.route) { inclusive = true }
                    }
                },
                onDiscard = {
                    viewModel.onEvent(UiEvent.DiscardSession)
                    navController.navigate(Screen.Session.route) {
                        popUpTo(Screen.Session.route) { inclusive = true }
                    }
                }
            )
        }
        
        composable(Screen.History.route) {
            HistoryScreen(
                sessions = history,
                showBpm = uiState.showBpm,
                onNavigateBack = { navController.popBackStack() },
                onDeleteSession = { viewModel.onEvent(UiEvent.DeleteSession(it)) },
                onClearAll = { viewModel.onEvent(UiEvent.ClearHistory) }
            )
        }
        
        composable(Screen.Settings.route) {
            SettingsScreen(
                settings = uiState.settings,
                onNavigateBack = { navController.popBackStack() },
                onToggleBpm = { viewModel.onEvent(UiEvent.ToggleBpmDisplay(it)) },
                onSetSampleRate = { viewModel.onEvent(UiEvent.SetSampleRate(it)) },
                onSetGuideOffset = { viewModel.onEvent(UiEvent.SetGuideOffset(it)) },
                onSetMaxVolume = { viewModel.onEvent(UiEvent.SetMaxVolume(it)) },
                onToggleAutoDowngrade = { viewModel.onEvent(UiEvent.ToggleAutoDowngrade(it)) },
                onToggleDebugOverlay = { viewModel.onEvent(UiEvent.ToggleDebugOverlay(it)) }
            )
        }
    }
}
