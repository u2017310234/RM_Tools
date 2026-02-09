package com.legsync.detection

import com.legsync.Defaults
import com.legsync.sensor.MotionSample
import kotlin.math.abs
import kotlin.math.sqrt

/**
 * Estimates leg shake frequency from accelerometer data.
 * Pure Kotlin - no Android dependencies - fully unit testable.
 * 
 * Algorithm:
 * 1. Select primary axis based on variance during calibration
 * 2. Apply high-pass filter to remove gravity/drift (if not using linear acceleration)
 * 3. Detect peaks using adaptive threshold
 * 4. Calculate frequency from peak intervals
 * 5. Compute stability and confidence metrics
 */
class FrequencyEstimator(
    private val sampleRateHz: Int = Defaults.SAMPLE_RATE_HZ,
    private val minFreqHz: Double = Defaults.MIN_FREQ_HZ,
    private val maxFreqHz: Double = Defaults.MAX_FREQ_HZ,
    private val peakThresholdK: Double = Defaults.PEAK_THRESHOLD_K,
    private val minPeakIntervalSec: Double = Defaults.MIN_PEAK_INTERVAL_SEC,
    private val stabilizeAlpha: Double = Defaults.STABILIZE_ALPHA,
    private val confidenceLow: Double = Defaults.CONFIDENCE_LOW,
    private val confidenceHigh: Double = Defaults.CONFIDENCE_HIGH
) {
    
    // Primary axis determined during calibration
    private var primaryAxis: MotionSample.Axis = MotionSample.Axis.Z
    
    // High-pass filter state for gravity removal
    private var hpFilterState: Double = 0.0
    private var lastSampleValue: Double = 0.0
    private val hpAlpha: Double = 0.8  // High-pass filter coefficient
    
    // Sample buffer for RMS and peak detection (keep ~2 seconds)
    private val sampleBuffer = ArrayDeque<Double>(maxOf(100, sampleRateHz * 2))
    private val maxBufferSize = sampleRateHz * 2
    
    // Peak timestamps for frequency calculation
    private data class Peak(val timestampMs: Long, val value: Double)
    private val peaks = ArrayDeque<Peak>(20)
    private val maxPeakHistory = 20
    
    // Moving average for adaptive threshold
    private var rmsValue: Double = 0.0
    
    // EMA smoothed frequency
    private var smoothedFreqHz: Double? = null
    
    // Calibration state
    private var isCalibrating = false
    private var calibrationSamples = mutableListOf<MotionSample>()
    private var calibrationComplete = false
    
    // State tracking
    private var currentState = DetectionState.IDLE
    private var lowConfidenceStartMs: Long? = null
    private var highConfidenceStartMs: Long? = null
    
    // Last output timestamp
    private var lastOutputTimeMs: Long = 0
    private val outputIntervalMs = 100L  // Update every 100ms
    
    /**
     * Start calibration phase.
     */
    fun startCalibration() {
        isCalibrating = true
        calibrationComplete = false
        calibrationSamples.clear()
        currentState = DetectionState.CALIBRATING
        reset()
    }
    
    /**
     * End calibration and determine primary axis.
     * @return Calibration result with status
     */
    fun endCalibration(): CalibrationResult {
        isCalibrating = false
        
        if (calibrationSamples.size < sampleRateHz * 2) {
            return CalibrationResult(
                success = false,
                message = "Not enough samples collected",
                primaryAxis = primaryAxis
            )
        }
        
        // Calculate variance for each axis
        val xValues = calibrationSamples.map { it.x.toDouble() }
        val yValues = calibrationSamples.map { it.y.toDouble() }
        val zValues = calibrationSamples.map { it.z.toDouble() }
        
        val xStd = standardDeviation(xValues)
        val yStd = standardDeviation(yValues)
        val zStd = standardDeviation(zValues)
        
        // Select axis with highest variance
        primaryAxis = when {
            xStd >= yStd && xStd >= zStd -> MotionSample.Axis.X
            yStd >= xStd && yStd >= zStd -> MotionSample.Axis.Y
            else -> MotionSample.Axis.Z
        }
        
        val maxStd = maxOf(xStd, yStd, zStd)
        
        // Check signal quality
        val signalOk = maxStd > 0.5  // Minimum variance threshold
        val tooNoisy = maxStd > 15.0  // Probably walking/large movement
        
        calibrationComplete = true
        currentState = if (signalOk && !tooNoisy) DetectionState.IDLE else DetectionState.LOW_CONFIDENCE
        
        return CalibrationResult(
            success = signalOk && !tooNoisy,
            message = when {
                !signalOk -> "Signal too weak - try placing phone closer to leg"
                tooNoisy -> "Too much movement - please stay still while shaking leg"
                else -> "Calibration OK"
            },
            primaryAxis = primaryAxis,
            signalStrength = maxStd.coerceIn(0.0, 10.0) / 10.0
        )
    }
    
    /**
     * Process a new motion sample.
     * @param sample The motion sample to process
     * @param isLinearAcceleration Whether gravity is already removed
     * @return DetectionOutput if it's time to output (every ~100ms), null otherwise
     */
    fun processSample(sample: MotionSample, isLinearAcceleration: Boolean = false): DetectionOutput? {
        val currentTimeMs = sample.timestampNanos / 1_000_000
        
        // During calibration, just collect samples
        if (isCalibrating) {
            calibrationSamples.add(sample)
            return null
        }
        
        // Get value from primary axis
        val rawValue = sample.getAxis(primaryAxis).toDouble()
        
        // Apply high-pass filter if using raw accelerometer
        val filteredValue = if (isLinearAcceleration) {
            rawValue
        } else {
            highPassFilter(rawValue)
        }
        
        // Add to sample buffer
        sampleBuffer.addLast(filteredValue)
        while (sampleBuffer.size > maxBufferSize) {
            sampleBuffer.removeFirst()
        }
        
        // Update RMS
        updateRms()
        
        // Detect peaks
        detectPeak(filteredValue, currentTimeMs)
        
        // Only output at specified interval
        if (currentTimeMs - lastOutputTimeMs < outputIntervalMs) {
            return null
        }
        lastOutputTimeMs = currentTimeMs
        
        // Calculate frequency from peaks
        val (rawFreq, stability) = calculateFrequency(currentTimeMs)
        
        // Apply EMA smoothing
        if (rawFreq != null) {
            smoothedFreqHz = if (smoothedFreqHz == null) {
                rawFreq
            } else {
                smoothedFreqHz!! * (1 - stabilizeAlpha) + rawFreq * stabilizeAlpha
            }
        }
        
        // Calculate confidence
        val confidence = calculateConfidence(rawFreq, stability, currentTimeMs)
        
        // Update state based on confidence
        updateState(confidence, currentTimeMs)
        
        return DetectionOutput(
            freqHz = if (currentState == DetectionState.TRACKING) smoothedFreqHz else null,
            stability = stability,
            confidence = confidence,
            state = currentState,
            debugInfo = DetectionOutput.DebugInfo(
                selectedAxis = primaryAxis.name,
                rms = rmsValue,
                threshold = rmsValue * peakThresholdK,
                peakCount = peaks.size,
                rawFreq = rawFreq,
                smoothFreq = smoothedFreqHz
            )
        )
    }
    
    /**
     * Reset the estimator state.
     */
    fun reset() {
        sampleBuffer.clear()
        peaks.clear()
        hpFilterState = 0.0
        lastSampleValue = 0.0
        rmsValue = 0.0
        smoothedFreqHz = null
        lowConfidenceStartMs = null
        highConfidenceStartMs = null
        lastOutputTimeMs = 0
    }
    
    // --- Private methods ---
    
    private fun highPassFilter(value: Double): Double {
        // Simple first-order high-pass filter
        // y[n] = alpha * (y[n-1] + x[n] - x[n-1])
        val filtered = hpAlpha * (hpFilterState + value - lastSampleValue)
        hpFilterState = filtered
        lastSampleValue = value
        return filtered
    }
    
    private fun updateRms() {
        if (sampleBuffer.isEmpty()) {
            rmsValue = 0.0
            return
        }
        val sumSquares = sampleBuffer.sumOf { it * it }
        rmsValue = sqrt(sumSquares / sampleBuffer.size)
    }
    
    private fun detectPeak(value: Double, currentTimeMs: Long) {
        if (sampleBuffer.size < 3) return
        
        val threshold = rmsValue * peakThresholdK
        val minIntervalMs = (minPeakIntervalSec * 1000).toLong()
        
        // Check if this is a local maximum
        val samples = sampleBuffer.toList()
        val n = samples.size
        if (n < 3) return
        
        val prev = samples[n - 3]
        val curr = samples[n - 2]
        val next = samples[n - 1]
        
        // Peak detection: local maximum above threshold
        if (curr > prev && curr > next && curr > threshold) {
            // Check minimum interval from last peak
            val lastPeak = peaks.lastOrNull()
            if (lastPeak == null || currentTimeMs - lastPeak.timestampMs >= minIntervalMs) {
                peaks.addLast(Peak(currentTimeMs, curr))
                while (peaks.size > maxPeakHistory) {
                    peaks.removeFirst()
                }
            }
        }
        
        // Remove old peaks (older than 3 seconds)
        while (peaks.isNotEmpty() && currentTimeMs - peaks.first().timestampMs > 3000) {
            peaks.removeFirst()
        }
    }
    
    private fun calculateFrequency(currentTimeMs: Long): Pair<Double?, Double> {
        // Need at least 3 peaks to calculate frequency
        if (peaks.size < 3) {
            return null to 0.0
        }
        
        // Calculate intervals between consecutive peaks
        val intervals = mutableListOf<Double>()
        val peakList = peaks.toList()
        for (i in 1 until peakList.size) {
            val dt = (peakList[i].timestampMs - peakList[i-1].timestampMs) / 1000.0
            if (dt > 0) {
                intervals.add(dt)
            }
        }
        
        if (intervals.isEmpty()) {
            return null to 0.0
        }
        
        // Use median interval for robustness
        val sortedIntervals = intervals.sorted()
        val medianInterval = sortedIntervals[sortedIntervals.size / 2]
        
        // Calculate frequency
        val freq = 1.0 / medianInterval
        
        // Clamp to valid range
        val clampedFreq = freq.coerceIn(minFreqHz, maxFreqHz)
        
        // Calculate stability (coefficient of variation)
        val meanInterval = intervals.average()
        val stdInterval = standardDeviation(intervals)
        val cv = if (meanInterval > 0) stdInterval / meanInterval else 1.0
        val stability = (1.0 - cv / 0.35).coerceIn(0.0, 1.0)
        
        return clampedFreq to stability
    }
    
    private fun calculateConfidence(freq: Double?, stability: Double, currentTimeMs: Long): Double {
        if (freq == null) return 0.0
        
        // Factors contributing to confidence:
        // 1. Number of peaks in last 2 seconds
        val recentPeaks = peaks.count { currentTimeMs - it.timestampMs < 2000 }
        val expectedPeaks = (freq * 2).toInt()  // Expected peaks in 2 seconds
        val peakRatio = if (expectedPeaks > 0) (recentPeaks.toDouble() / expectedPeaks).coerceIn(0.0, 1.5) else 0.0
        
        // 2. Stability
        val stabilityFactor = stability
        
        // 3. Peak amplitude consistency
        val peakValues = peaks.map { it.value }
        val meanPeak = peakValues.average()
        val peakStd = standardDeviation(peakValues)
        val peakConsistency = if (meanPeak > 0) (1.0 - peakStd / meanPeak).coerceIn(0.0, 1.0) else 0.0
        
        // 4. Detect walking/large motion (very high RMS + unstable intervals)
        val isWalking = rmsValue > 5.0 && stability < 0.3
        if (isWalking) {
            return 0.1
        }
        
        // Weighted combination
        val confidence = (peakRatio * 0.3 + stabilityFactor * 0.4 + peakConsistency * 0.3)
        return confidence.coerceIn(0.0, 1.0)
    }
    
    private fun updateState(confidence: Double, currentTimeMs: Long) {
        when {
            confidence < confidenceLow -> {
                if (lowConfidenceStartMs == null) {
                    lowConfidenceStartMs = currentTimeMs
                }
                highConfidenceStartMs = null
                
                // Check if low confidence persisted for 500ms
                if (currentTimeMs - (lowConfidenceStartMs ?: currentTimeMs) > 500) {
                    currentState = if (rmsValue > 5.0) {
                        DetectionState.PAUSED_DUE_TO_MOTION
                    } else {
                        DetectionState.LOW_CONFIDENCE
                    }
                }
            }
            confidence > confidenceHigh -> {
                if (highConfidenceStartMs == null) {
                    highConfidenceStartMs = currentTimeMs
                }
                lowConfidenceStartMs = null
                
                // Check if high confidence persisted for 700ms
                if (currentTimeMs - (highConfidenceStartMs ?: currentTimeMs) > 700) {
                    currentState = DetectionState.TRACKING
                }
            }
            else -> {
                // In between - maintain current state but reset timers
                lowConfidenceStartMs = null
                highConfidenceStartMs = null
            }
        }
    }
    
    private fun standardDeviation(values: List<Double>): Double {
        if (values.size < 2) return 0.0
        val mean = values.average()
        val variance = values.sumOf { (it - mean) * (it - mean) } / (values.size - 1)
        return sqrt(variance)
    }
    
    data class CalibrationResult(
        val success: Boolean,
        val message: String,
        val primaryAxis: MotionSample.Axis,
        val signalStrength: Double = 0.0
    )
}
