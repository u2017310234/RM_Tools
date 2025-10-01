"""
Cache Manager
缓存管理器
"""
import redis
import json
import logging
import hashlib
from datetime import datetime, timedelta
from typing import Any, Optional, Dict, List
from functools import wraps
import asyncio
import aioredis

class CacheManager:
    """缓存管理器"""
    
    def __init__(self, redis_url: str = "redis://localhost:6379", 
                 default_ttl: int = 3600):
        self.redis_url = redis_url
        self.default_ttl = default_ttl
        self.logger = logging.getLogger(__name__)
        self._redis_pool = None
        
    async def connect(self):
        """连接到Redis"""
        try:
            self._redis_pool = aioredis.from_url(
                self.redis_url,
                encoding="utf-8",
                decode_responses=True,
                max_connections=10
            )
            # 测试连接
            await self._redis_pool.ping()
            self.logger.info("Connected to Redis successfully")
        except Exception as e:
            self.logger.error(f"Failed to connect to Redis: {e}")
            self._redis_pool = None
            
    async def disconnect(self):
        """断开Redis连接"""
        if self._redis_pool:
            await self._redis_pool.close()
            
    def _generate_key(self, prefix: str, *args, **kwargs) -> str:
        """生成缓存键"""
        # 创建一个包含所有参数的字符串
        key_data = f"{prefix}:{args}:{sorted(kwargs.items())}"
        # 生成哈希值以确保键的唯一性和长度合理
        key_hash = hashlib.md5(key_data.encode()).hexdigest()
        return f"sanctions_monitor:{prefix}:{key_hash}"
        
    async def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        if not self._redis_pool:
            return None
            
        try:
            value = await self._redis_pool.get(key)
            if value:
                return json.loads(value)
        except Exception as e:
            self.logger.error(f"Failed to get cache key {key}: {e}")
            
        return None
        
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """设置缓存值"""
        if not self._redis_pool:
            return False
            
        try:
            ttl = ttl or self.default_ttl
            serialized_value = json.dumps(value, ensure_ascii=False, default=str)
            await self._redis_pool.setex(key, ttl, serialized_value)
            return True
        except Exception as e:
            self.logger.error(f"Failed to set cache key {key}: {e}")
            
        return False
        
    async def delete(self, key: str) -> bool:
        """删除缓存键"""
        if not self._redis_pool:
            return False
            
        try:
            result = await self._redis_pool.delete(key)
            return result > 0
        except Exception as e:
            self.logger.error(f"Failed to delete cache key {key}: {e}")
            
        return False
        
    async def exists(self, key: str) -> bool:
        """检查键是否存在"""
        if not self._redis_pool:
            return False
            
        try:
            result = await self._redis_pool.exists(key)
            return result > 0
        except Exception as e:
            self.logger.error(f"Failed to check cache key {key}: {e}")
            
        return False
        
    async def clear_pattern(self, pattern: str) -> int:
        """根据模式清除缓存"""
        if not self._redis_pool:
            return 0
            
        try:
            keys = await self._redis_pool.keys(pattern)
            if keys:
                return await self._redis_pool.delete(*keys)
        except Exception as e:
            self.logger.error(f"Failed to clear cache pattern {pattern}: {e}")
            
        return 0
        
    async def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        if not self._redis_pool:
            return {}
            
        try:
            info = await self._redis_pool.info()
            return {
                "connected_clients": info.get("connected_clients", 0),
                "used_memory": info.get("used_memory", 0),
                "used_memory_human": info.get("used_memory_human", "0B"),
                "total_commands_processed": info.get("total_commands_processed", 0),
                "keyspace_hits": info.get("keyspace_hits", 0),
                "keyspace_misses": info.get("keyspace_misses", 0),
                "evicted_keys": info.get("evicted_keys", 0)
            }
        except Exception as e:
            self.logger.error(f"Failed to get cache stats: {e}")
            return {}

# 全局缓存管理器实例
cache_manager = CacheManager()

