package com.legsync.sensor

/**
 * Represents a single motion sample from the accelerometer.
 * Pure data class, no Android dependencies.
 */
data class MotionSample(
    val timestampNanos: Long,
    val x: Float,
    val y: Float,
    val z: Float
) {
    /**
     * Get the value for a specific axis.
     */
    fun getAxis(axis: Axis): Float = when (axis) {
        Axis.X -> x
        Axis.Y -> y
        Axis.Z -> z
    }
    
    /**
     * Calculate the magnitude of the acceleration vector.
     */
    fun magnitude(): Float = kotlin.math.sqrt(x * x + y * y + z * z)
    
    enum class Axis {
        X, Y, Z
    }
}
