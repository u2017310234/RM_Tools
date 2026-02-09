package com.legsync.sensor

import android.content.Context
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import com.legsync.Defaults
import kotlinx.coroutines.channels.BufferOverflow
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.asSharedFlow

/**
 * Service for reading accelerometer data.
 * Uses SensorManager to register for sensor updates and emits MotionSamples.
 * 
 * Prefers TYPE_LINEAR_ACCELERATION if available (gravity already removed),
 * falls back to TYPE_ACCELEROMETER.
 */
class SensorService(
    private val context: Context
) : SensorEventListener {
    
    private val sensorManager: SensorManager by lazy {
        context.getSystemService(Context.SENSOR_SERVICE) as SensorManager
    }
    
    private var currentSensor: Sensor? = null
    private var isRegistered = false
    
    // Using SharedFlow to emit samples - back-pressure handled with DROP_OLDEST
    private val _samples = MutableSharedFlow<MotionSample>(
        replay = 0,
        extraBufferCapacity = 100,
        onBufferOverflow = BufferOverflow.DROP_OLDEST
    )
    val samples: SharedFlow<MotionSample> = _samples.asSharedFlow()
    
    // Track if we're using linear acceleration (gravity already removed)
    var isUsingLinearAcceleration: Boolean = false
        private set
    
    /**
     * Start reading sensor data at the specified rate.
     * @param sampleRateHz Target sample rate in Hz (e.g., 50 or 100)
     * @return true if sensor was successfully registered
     */
    fun start(sampleRateHz: Int = Defaults.SAMPLE_RATE_HZ): Boolean {
        if (isRegistered) {
            stop()
        }
        
        // Try linear acceleration first (gravity already filtered)
        val linearSensor = sensorManager.getDefaultSensor(Sensor.TYPE_LINEAR_ACCELERATION)
        val accelerometer = sensorManager.getDefaultSensor(Sensor.TYPE_ACCELEROMETER)
        
        currentSensor = linearSensor ?: accelerometer
        isUsingLinearAcceleration = linearSensor != null
        
        if (currentSensor == null) {
            return false
        }
        
        // Calculate delay in microseconds
        // SensorManager.SENSOR_DELAY_FASTEST = 0
        // SensorManager.SENSOR_DELAY_GAME = 20000 (20ms = 50Hz)
        // SensorManager.SENSOR_DELAY_UI = 66667 (60ms)
        // SensorManager.SENSOR_DELAY_NORMAL = 200000 (200ms)
        val delayMicroseconds = 1_000_000 / sampleRateHz
        
        isRegistered = sensorManager.registerListener(
            this,
            currentSensor,
            delayMicroseconds
        )
        
        return isRegistered
    }
    
    /**
     * Stop reading sensor data.
     */
    fun stop() {
        if (isRegistered) {
            sensorManager.unregisterListener(this)
            isRegistered = false
        }
    }
    
    override fun onSensorChanged(event: SensorEvent) {
        // Create sample and emit to flow
        // This is called on sensor thread - keep it fast!
        val sample = MotionSample(
            timestampNanos = event.timestamp,
            x = event.values[0],
            y = event.values[1],
            z = event.values[2]
        )
        
        // tryEmit is non-blocking - if buffer is full, oldest is dropped
        _samples.tryEmit(sample)
    }
    
    override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) {
        // Not used for MVP
    }
    
    /**
     * Check if the device has required sensors.
     */
    fun hasRequiredSensors(): Boolean {
        return sensorManager.getDefaultSensor(Sensor.TYPE_LINEAR_ACCELERATION) != null ||
               sensorManager.getDefaultSensor(Sensor.TYPE_ACCELEROMETER) != null
    }
    
    /**
     * Get sensor info for debug display.
     */
    fun getSensorInfo(): String {
        val sensor = currentSensor ?: return "No sensor"
        return buildString {
            append(if (isUsingLinearAcceleration) "Linear Acceleration" else "Accelerometer")
            append(" (${sensor.vendor})")
            append(" max: ${sensor.maximumRange} m/s²")
            append(" resolution: ${sensor.resolution}")
        }
    }
}
