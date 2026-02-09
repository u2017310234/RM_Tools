package com.legsync.data

import androidx.room.Database
import androidx.room.RoomDatabase

/**
 * Main Room database for LegSync app.
 * Only stores session summaries, not raw sensor data.
 */
@Database(
    entities = [SessionRecordEntity::class],
    version = 1,
    exportSchema = false
)
abstract class AppDatabase : RoomDatabase() {
    abstract fun sessionDao(): SessionDao
    
    companion object {
        const val DATABASE_NAME = "legsync_database"
    }
}
