package com.legsync.session

import org.junit.Assert.*
import org.junit.Before
import org.junit.Test

/**
 * Unit tests for StatsAggregator.
 */
class StatsAggregatorTest {
    
    private lateinit var aggregator: StatsAggregator
    
    @Before
    fun setup() {
        aggregator = StatsAggregator()
    }
    
    @Test
    fun `empty aggregator returns null for frequency`() {
        assertNull(aggregator.getAvgFrequency())
        assertNull(aggregator.getMinFrequency())
        assertNull(aggregator.getMaxFrequency())
    }
    
    @Test
    fun `single frequency reading`() {
        aggregator.addFrequency(2.0)
        
        assertEquals(2.0, aggregator.getAvgFrequency()!!, 0.001)
        assertEquals(2.0, aggregator.getMinFrequency()!!, 0.001)
        assertEquals(2.0, aggregator.getMaxFrequency()!!, 0.001)
    }
    
    @Test
    fun `multiple frequency readings`() {
        aggregator.addFrequency(1.0)
        aggregator.addFrequency(2.0)
        aggregator.addFrequency(3.0)
        
        assertEquals(2.0, aggregator.getAvgFrequency()!!, 0.001)
        assertEquals(1.0, aggregator.getMinFrequency()!!, 0.001)
        assertEquals(3.0, aggregator.getMaxFrequency()!!, 0.001)
    }
    
    @Test
    fun `null frequency readings are ignored`() {
        aggregator.addFrequency(2.0)
        aggregator.addFrequency(null)
        aggregator.addFrequency(4.0)
        
        assertEquals(3.0, aggregator.getAvgFrequency()!!, 0.001)
        assertEquals(2, aggregator.getReadingCount())
    }
    
    @Test
    fun `stability averaging`() {
        aggregator.addStability(0.5)
        aggregator.addStability(0.7)
        aggregator.addStability(0.8)
        
        assertEquals(0.6667, aggregator.getAvgStability(), 0.001)
    }
    
    @Test
    fun `confidence averaging`() {
        aggregator.addConfidence(0.3)
        aggregator.addConfidence(0.6)
        aggregator.addConfidence(0.9)
        
        assertEquals(0.6, aggregator.getAvgConfidence(), 0.001)
    }
    
    @Test
    fun `reset clears all data`() {
        aggregator.addFrequency(2.0)
        aggregator.addStability(0.5)
        aggregator.addConfidence(0.7)
        
        aggregator.reset()
        
        assertNull(aggregator.getAvgFrequency())
        assertEquals(0.0, aggregator.getAvgStability(), 0.001)
        assertEquals(0.0, aggregator.getAvgConfidence(), 0.001)
        assertEquals(0, aggregator.getReadingCount())
    }
    
    @Test
    fun `getSummary returns correct data`() {
        aggregator.addFrequency(1.5)
        aggregator.addFrequency(2.5)
        aggregator.addStability(0.6)
        aggregator.addConfidence(0.8)
        
        val summary = aggregator.getSummary()
        
        assertEquals(2.0, summary.avgFreqHz!!, 0.001)
        assertEquals(1.5, summary.minFreqHz!!, 0.001)
        assertEquals(2.5, summary.maxFreqHz!!, 0.001)
        assertEquals(0.6, summary.avgStability, 0.001)
        assertEquals(0.8, summary.avgConfidence, 0.001)
        assertEquals(2, summary.readingCount)
    }
}
