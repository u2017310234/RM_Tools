package com.legsync.data

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import kotlinx.coroutines.flow.Flow

/**
 * Data Access Object for SessionRecordEntity.
 */
@Dao
interface SessionDao {
    
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insert(session: SessionRecordEntity)
    
    @Query("SELECT * FROM session_records ORDER BY startAt DESC")
    fun listRecent(): Flow<List<SessionRecordEntity>>
    
    @Query("SELECT * FROM session_records ORDER BY startAt DESC LIMIT :limit")
    fun listRecentWithLimit(limit: Int): Flow<List<SessionRecordEntity>>
    
    @Query("SELECT * FROM session_records WHERE id = :id")
    suspend fun getById(id: String): SessionRecordEntity?
    
    @Query("DELETE FROM session_records")
    suspend fun deleteAll()
    
    @Query("DELETE FROM session_records WHERE id = :id")
    suspend fun deleteById(id: String)
    
    @Query("SELECT COUNT(*) FROM session_records")
    suspend fun getCount(): Int
}
