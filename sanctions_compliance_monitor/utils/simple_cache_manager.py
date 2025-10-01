"""
简单文件缓存管理器 - 用于爬虫内容缓存
避免重复爬取和处理，支持增量更新
"""
import json
import hashlib
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
import asyncio
import aiofiles

@dataclass
class CrawlCacheEntry:
    """爬取缓存条目"""
    url: str
    content_hash: str
    title: str
    content_size: int
    crawl_timestamp: str
    last_modified: Optional[str]
    etag: Optional[str]
    source_type: str
    cache_version: str = "1.0"

class SimpleCacheManager:
    """简单文件缓存管理器"""
    
    def __init__(self, cache_file: str = "output/crawl_cache.json"):
        self.cache_file = Path(cache_file)
        self.cache: Dict[str, CrawlCacheEntry] = {}
        self.logger = self._setup_logger()
        self._ensure_cache_dir()
        self._lock = asyncio.Lock()
        
    def _setup_logger(self) -> logging.Logger:
        """设置日志"""
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        return logger
        
    def _ensure_cache_dir(self):
        """确保缓存目录存在"""
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)
        
    def _generate_content_hash(self, content: str) -> str:
        """生成内容哈希"""
        return hashlib.sha256(content.encode('utf-8')).hexdigest()[:16]
        
    def _generate_url_key(self, url: str) -> str:
        """生成URL键"""
        return hashlib.md5(url.encode('utf-8')).hexdigest()
        
    async def load_cache(self):
        """加载缓存"""
        async with self._lock:
            try:
                if self.cache_file.exists():
                    async with aiofiles.open(self.cache_file, 'r', encoding='utf-8') as f:
                        cache_data = json.loads(await f.read())
                        
                    # 转换为CrawlCacheEntry对象
                    for url_key, entry_data in cache_data.items():
                        try:
                            self.cache[url_key] = CrawlCacheEntry(**entry_data)
                        except Exception as e:
                            self.logger.warning(f"Invalid cache entry for {url_key}: {e}")
                            
                    self.logger.info(f"✅ Loaded {len(self.cache)} cache entries")
                else:
                    self.logger.info("🆕 Creating new cache file")
                    await self._save_cache()
                    
            except Exception as e:
                self.logger.error(f"❌ Failed to load cache: {e}")
                self.cache = {}
            
    async def _save_cache(self):
        """私有保存缓存方法"""
        try:
            cache_data = {
                url_key: asdict(entry) 
                for url_key, entry in self.cache.items()
            }
            
            async with aiofiles.open(self.cache_file, 'w', encoding='utf-8') as f:
                await f.write(json.dumps(cache_data, indent=2, ensure_ascii=False))
                
            self.logger.debug(f"💾 Saved {len(self.cache)} cache entries")
            
        except Exception as e:
            self.logger.error(f"❌ Failed to save cache: {e}")
            
    async def save_cache(self):
        """公共保存缓存方法"""
        async with self._lock:
            await self._save_cache()
            
    def is_cached(self, url: str, max_age_hours: int = 24) -> Tuple[bool, Optional[CrawlCacheEntry]]:
        """检查URL是否已缓存且未过期"""
        url_key = self._generate_url_key(url)
        
        if url_key not in self.cache:
            return False, None
            
        entry = self.cache[url_key]
        
        # 检查缓存是否过期
        try:
            crawl_time = datetime.fromisoformat(entry.crawl_timestamp)
            expiry_time = crawl_time + timedelta(hours=max_age_hours)
            
            if datetime.now() > expiry_time:
                self.logger.debug(f"⏰ Cache expired for {url}")
                return False, entry
                
        except Exception as e:
            self.logger.warning(f"Invalid timestamp in cache for {url}: {e}")
            return False, entry
            
        self.logger.debug(f"✅ Cache hit for {url}")
        return True, entry
        
    async def add_to_cache(
        self, 
        url: str, 
        content: str, 
        title: str = "",
        last_modified: Optional[str] = None,
        etag: Optional[str] = None,
        source_type: str = "web"
    ) -> CrawlCacheEntry:
        """添加到缓存"""
        async with self._lock:
            url_key = self._generate_url_key(url)
            content_hash = self._generate_content_hash(content)
            
            # 检查内容是否真的更新了
            if url_key in self.cache:
                existing_entry = self.cache[url_key]
                if existing_entry.content_hash == content_hash:
                    self.logger.debug(f"🔄 Content unchanged for {url}")
                    return existing_entry
                    
            entry = CrawlCacheEntry(
                url=url,
                content_hash=content_hash,
                title=title[:200],  # 限制标题长度
                content_size=len(content),
                crawl_timestamp=datetime.now().isoformat(),
                last_modified=last_modified,
                etag=etag,
                source_type=source_type
            )
            
            self.cache[url_key] = entry
            
            # 立即保存缓存
            await self._save_cache()
            
            self.logger.debug(f"🆕 Added to cache: {url} ({len(content)} chars)")
            return entry
        
    def get_cache_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        if not self.cache:
            return {
                "total_entries": 0,
                "total_size": 0,
                "oldest_entry": None,
                "newest_entry": None,
                "source_types": {}
            }
            
        total_size = sum(entry.content_size for entry in self.cache.values())
        timestamps = []
        
        for entry in self.cache.values():
            try:
                timestamps.append(datetime.fromisoformat(entry.crawl_timestamp))
            except:
                continue
        
        source_counts = {}
        for entry in self.cache.values():
            source_counts[entry.source_type] = source_counts.get(entry.source_type, 0) + 1
            
        return {
            "total_entries": len(self.cache),
            "total_size": total_size,
            "total_size_mb": round(total_size / 1024 / 1024, 2),
            "oldest_entry": min(timestamps).isoformat() if timestamps else None,
            "newest_entry": max(timestamps).isoformat() if timestamps else None,
            "source_types": source_counts
        }
        
    async def cleanup_expired_cache(self, max_age_hours: int = 24 * 7):  # 默认7天
        """清理过期缓存"""
        async with self._lock:
            expired_keys = []
            cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
            
            for url_key, entry in self.cache.items():
                try:
                    crawl_time = datetime.fromisoformat(entry.crawl_timestamp)
                    if crawl_time < cutoff_time:
                        expired_keys.append(url_key)
                except Exception:
                    # 无效时间戳也删除
                    expired_keys.append(url_key)
                    
            for key in expired_keys:
                del self.cache[key]
                
            if expired_keys:
                await self._save_cache()
                self.logger.info(f"🧹 Cleaned up {len(expired_keys)} expired cache entries")
                
            return len(expired_keys)
        
    def search_cache(self, keyword: str, source_type: Optional[str] = None) -> List[CrawlCacheEntry]:
        """搜索缓存条目"""
        results = []
        keyword_lower = keyword.lower()
        
        for entry in self.cache.values():
            # 检查源类型过滤
            if source_type and entry.source_type != source_type:
                continue
                
            # 搜索URL和标题
            if (keyword_lower in entry.url.lower() or 
                keyword_lower in entry.title.lower()):
                results.append(entry)
                
        return sorted(results, key=lambda x: x.crawl_timestamp, reverse=True)
        
    async def get_content_changes(self, url: str, new_content: str) -> Dict[str, Any]:
        """检测内容变化"""
        url_key = self._generate_url_key(url)
        new_hash = self._generate_content_hash(new_content)
        
        if url_key not in self.cache:
            return {
                "is_new": True,
                "has_changes": False,
                "content_hash": new_hash,
                "size_change": len(new_content)
            }
            
        old_entry = self.cache[url_key]
        
        return {
            "is_new": False,
            "has_changes": old_entry.content_hash != new_hash,
            "old_hash": old_entry.content_hash,
            "new_hash": new_hash,
            "size_change": len(new_content) - old_entry.content_size,
            "last_crawl": old_entry.crawl_timestamp
        }