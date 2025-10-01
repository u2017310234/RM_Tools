"""
Database Manager
数据库管理器
"""
import sqlite3
import asyncio
import logging
import json
from datetime import datetime
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import aiosqlite

class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, db_path: str = "sanctions_compliance.db"):
        self.db_path = Path(db_path)
        self.logger = logging.getLogger(__name__)
        
    async def initialize(self):
        """初始化数据库和表结构"""
        self.logger.info("Initializing database...")
        
        # 创建数据库目录
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        async with aiosqlite.connect(self.db_path) as db:
            # 创建制裁数据表
            await db.execute("""
                CREATE TABLE IF NOT EXISTS sanctions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    entity_id TEXT UNIQUE NOT NULL,
                    entity_name TEXT NOT NULL,
                    entity_type TEXT NOT NULL,
                    aliases TEXT,
                    addresses TEXT,
                    sanctions_list TEXT NOT NULL,
                    date_listed TEXT,
                    date_updated TEXT,
                    program TEXT,
                    source TEXT NOT NULL,
                    raw_data TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 创建新闻数据表
            await db.execute("""
                CREATE TABLE IF NOT EXISTS news (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    url TEXT UNIQUE,
                    source TEXT NOT NULL,
                    published_date TEXT,
                    collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    news_type TEXT DEFAULT 'web',
                    language TEXT DEFAULT 'en',
                    is_sanctions_related BOOLEAN DEFAULT 0
                )
            """)
            
            # 创建分析结果表
            await db.execute("""
                CREATE TABLE IF NOT EXISTS analysis_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text_hash TEXT UNIQUE NOT NULL,
                    text_content TEXT NOT NULL,
                    language TEXT,
                    entities TEXT,
                    sanctions_keywords TEXT,
                    risk_score REAL,
                    sentiment TEXT,
                    geographic_mentions TEXT,
                    compliance_terms TEXT,
                    summary TEXT,
                    source_type TEXT,
                    source_id INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 创建预警表
            await db.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT,
                    level TEXT NOT NULL,
                    status TEXT DEFAULT 'active',
                    source TEXT,
                    entity_name TEXT,
                    entity_type TEXT,
                    risk_score REAL,
                    keywords TEXT,
                    geographic_mentions TEXT,
                    metadata TEXT,
                    acknowledged_by TEXT,
                    acknowledged_at TIMESTAMP,
                    resolved_by TEXT,
                    resolved_at TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 创建监控历史表
            await db.execute("""
                CREATE TABLE IF NOT EXISTS monitoring_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cycle_id TEXT NOT NULL,
                    start_time TIMESTAMP,
                    end_time TIMESTAMP,
                    duration_seconds REAL,
                    status TEXT,
                    total_sanctions INTEGER,
                    total_news INTEGER,
                    total_analyses INTEGER,
                    total_alerts INTEGER,
                    error_message TEXT,
                    summary TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 创建系统配置表
            await db.execute("""
                CREATE TABLE IF NOT EXISTS system_config (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    description TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 创建索引
            await db.execute("CREATE INDEX IF NOT EXISTS idx_sanctions_entity_name ON sanctions(entity_name)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_sanctions_source ON sanctions(source)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_news_source ON news(source)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_news_published_date ON news(published_date)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_alerts_level ON alerts(level)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_alerts_status ON alerts(status)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_alerts_created_at ON alerts(created_at)")
            
            await db.commit()
            
        self.logger.info("Database initialized successfully")
        
    # 制裁数据相关方法
    async def save_sanctions(self, sanctions_data: List[Dict[str, Any]]) -> int:
        """保存制裁数据"""
        saved_count = 0
        
        async with aiosqlite.connect(self.db_path) as db:
            for sanction in sanctions_data:
                try:
                    await db.execute("""
                        INSERT OR REPLACE INTO sanctions 
                        (entity_id, entity_name, entity_type, aliases, addresses, 
                         sanctions_list, date_listed, date_updated, program, 
                         source, raw_data, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                    """, (
                        sanction.get("entity_id", ""),
                        sanction.get("entity_name", ""),
                        sanction.get("entity_type", ""),
                        json.dumps(sanction.get("aliases", []), ensure_ascii=False),
                        json.dumps(sanction.get("addresses", []), ensure_ascii=False),
                        sanction.get("sanctions_list", ""),
                        sanction.get("date_listed", ""),
                        sanction.get("date_updated", ""),
                        sanction.get("program", ""),
                        sanction.get("source", ""),
                        json.dumps(sanction, ensure_ascii=False)
                    ))
                    saved_count += 1
                except Exception as e:
                    self.logger.error(f"Failed to save sanction {sanction.get('entity_name', '')}: {e}")
                    
            await db.commit()
            
        self.logger.info(f"Saved {saved_count} sanctions to database")
        return saved_count
        
    async def get_sanctions(self, limit: int = 100, offset: int = 0, 
                          search: str = None, source: str = None) -> List[Dict]:
        """获取制裁数据"""
        query = "SELECT * FROM sanctions"
        params = []
        conditions = []
        
        if search:
            conditions.append("entity_name LIKE ?")
            params.append(f"%{search}%")
            
        if source:
            conditions.append("source = ?")
            params.append(source)
            
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
            
        query += " ORDER BY updated_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(query, params) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
                
    async def get_sanctions_count(self, search: str = None, source: str = None) -> int:
        """获取制裁数据总数"""
        query = "SELECT COUNT(*) as count FROM sanctions"
        params = []
        conditions = []
        
        if search:
            conditions.append("entity_name LIKE ?")
            params.append(f"%{search}%")
            
        if source:
            conditions.append("source = ?")
            params.append(source)
            
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
            
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(query, params) as cursor:
                row = await cursor.fetchone()
                return row[0]
                
    # 新闻数据相关方法
    async def save_news(self, news_data: List[Dict[str, Any]]) -> int:
        """保存新闻数据"""
        saved_count = 0
        
        async with aiosqlite.connect(self.db_path) as db:
            for news in news_data:
                try:
                    await db.execute("""
                        INSERT OR REPLACE INTO news 
                        (title, content, url, source, published_date, 
                         collected_at, news_type, language, is_sanctions_related)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        news.get("title", ""),
                        news.get("content", ""),
                        news.get("url", ""),
                        news.get("source", ""),
                        news.get("published_date", ""),
                        news.get("collected_at", datetime.now().isoformat()),
                        news.get("type", "web"),
                        news.get("language", "en"),
                        1  # is_sanctions_related
                    ))
                    saved_count += 1
                except Exception as e:
                    self.logger.error(f"Failed to save news {news.get('title', '')[:50]}: {e}")
                    
            await db.commit()
            
        self.logger.info(f"Saved {saved_count} news articles to database")
        return saved_count
        
    async def get_news(self, limit: int = 100, offset: int = 0, 
                      search: str = None, source: str = None) -> List[Dict]:
        """获取新闻数据"""
        query = "SELECT * FROM news"
        params = []
        conditions = []
        
        if search:
            conditions.append("(title LIKE ? OR content LIKE ?)")
            params.extend([f"%{search}%", f"%{search}%"])
            
        if source:
            conditions.append("source = ?")
            params.append(source)
            
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
            
        query += " ORDER BY published_date DESC, collected_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(query, params) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
                
    # 分析结果相关方法
    async def save_analysis_results(self, analysis_data: List[Dict[str, Any]]) -> int:
        """保存分析结果"""
        saved_count = 0
        
        async with aiosqlite.connect(self.db_path) as db:
            for analysis in analysis_data:
                try:
                    # 生成文本哈希作为唯一标识
                    import hashlib
                    text_hash = hashlib.md5(
                        analysis.get("text", "").encode('utf-8')
                    ).hexdigest()
                    
                    await db.execute("""
                        INSERT OR REPLACE INTO analysis_results 
                        (text_hash, text_content, language, entities, sanctions_keywords,
                         risk_score, sentiment, geographic_mentions, compliance_terms,
                         summary, source_type, source_id)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        text_hash,
                        analysis.get("text", ""),
                        analysis.get("language", ""),
                        json.dumps(analysis.get("entities", []), ensure_ascii=False),
                        json.dumps(analysis.get("sanctions_keywords", []), ensure_ascii=False),
                        analysis.get("risk_score", 0.0),
                        analysis.get("sentiment", ""),
                        json.dumps(analysis.get("geographic_mentions", []), ensure_ascii=False),
                        json.dumps(analysis.get("compliance_terms", []), ensure_ascii=False),
                        analysis.get("summary", ""),
                        analysis.get("source_type", ""),
                        analysis.get("source_id")
                    ))
                    saved_count += 1
                except Exception as e:
                    self.logger.error(f"Failed to save analysis result: {e}")
                    
            await db.commit()
            
        self.logger.info(f"Saved {saved_count} analysis results to database")
        return saved_count
        
    # 预警相关方法
    async def save_alerts(self, alerts_data: List[Dict[str, Any]]) -> int:
        """保存预警数据"""
        saved_count = 0
        
        async with aiosqlite.connect(self.db_path) as db:
            for alert in alerts_data:
                try:
                    await db.execute("""
                        INSERT OR REPLACE INTO alerts 
                        (id, title, description, level, status, source, entity_name,
                         entity_type, risk_score, keywords, geographic_mentions, metadata)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        alert.get("id", ""),
                        alert.get("title", ""),
                        alert.get("description", ""),
                        alert.get("level", ""),
                        alert.get("status", "active"),
                        alert.get("source", ""),
                        alert.get("entity_name", ""),
                        alert.get("entity_type", ""),
                        alert.get("risk_score", 0.0),
                        json.dumps(alert.get("keywords", []), ensure_ascii=False),
                        json.dumps(alert.get("geographic_mentions", []), ensure_ascii=False),
                        json.dumps(alert.get("metadata", {}), ensure_ascii=False)
                    ))
                    saved_count += 1
                except Exception as e:
                    self.logger.error(f"Failed to save alert {alert.get('id', '')}: {e}")
                    
            await db.commit()
            
        self.logger.info(f"Saved {saved_count} alerts to database")
        return saved_count
        
    async def get_alerts(self, limit: int = 100, offset: int = 0,
                        level: str = None, status: str = None) -> List[Dict]:
        """获取预警数据"""
        query = "SELECT * FROM alerts"
        params = []
        conditions = []
        
        if level:
            conditions.append("level = ?")
            params.append(level)
            
        if status:
            conditions.append("status = ?")
            params.append(status)
            
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
            
        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(query, params) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
                
    async def update_alert_status(self, alert_id: str, status: str, 
                                user: str = None) -> bool:
        """更新预警状态"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                if status == "acknowledged":
                    await db.execute("""
                        UPDATE alerts SET status = ?, acknowledged_by = ?, 
                               acknowledged_at = CURRENT_TIMESTAMP
                        WHERE id = ?
                    """, (status, user, alert_id))
                elif status == "resolved":
                    await db.execute("""
                        UPDATE alerts SET status = ?, resolved_by = ?, 
                               resolved_at = CURRENT_TIMESTAMP
                        WHERE id = ?
                    """, (status, user, alert_id))
                else:
                    await db.execute("UPDATE alerts SET status = ? WHERE id = ?", 
                                   (status, alert_id))
                    
                await db.commit()
                return True
        except Exception as e:
            self.logger.error(f"Failed to update alert status: {e}")
            return False
            
    # 监控历史相关方法
    async def save_monitoring_cycle(self, cycle_data: Dict[str, Any]) -> bool:
        """保存监控周期记录"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    INSERT INTO monitoring_history 
                    (cycle_id, start_time, end_time, duration_seconds, status,
                     total_sanctions, total_news, total_analyses, total_alerts,
                     error_message, summary)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    cycle_data.get("cycle_id", ""),
                    cycle_data.get("start_time", ""),
                    cycle_data.get("end_time", ""),
                    cycle_data.get("duration_seconds", 0),
                    cycle_data.get("status", ""),
                    cycle_data.get("total_sanctions", 0),
                    cycle_data.get("total_news", 0),
                    cycle_data.get("total_analyses", 0),
                    cycle_data.get("total_alerts", 0),
                    cycle_data.get("error_message", ""),
                    json.dumps(cycle_data, ensure_ascii=False)
                ))
                await db.commit()
                return True
        except Exception as e:
            self.logger.error(f"Failed to save monitoring cycle: {e}")
            return False
            
    # 统计和分析方法
    async def get_statistics(self) -> Dict[str, Any]:
        """获取系统统计信息"""
        stats = {}
        
        async with aiosqlite.connect(self.db_path) as db:
            # 制裁统计
            async with db.execute("SELECT COUNT(*) FROM sanctions") as cursor:
                stats["total_sanctions"] = (await cursor.fetchone())[0]
                
            # 新闻统计
            async with db.execute("SELECT COUNT(*) FROM news") as cursor:
                stats["total_news"] = (await cursor.fetchone())[0]
                
            # 预警统计
            async with db.execute("SELECT level, COUNT(*) FROM alerts GROUP BY level") as cursor:
                alert_stats = {}
                async for row in cursor:
                    alert_stats[row[0]] = row[1]
                stats["alert_by_level"] = alert_stats
                
            # 最近的监控周期
            async with db.execute("""
                SELECT * FROM monitoring_history 
                ORDER BY created_at DESC LIMIT 1
            """) as cursor:
                row = await cursor.fetchone()
                if row:
                    stats["last_monitoring_cycle"] = dict(zip(
                        [col[0] for col in cursor.description], row
                    ))
                    
        return stats
        
    async def cleanup_old_data(self, days_to_keep: int = 30) -> Dict[str, int]:
        """清理旧数据"""
        cleanup_stats = {}
        cutoff_date = datetime.now().timestamp() - (days_to_keep * 24 * 3600)
        
        async with aiosqlite.connect(self.db_path) as db:
            # 清理旧新闻
            cursor = await db.execute("""
                DELETE FROM news 
                WHERE datetime(collected_at) < datetime(?, 'unixepoch')
            """, (cutoff_date,))
            cleanup_stats["news_deleted"] = cursor.rowcount
            
            # 清理已解决的旧预警
            cursor = await db.execute("""
                DELETE FROM alerts 
                WHERE status = 'resolved' 
                AND datetime(resolved_at) < datetime(?, 'unixepoch')
            """, (cutoff_date,))
            cleanup_stats["alerts_deleted"] = cursor.rowcount
            
            # 清理旧分析结果
            cursor = await db.execute("""
                DELETE FROM analysis_results 
                WHERE datetime(created_at) < datetime(?, 'unixepoch')
            """, (cutoff_date,))
            cleanup_stats["analyses_deleted"] = cursor.rowcount
            
            await db.commit()
            
        self.logger.info(f"Cleanup completed: {cleanup_stats}")
        return cleanup_stats

# 测试函数
async def test_database():
    """测试数据库功能"""
    db = DatabaseManager("test_sanctions.db")
    
    # 初始化
    await db.initialize()
    
    # 测试数据
    test_sanctions = [
        {
            "entity_id": "OFAC-SDN-12345",
            "entity_name": "Test Entity",
            "entity_type": "Individual",
            "aliases": ["Test Alias"],
            "addresses": ["123 Test St"],
            "sanctions_list": "SDN",
            "source": "OFAC"
        }
    ]
    
    test_news = [
        {
            "title": "Test Sanctions News",
            "content": "This is a test news article about sanctions",
            "url": "https://example.com/test",
            "source": "test_source",
            "published_date": datetime.now().isoformat()
        }
    ]
    
    # 保存测试数据
    await db.save_sanctions(test_sanctions)
    await db.save_news(test_news)
    
    # 获取统计
    stats = await db.get_statistics()
    print(f"Database statistics: {stats}")
    
    print("Database test completed successfully")

if __name__ == "__main__":
    asyncio.run(test_database())
