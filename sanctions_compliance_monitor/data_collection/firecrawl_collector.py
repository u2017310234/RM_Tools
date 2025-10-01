"""
Firecrawl MCP Client for Enhanced Web Crawling
使用 Firecrawl MCP 进行智能网页爬取
"""
import asyncio
import aiohttp
import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from urllib.parse import urljoin, urlparse
import feedparser
from bs4 import BeautifulSoup
from utils.simple_cache_manager import SimpleCacheManager
import json
import logging
import asyncio
import aiohttp
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime, timezone
import urllib.parse

@dataclass
class CrawlResult:
    """爬取结果"""
    url: str
    title: str
    content: str
    markdown: str
    html: str
    metadata: Dict[str, Any]
    links: List[str]
    images: List[str]
    success: bool
    error_message: str
    crawl_time: str

class FirecrawlMCPClient:
    """Firecrawl MCP 客户端"""
    
    def __init__(self, config_path: str = "config/mcp_config.json"):
        self.logger = self._setup_logger()
        self.config = self._load_config(config_path)
        self.api_key = self.config.get("apis", {}).get("firecrawl", {}).get("api_key", "")
        if not self.api_key or self.api_key.startswith("${"):
            import os
            self.api_key = os.getenv("FIRECRAWL_API_KEY", "")
            
        self.base_url = self.config.get("apis", {}).get("firecrawl", {}).get("base_url", "https://api.firecrawl.dev")
        self.session = None
        
        # 初始化缓存管理器
        self.cache_manager = SimpleCacheManager("output/crawl_cache.json")
        
        # 统计信息
        self.stats = {
            "total_crawls": 0,
            "successful_crawls": 0,
            "failed_crawls": 0,
            "cache_hits": 0,
            "cache_misses": 0
        }
        
    def _setup_logger(self) -> logging.Logger:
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
        
    def _load_config(self, config_path: str) -> Dict:
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_content = f.read()
                
            # 替换环境变量
            import os
            import re
            def replace_env_var(match):
                env_var = match.group(1)
                return os.getenv(env_var, match.group(0))
                
            config_content = re.sub(r'\$\{([^}]+)\}', replace_env_var, config_content)
            
            return json.loads(config_content)
        except Exception as e:
            self.logger.error(f"Failed to load config: {e}")
            return {}
            
    async def __aenter__(self):
        """异步上下文管理器入口"""
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=60),
            headers={
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
        )
        
        # 初始化缓存
        await self.cache_manager.load_cache()
        
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        if self.session:
            await self.session.close()
            
        # 保存缓存
        await self.cache_manager.save_cache()
            
    async def crawl_url(self, url: str, options: Optional[Dict] = None, max_cache_age_hours: int = 24) -> CrawlResult:
        """爬取单个URL"""
        self.stats["total_crawls"] += 1
        
        # 检查缓存
        is_cached, cache_entry = self.cache_manager.is_cached(url, max_cache_age_hours)
        if is_cached and cache_entry:
            self.stats["cache_hits"] += 1
            self.logger.debug(f"🎯 Cache hit: {url}")
            return CrawlResult(
                url=url,
                title=cache_entry.title,
                content="[Content retrieved from cache]",
                markdown="",
                html="",
                metadata={"cached": True, "cache_timestamp": cache_entry.crawl_timestamp},
                links=[],
                images=[],
                success=True,
                error_message="",
                crawl_time=cache_entry.crawl_timestamp
            )
            
        self.stats["cache_misses"] += 1
        
        if not self.api_key:
            self.logger.warning("⚠️  Firecrawl API key not configured, using fallback crawling")
            return await self._fallback_crawl(url)
            
        try:
            payload = {
                "url": url,
                "formats": ["markdown", "html"],
                "includeTags": ["title", "meta", "p", "h1", "h2", "h3", "article", "div", "span"],
                "excludeTags": ["script", "style", "nav", "footer", "ads"],
                "onlyMainContent": True,
                "waitFor": 2000,
                **(options or {})
            }
            
            async with self.session.post(f"{self.base_url}/v1/scrape", json=payload) as response:
                if response.status == 200:
                    data = await response.json()
                    result = self._parse_firecrawl_response(url, data)
                    
                    # 如果爬取成功，添加到缓存
                    if result.success and result.content:
                        await self.cache_manager.add_to_cache(
                            url=url,
                            content=result.content,
                            title=result.title,
                            source_type="firecrawl"
                        )
                        self.stats["successful_crawls"] += 1
                    else:
                        self.stats["failed_crawls"] += 1
                        
                    return result
                else:
                    error_msg = f"Firecrawl API error: {response.status}"
                    self.logger.error(error_msg)
                    self.stats["failed_crawls"] += 1
                    return self._create_error_result(url, error_msg)
                    
        except Exception as e:
            self.logger.error(f"Failed to crawl {url}: {e}")
            return await self._fallback_crawl(url)
            
    async def crawl_multiple_urls(self, urls: List[str], options: Optional[Dict] = None) -> List[CrawlResult]:
        """批量爬取URLs"""
        if not self.api_key:
            self.logger.warning("⚠️  Firecrawl API key not configured, using fallback crawling")
            results = []
            for url in urls:
                result = await self._fallback_crawl(url)
                results.append(result)
                await asyncio.sleep(1)  # 避免过快请求
            return results
            
        try:
            payload = {
                "urls": urls,
                "formats": ["markdown", "html"],
                "includeTags": ["title", "meta", "p", "h1", "h2", "h3", "article"],
                "excludeTags": ["script", "style", "nav", "footer"],
                "onlyMainContent": True,
                "waitFor": 2000,
                **(options or {})
            }
            
            async with self.session.post(f"{self.base_url}/v1/batch-scrape", json=payload) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._parse_batch_response(urls, data)
                else:
                    self.logger.error(f"Batch crawl failed: {response.status}")
                    # 降级到单个爬取
                    return await self._fallback_batch_crawl(urls)
                    
        except Exception as e:
            self.logger.error(f"Batch crawl error: {e}")
            return await self._fallback_batch_crawl(urls)
            
    async def crawl_news_sources(self, sources_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """爬取新闻源"""
        all_news = []
        
        for source_name, config in sources_config.items():
            if not config.get("enabled", True):
                continue
                
            self.logger.info(f"Crawling news from {source_name}")
            
            try:
                if config.get("type") == "rss":
                    news_items = await self._crawl_rss_with_firecrawl(source_name, config)
                elif config.get("type") == "web":
                    news_items = await self._crawl_web_with_firecrawl(source_name, config)
                else:
                    self.logger.warning(f"Unsupported source type for {source_name}")
                    continue
                    
                all_news.extend(news_items)
                self.logger.info(f"Collected {len(news_items)} articles from {source_name}")
                
                # 添加延迟避免API限制
                await asyncio.sleep(2)
                
            except Exception as e:
                self.logger.error(f"Failed to crawl {source_name}: {e}")
                
        return all_news
        
    async def _crawl_rss_with_firecrawl(self, source_name: str, config: Dict) -> List[Dict[str, Any]]:
        """使用 Firecrawl 爬取 RSS 源"""
        rss_url = config.get("rss_url", "")
        if not rss_url:
            return []
            
        # 首先爬取RSS页面获取文章链接
        rss_result = await self.crawl_url(rss_url)
        if not rss_result.success:
            return []
            
        # 从RSS内容中提取文章链接
        article_urls = self._extract_article_urls_from_rss(rss_result.content)
        
        # 限制文章数量
        max_items = config.get("max_items", 10)
        article_urls = article_urls[:max_items]
        
        # 批量爬取文章内容
        if article_urls:
            crawl_results = await self.crawl_multiple_urls(article_urls)
            
            news_items = []
            for result in crawl_results:
                if result.success and self._is_sanctions_related(result.content, config.get("keywords", [])):
                    news_item = {
                        "source": source_name,
                        "title": result.title,
                        "content": result.content,
                        "markdown": result.markdown,
                        "url": result.url,
                        "published_date": self._extract_date_from_content(result.content),
                        "collected_at": datetime.now(timezone.utc).isoformat(),
                        "type": "rss",
                        "metadata": result.metadata,
                        "crawl_method": "firecrawl"
                    }
                    news_items.append(news_item)
                    
            return news_items
            
        return []
        
    async def _crawl_web_with_firecrawl(self, source_name: str, config: Dict) -> List[Dict[str, Any]]:
        """使用 Firecrawl 爬取网页新闻"""
        base_url = config.get("base_url", "")
        if not base_url:
            return []
            
        # 爬取主页面
        main_result = await self.crawl_url(base_url)
        if not main_result.success:
            return []
            
        # 从主页面提取文章链接
        article_urls = self._extract_article_urls_from_html(main_result.html, base_url)
        
        # 限制文章数量
        max_items = config.get("max_items", 10)
        article_urls = article_urls[:max_items]
        
        # 批量爬取文章
        if article_urls:
            crawl_results = await self.crawl_multiple_urls(article_urls)
            
            news_items = []
            for result in crawl_results:
                if result.success and self._is_sanctions_related(result.content, config.get("keywords", [])):
                    news_item = {
                        "source": source_name,
                        "title": result.title,
                        "content": result.content,
                        "markdown": result.markdown,
                        "url": result.url,
                        "published_date": self._extract_date_from_content(result.content),
                        "collected_at": datetime.now(timezone.utc).isoformat(),
                        "type": "web",
                        "metadata": result.metadata,
                        "crawl_method": "firecrawl"
                    }
                    news_items.append(news_item)
                    
            return news_items
            
        return []
        
    def _parse_firecrawl_response(self, url: str, data: Dict) -> CrawlResult:
        """解析 Firecrawl 响应"""
        try:
            success = data.get("success", False)
            if success:
                content_data = data.get("data", {})
                return CrawlResult(
                    url=url,
                    title=content_data.get("title", ""),
                    content=content_data.get("content", ""),
                    markdown=content_data.get("markdown", ""),
                    html=content_data.get("html", ""),
                    metadata=content_data.get("metadata", {}),
                    links=content_data.get("links", []),
                    images=content_data.get("images", []),
                    success=True,
                    error_message="",
                    crawl_time=datetime.now(timezone.utc).isoformat()
                )
            else:
                error_msg = data.get("error", "Unknown error")
                return self._create_error_result(url, error_msg)
                
        except Exception as e:
            return self._create_error_result(url, str(e))
            
    def _parse_batch_response(self, urls: List[str], data: Dict) -> List[CrawlResult]:
        """解析批量响应"""
        results = []
        try:
            batch_data = data.get("data", [])
            for i, url in enumerate(urls):
                if i < len(batch_data):
                    item_data = batch_data[i]
                    if item_data.get("success", False):
                        content = item_data.get("data", {})
                        result = CrawlResult(
                            url=url,
                            title=content.get("title", ""),
                            content=content.get("content", ""),
                            markdown=content.get("markdown", ""),
                            html=content.get("html", ""),
                            metadata=content.get("metadata", {}),
                            links=content.get("links", []),
                            images=content.get("images", []),
                            success=True,
                            error_message="",
                            crawl_time=datetime.now(timezone.utc).isoformat()
                        )
                    else:
                        result = self._create_error_result(url, item_data.get("error", "Unknown error"))
                else:
                    result = self._create_error_result(url, "No data returned")
                    
                results.append(result)
                
        except Exception as e:
            # 如果解析失败，为所有URL创建错误结果
            for url in urls:
                results.append(self._create_error_result(url, str(e)))
                
        return results
        
    async def _fallback_crawl(self, url: str) -> CrawlResult:
        """降级爬取方法（使用传统方法）"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        html = await response.text()
                        # 简单的内容提取
                        from bs4 import BeautifulSoup
                        soup = BeautifulSoup(html, 'html.parser')
                        
                        title = ""
                        title_tag = soup.find('title')
                        if title_tag:
                            title = title_tag.get_text().strip()
                            
                        # 提取主要文本内容
                        content = ""
                        for tag in soup.find_all(['p', 'article', 'div']):
                            content += tag.get_text() + " "
                            
                        result = CrawlResult(
                            url=url,
                            title=title,
                            content=content.strip(),
                            markdown="",
                            html=html,
                            metadata={},
                            links=[],
                            images=[],
                            success=True,
                            error_message="",
                            crawl_time=datetime.now(timezone.utc).isoformat()
                        )
                        
                        # 添加到缓存
                        if result.success and result.content:
                            await self.cache_manager.add_to_cache(
                                url=url,
                                content=result.content,
                                title=result.title,
                                source_type="fallback"
                            )
                            self.stats["successful_crawls"] += 1
                        else:
                            self.stats["failed_crawls"] += 1
                            
                        return result
                    else:
                        self.stats["failed_crawls"] += 1
                        return self._create_error_result(url, f"HTTP {response.status}")
                        
        except Exception as e:
            self.stats["failed_crawls"] += 1
            return self._create_error_result(url, str(e))
            
    async def _fallback_batch_crawl(self, urls: List[str]) -> List[CrawlResult]:
        """降级批量爬取"""
        results = []
        for url in urls:
            result = await self._fallback_crawl(url)
            results.append(result)
            await asyncio.sleep(1)  # 避免过快请求
        return results
        
    def get_stats(self) -> Dict[str, Any]:
        """获取爬取和缓存统计信息"""
        cache_stats = self.cache_manager.get_cache_stats()
        return {
            "crawl_stats": self.stats,
            "cache_stats": cache_stats,
            "cache_hit_rate": (
                self.stats["cache_hits"] / max(self.stats["total_crawls"], 1) * 100
            )
        }
        
    async def cleanup_cache(self, max_age_hours: int = 24 * 7):
        """清理过期缓存"""
        return await self.cache_manager.cleanup_expired_cache(max_age_hours)
        
    def search_cache(self, keyword: str, source_type: Optional[str] = None):
        """搜索缓存"""
        return self.cache_manager.search_cache(keyword, source_type)
        
    def _create_error_result(self, url: str, error_message: str) -> CrawlResult:
        """创建错误结果"""
        return CrawlResult(
            url=url,
            title="",
            content="",
            markdown="",
            html="",
            metadata={},
            links=[],
            images=[],
            success=False,
            error_message=error_message,
            crawl_time=datetime.now(timezone.utc).isoformat()
        )
        
    def _extract_article_urls_from_rss(self, rss_content: str) -> List[str]:
        """从RSS内容中提取文章URL"""
        import re
        urls = []
        
        # 简单的URL提取（可以根据需要改进）
        url_pattern = r'https?://[^\s<>"\']+(?:/[^\s<>"\']*)?'
        found_urls = re.findall(url_pattern, rss_content)
        
        # 过滤和清理URL
        for url in found_urls:
            if any(domain in url for domain in ['reuters.com', 'bloomberg.com', 'ft.com', 'treasury.gov']):
                if url not in urls:  # 去重
                    urls.append(url)
                    
        return urls[:20]  # 限制数量
        
    def _extract_article_urls_from_html(self, html_content: str, base_url: str) -> List[str]:
        """从HTML内容中提取文章URL"""
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html_content, 'html.parser')
            
            urls = []
            for link in soup.find_all('a', href=True):
                href = link['href']
                if href.startswith('/'):
                    full_url = urllib.parse.urljoin(base_url, href)
                elif href.startswith('http'):
                    full_url = href
                else:
                    continue
                    
                # 简单的文章URL过滤
                if any(keyword in href.lower() for keyword in ['article', 'news', 'story', 'post']):
                    if full_url not in urls:
                        urls.append(full_url)
                        
            return urls[:15]  # 限制数量
            
        except Exception as e:
            self.logger.error(f"Failed to extract URLs from HTML: {e}")
            return []
            
    def _is_sanctions_related(self, content: str, keywords: List[str]) -> bool:
        """检查内容是否与制裁相关"""
        if not content:
            return False
            
        content_lower = content.lower()
        
        # 默认制裁关键词
        default_keywords = ["sanction", "sanctions", "ofac", "embargo", "compliance", "violation"]
        all_keywords = list(set(default_keywords + keywords))
        
        return any(keyword.lower() in content_lower for keyword in all_keywords)
        
    def _extract_date_from_content(self, content: str) -> str:
        """从内容中提取日期"""
        import re
        from datetime import datetime
        
        # 简单的日期提取
        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',
            r'\d{2}/\d{2}/\d{4}',
            r'\w+ \d{1,2}, \d{4}'
        ]
        
        for pattern in date_patterns:
            matches = re.findall(pattern, content)
            if matches:
                try:
                    # 尝试解析第一个找到的日期
                    from dateutil import parser
                    parsed_date = parser.parse(matches[0])
                    return parsed_date.isoformat()
                except:
                    continue
                    
        return datetime.now(timezone.utc).isoformat()