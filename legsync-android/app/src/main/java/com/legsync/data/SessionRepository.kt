package com.legsync.data

import kotlinx.coroutines.flow.Flow
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Repository for session records.
 * Provides a clean API for data operations.
 */
class SessionRepository(
    private val sessionDao: SessionDao
) {
    
    suspend fun saveSession(session: SessionRecordEntity) {
        sessionDao.insert(session)
    }
    
    fun getAllSessions(): Flow<List<SessionRecordEntity>> {
        return sessionDao.listRecent()
    }
    
    fun getRecentSessions(limit: Int = 50): Flow<List<SessionRecordEntity>> {
        return sessionDao.listRecentWithLimit(limit)
    }
    
    suspend fun getSessionById(id: String): SessionRecordEntity? {
        return sessionDao.getById(id)
    }
    
    suspend fun deleteSession(id: String) {
        sessionDao.deleteById(id)
    }
    
    suspend fun clearAllSessions() {
        sessionDao.deleteAll()
    }
    
    suspend fun getSessionCount(): Int {
        return sessionDao.getCount()
    }
}
