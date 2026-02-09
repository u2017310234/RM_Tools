package com.legsync

import android.app.Application
import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import com.legsync.audio.AudioEngineManager
import com.legsync.data.SessionRepository
import com.legsync.sensor.SensorService
import com.legsync.session.SessionManager
import com.legsync.ui.MainViewModel

/**
 * ViewModelFactory for creating ViewModels with dependencies.
 */
class ViewModelFactory(
    private val application: Application,
    private val sensorService: SensorService,
    private val audioEngine: AudioEngineManager,
    private val sessionManager: SessionManager,
    private val repository: SessionRepository
) : ViewModelProvider.Factory {
    
    @Suppress("UNCHECKED_CAST")
    override fun <T : ViewModel> create(modelClass: Class<T>): T {
        if (modelClass.isAssignableFrom(MainViewModel::class.java)) {
            return MainViewModel(
                application = application,
                sensorService = sensorService,
                audioEngine = audioEngine,
                sessionManager = sessionManager,
                repository = repository
            ) as T
        }
        throw IllegalArgumentException("Unknown ViewModel class: ${modelClass.name}")
    }
}