def cached(prefix: str, ttl: Optional[int] = None):
    """缓存装饰器"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # 生成缓存键
            cache_key = cache_manager._generate_key(prefix, *args, **kwargs)
            
            # 尝试从缓存获取
            cached_result = await cache_manager.get(cache_key)
            if cached_result is not None:
                cache_manager.logger.debug(f"Cache hit for key: {cache_key}")
                return cached_result
                
            # 执行原函数
            result = await func(*args, **kwargs)
            
            # 存储到缓存
            if result is not None:
                await cache_manager.set(cache_key, result, ttl)
                cache_manager.logger.debug(f"Cached result for key: {cache_key}")
                
            return result
            
        return wrapper
    return decorator

class CacheService:
    """缓存服务类，提供业务相关的缓存方法"""
    
    def __init__(self, cache_manager: CacheManager):
        self.cache = cache_manager
        
    @cached("sanctions_list", ttl=3600)  # 缓存1小时
    async def get_sanctions_cache(self, source: str, limit: int = 100) -> List[Dict]:
        """获取制裁数据缓存"""
        # 这个方法会被装饰器处理，实际的数据获取逻辑应该在调用方
        pass
        
    @cached("news_analysis", ttl=1800)  # 缓存30分钟
    async def get_news_analysis_cache(self, text_hash: str) -> Dict:
        """获取新闻分析结果缓存"""
        pass
        
    @cached("risk_scores", ttl=600)  # 缓存10分钟
    async def get_risk_scores_cache(self, entity_id: str) -> Dict:
        """获取风险评分缓存"""
        pass
        
    async def cache_sanctions_data(self, sanctions_data: List[Dict], 
                                  source: str = "all") -> bool:
        """缓存制裁数据"""
        key = self.cache._generate_key("sanctions_data", source)
        return await self.cache.set(key, sanctions_data, ttl=3600)
        
    async def cache_analysis_result(self, text_hash: str, 
                                  analysis_result: Dict) -> bool:
        """缓存分析结果"""
        key = self.cache._generate_key("analysis_result", text_hash)
        return await self.cache.set(key, analysis_result, ttl=1800)
        
    async def get_cached_sanctions(self, source: str = "all") -> Optional[List[Dict]]:
        """获取缓存的制裁数据"""
        key = self.cache._generate_key("sanctions_data", source)
        return await self.cache.get(key)
        
    async def get_cached_analysis(self, text_hash: str) -> Optional[Dict]:
        """获取缓存的分析结果"""
        key = self.cache._generate_key("analysis_result", text_hash)
        return await self.cache.get(key)
        
    async def clear_all_cache(self) -> int:
        """清除所有缓存"""
        return await self.cache.clear_pattern("sanctions_monitor:*")
        
    async def clear_expired_cache(self) -> int:
        """清除过期缓存（Redis会自动处理，这里只是统计）"""
        stats = await self.cache.get_stats()
        return stats.get("evicted_keys", 0)
        
    async def warmup_cache(self, db_manager):
        """预热缓存"""
        try:
            # 预加载热门制裁数据
            sanctions = await db_manager.get_sanctions(limit=500)
            await self.cache_sanctions_data(sanctions)
            
            # 预加载最近的分析结果
            recent_analyses = await db_manager.get_analysis_results(limit=100)
            for analysis in recent_analyses:
                text_hash = analysis.get("text_hash")
                if text_hash:
                    await self.cache_analysis_result(text_hash, analysis)
                    
            self.cache.logger.info("Cache warmup completed")
            return True
            
        except Exception as e:
            self.cache.logger.error(f"Cache warmup failed: {e}")
            return False

# 创建缓存服务实例
cache_service = CacheService(cache_manager)

# 异步上下文管理器
class CacheContext:
    """缓存上下文管理器"""
    
    def __init__(self, cache_manager: CacheManager):
        self.cache = cache_manager
        
    async def __aenter__(self):
        await self.cache.connect()
        return self.cache
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.cache.disconnect()

# 使用示例
async def example_usage():
    """使用示例"""
    async with CacheContext(cache_manager) as cache:
        # 设置缓存
        await cache.set("test_key", {"data": "test_value"}, ttl=300)
        
        # 获取缓存
        result = await cache.get("test_key")
        print(f"Cached result: {result}")
        
        # 获取统计信息
        stats = await cache.get_stats()
        print(f"Cache stats: {stats}")

if __name__ == "__main__":
    asyncio.run(example_usage())
