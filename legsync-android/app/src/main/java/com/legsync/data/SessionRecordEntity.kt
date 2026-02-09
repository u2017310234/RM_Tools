package com.legsync.data

import androidx.room.Entity
import androidx.room.PrimaryKey
import java.util.UUID

/**
 * Session record entity stored in Room database.
 * Contains summary statistics for each completed session.
 */
@Entity(tableName = "session_records")
data class SessionRecordEntity(
    @PrimaryKey
    val id: String = UUID.randomUUID().toString(),
    
    val startAt: Long,
    val endAt: Long,
    val durationSec: Double,
    
    val mode: String,           // "MIRROR" | "STABILIZE" | "GUIDE"
    val noiseType: String,      // "WHITE" | "PINK" | "BROWN"
    val modType: String,        // "AM" | "GATE"
    
    val avgFreqHz: Double?,
    val minFreqHz: Double?,
    val maxFreqHz: Double?,
    
    val avgStability: Double,
    val avgConfidence: Double,
    
    val ratingFocus: Int?,      // 1-5
    val ratingComfort: Int?     // 1-5
)
