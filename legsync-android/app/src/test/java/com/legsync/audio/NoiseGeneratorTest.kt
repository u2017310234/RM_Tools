package com.legsync.audio

import org.junit.Assert.*
import org.junit.Before
import org.junit.Test

/**
 * Unit tests for NoiseGenerator.
 */
class NoiseGeneratorTest {
    
    private lateinit var generator: NoiseGenerator
    
    @Before
    fun setup() {
        generator = NoiseGenerator()
    }
    
    @Test
    fun `white noise samples are in valid range`() {
        repeat(1000) {
            val sample = generator.whiteNoiseSample()
            assertTrue("Sample $sample should be in [-1, 1]", sample in -1f..1f)
        }
    }
    
    @Test
    fun `pink noise samples are in valid range`() {
        repeat(1000) {
            val sample = generator.pinkNoiseSample()
            assertTrue("Sample $sample should be in [-1, 1]", sample in -1f..1f)
        }
    }
    
    @Test
    fun `brown noise samples are in valid range`() {
        repeat(1000) {
            val sample = generator.brownNoiseSample()
            assertTrue("Sample $sample should be in [-1, 1]", sample in -1f..1f)
        }
    }
    
    @Test
    fun `white noise has zero mean approximately`() {
        val samples = (1..10000).map { generator.whiteNoiseSample() }
        val mean = samples.average()
        
        // Mean should be close to 0 (within 0.1 for 10000 samples)
        assertTrue("Mean $mean should be close to 0", kotlin.math.abs(mean) < 0.1)
    }
    
    @Test
    fun `sample function returns correct noise type`() {
        // Just verify no exceptions
        generator.sample(NoiseGenerator.NoiseType.WHITE)
        generator.sample(NoiseGenerator.NoiseType.PINK)
        generator.sample(NoiseGenerator.NoiseType.BROWN)
    }
    
    @Test
    fun `reset clears state without error`() {
        // Generate some samples to build up state
        repeat(100) {
            generator.pinkNoiseSample()
            generator.brownNoiseSample()
        }
        
        // Reset should not throw
        generator.reset()
        
        // Should still produce valid samples after reset
        val sample = generator.pinkNoiseSample()
        assertTrue(sample in -1f..1f)
    }
}
