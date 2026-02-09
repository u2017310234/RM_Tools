package com.legsync

import android.app.Application
import androidx.room.Room
import com.legsync.data.AppDatabase
import com.legsync.data.SessionRepository

/**
 * Application class for LegSync.
 * Initializes singletons like database.
 */
class LegSyncApplication : Application() {
    
    lateinit var database: AppDatabase
        private set
    
    lateinit var sessionRepository: SessionRepository
        private set
    
    override fun onCreate() {
        super.onCreate()
        
        // Initialize Room database
        database = Room.databaseBuilder(
            applicationContext,
            AppDatabase::class.java,
            AppDatabase.DATABASE_NAME
        ).build()
        
        // Initialize repository
        sessionRepository = SessionRepository(database.sessionDao())
    }
}
