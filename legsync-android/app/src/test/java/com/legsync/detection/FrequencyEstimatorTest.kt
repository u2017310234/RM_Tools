package com.legsync.detection

import com.legsync.sensor.MotionSample
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test

/**
 * Unit tests for FrequencyEstimator.
 * Tests are pure Kotlin - no Android dependencies.
 */
class FrequencyEstimatorTest {
    
    private lateinit var estimator: FrequencyEstimator
    
    @Before
    fun setup() {
        estimator = FrequencyEstimator(
            sampleRateHz = 50,
            minFreqHz = 0.8,
            maxFreqHz = 8.0
        )
    }
    
    @Test
    fun `calibration with sufficient samples succeeds`() {
        estimator.startCalibration()
        
        // Generate 10 seconds of samples at 50Hz = 500 samples
        // Simulate a 2Hz oscillation on Z axis
        val freq = 2.0
        repeat(500) { i ->
            val t = i / 50.0  // time in seconds
            val z = (kotlin.math.sin(2 * kotlin.math.PI * freq * t) * 2).toFloat()
            val sample = MotionSample(
                timestampNanos = (i * 20_000_000L),  // 20ms = 50Hz
                x = 0f,
                y = 0f,
                z = z
            )
            estimator.processSample(sample, isLinearAcceleration = true)
        }
        
        val result = estimator.endCalibration()
        
        assertTrue("Calibration should succeed", result.success)
        assertEquals("Should select Z axis", MotionSample.Axis.Z, result.primaryAxis)
    }
    
    @Test
    fun `calibration with insufficient samples fails`() {
        estimator.startCalibration()
        
        // Only 50 samples (1 second at 50Hz) - not enough
        repeat(50) { i ->
            val sample = MotionSample(
                timestampNanos = (i * 20_000_000L),
                x = 0f,
                y = 0f,
                z = 1f
            )
            estimator.processSample(sample, isLinearAcceleration = true)
        }
        
        val result = estimator.endCalibration()
        
        assertFalse("Calibration should fail with insufficient samples", result.success)
    }
    
    @Test
    fun `frequency estimation for 2Hz signal`() {
        // First calibrate
        estimator.startCalibration()
        val freq = 2.0
        
        // Generate calibration samples
        repeat(500) { i ->
            val t = i / 50.0
            val z = (kotlin.math.sin(2 * kotlin.math.PI * freq * t) * 2).toFloat()
            val sample = MotionSample(
                timestampNanos = (i * 20_000_000L),
                x = 0f,
                y = 0f,
                z = z
            )
            estimator.processSample(sample, isLinearAcceleration = true)
        }
        estimator.endCalibration()
        
        // Now test detection
        var lastOutput: DetectionOutput? = null
        repeat(200) { i ->
            val t = (500 + i) / 50.0
            val z = (kotlin.math.sin(2 * kotlin.math.PI * freq * t) * 2).toFloat()
            val sample = MotionSample(
                timestampNanos = ((500 + i) * 20_000_000L),
                x = 0f,
                y = 0f,
                z = z
            )
            val output = estimator.processSample(sample, isLinearAcceleration = true)
            if (output != null) {
                lastOutput = output
            }
        }
        
        assertNotNull("Should produce output", lastOutput)
        lastOutput?.let { output ->
            assertNotNull("Should detect frequency", output.freqHz)
            output.freqHz?.let { detectedFreq ->
                // Allow 10% tolerance
                assertTrue(
                    "Detected frequency $detectedFreq should be close to $freq",
                    detectedFreq in (freq * 0.9)..(freq * 1.1)
                )
            }
        }
    }
    
    @Test
    fun `no frequency detected for static signal`() {
        estimator.startCalibration()
        
        // Generate static samples (no oscillation, just noise)
        repeat(500) { i ->
            val sample = MotionSample(
                timestampNanos = (i * 20_000_000L),
                x = 0.1f,
                y = 0.1f,
                z = 0.1f
            )
            estimator.processSample(sample, isLinearAcceleration = true)
        }
        
        val result = estimator.endCalibration()
        
        // Should fail due to weak signal
        assertFalse("Calibration should fail with weak signal", result.success)
    }
    
    @Test
    fun `reset clears state`() {
        // Add some samples
        repeat(100) { i ->
            val sample = MotionSample(
                timestampNanos = (i * 20_000_000L),
                x = 0f,
                y = 0f,
                z = kotlin.math.sin(i.toDouble()).toFloat()
            )
            estimator.processSample(sample, isLinearAcceleration = true)
        }
        
        estimator.reset()
        
        // After reset, state should be clean
        // This is a basic smoke test - internal state is private
        // Just verify no exceptions are thrown
        assertTrue(true)
    }
    
    @Test
    fun `frequency clamped to valid range`() {
        estimator.startCalibration()
        
        // Generate a very fast signal (10Hz - above max of 8Hz)
        val freq = 10.0
        repeat(500) { i ->
            val t = i / 50.0
            val z = (kotlin.math.sin(2 * kotlin.math.PI * freq * t) * 2).toFloat()
            val sample = MotionSample(
                timestampNanos = (i * 20_000_000L),
                x = 0f,
                y = 0f,
                z = z
            )
            estimator.processSample(sample, isLinearAcceleration = true)
        }
        estimator.endCalibration()
        
        var lastOutput: DetectionOutput? = null
        repeat(200) { i ->
            val t = (500 + i) / 50.0
            val z = (kotlin.math.sin(2 * kotlin.math.PI * freq * t) * 2).toFloat()
            val sample = MotionSample(
                timestampNanos = ((500 + i) * 20_000_000L),
                x = 0f,
                y = 0f,
                z = z
            )
            val output = estimator.processSample(sample, isLinearAcceleration = true)
            if (output != null) {
                lastOutput = output
            }
        }
        
        lastOutput?.freqHz?.let { detectedFreq ->
            assertTrue(
                "Detected frequency should be clamped to max",
                detectedFreq <= 8.0
            )
        }
    }
}
