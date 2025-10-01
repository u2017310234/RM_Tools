"""
News Collector
新闻数据收集器
"""
import asyncio
import aiohttp
import feedparser
import logging
import json
import re
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import time

class NewsCollector:
    """新闻收集器"""
    
    def __init__(self, config_path: str):
        self.logger = logging.getLogger(__name__)
        self.config = self._load_config(config_path)
        self.session = None
        self.collected_urls = set()  # 防止重复收集
        
    def _load_config(self, config_path: str) -> Dict:
        """加载配置文件"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Failed to load config: {e}")
            return {}
            
    async def __aenter__(self):
        """异步上下文管理器入口"""
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30),
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        if self.session:
            await self.session.close()
            
    async def collect_all_news(self) -> List[Dict[str, Any]]:
        """收集所有配置的新闻源"""
        all_news = []
        
        for source_name, source_config in self.config.items():
            if not source_config.get("enabled", True):
                continue
                
            self.logger.info(f"Collecting news from {source_name}")
            
            try:
                news_items = await self._collect_from_source(source_name, source_config)
                all_news.extend(news_items)
                self.logger.info(f"Collected {len(news_items)} articles from {source_name}")
                
                # 添加延迟避免被封IP
                await asyncio.sleep(2)
                
            except Exception as e:
                self.logger.error(f"Failed to collect from {source_name}: {e}")
                
        return all_news
        
    async def _collect_from_source(self, source_name: str, config: Dict) -> List[Dict[str, Any]]:
        """从单个新闻源收集数据"""
        source_type = config.get("type", "rss")
        
        if source_type == "rss":
            return await self._collect_from_rss(source_name, config)
        elif source_type == "web":
            return await self._collect_from_web(source_name, config)
        elif source_type == "api":
            return await self._collect_from_api(source_name, config)
        else:
            self.logger.error(f"Unknown source type: {source_type}")
            return []
            
    async def _collect_from_rss(self, source_name: str, config: Dict) -> List[Dict[str, Any]]:
        """从RSS源收集新闻"""
        news_items = []
        rss_url = config.get("rss_url")
        
        if not rss_url:
            return news_items
            
        try:
            async with self.session.get(rss_url) as response:
                if response.status == 200:
                    content = await response.text()
                    feed = feedparser.parse(content)
                    
                    for entry in feed.entries[:config.get("max_items", 50)]:
                        # 检查是否包含制裁相关关键词
                        title = entry.get("title", "")
                        summary = entry.get("summary", "")
                        
                        if self._is_sanctions_related(title + " " + summary):
                            news_item = {
                                "source": source_name,
                                "title": title,
                                "content": summary,
                                "url": entry.get("link", ""),
                                "published_date": self._parse_date(entry.get("published")),
                                "collected_at": datetime.now(timezone.utc).isoformat(),
                                "type": "rss"
                            }
                            
                            # 尝试获取完整文章内容
                            if news_item["url"] and news_item["url"] not in self.collected_urls:
                                full_content = await self._extract_full_content(news_item["url"])
                                if full_content:
                                    news_item["content"] = full_content
                                    
                                self.collected_urls.add(news_item["url"])
                                news_items.append(news_item)
                                
        except Exception as e:
            self.logger.error(f"Failed to collect RSS from {source_name}: {e}")
            
        return news_items
        
    async def _collect_from_web(self, source_name: str, config: Dict) -> List[Dict[str, Any]]:
        """从网页收集新闻"""
        news_items = []
        base_url = config.get("base_url")
        
        if not base_url:
            return news_items
            
        try:
            async with self.session.get(base_url) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # 根据配置的选择器提取文章链接
                    article_selector = config.get("article_selector", "a")
                    title_selector = config.get("title_selector")
                    
                    articles = soup.select(article_selector)
                    
                    for article in articles[:config.get("max_items", 20)]:
                        try:
                            # 提取标题和链接
                            if title_selector:
                                title_elem = article.select_one(title_selector)
                                title = title_elem.text.strip() if title_elem else ""
                            else:
                                title = article.text.strip()
                                
                            link = article.get("href", "")
                            if link:
                                link = urljoin(base_url, link)
                                
                            if link and link not in self.collected_urls and self._is_sanctions_related(title):
                                # 获取完整文章内容
                                content = await self._extract_full_content(link)
                                
                                if content:
                                    news_item = {
                                        "source": source_name,
                                        "title": title,
                                        "content": content,
                                        "url": link,
                                        "published_date": datetime.now(timezone.utc).isoformat(),
                                        "collected_at": datetime.now(timezone.utc).isoformat(),
                                        "type": "web"
                                    }
                                    
                                    self.collected_urls.add(link)
                                    news_items.append(news_item)
                                    
                                    # 延迟避免过于频繁的请求
                                    await asyncio.sleep(1)
                                    
                        except Exception as e:
                            self.logger.error(f"Error processing article: {e}")
                            
        except Exception as e:
            self.logger.error(f"Failed to collect web articles from {source_name}: {e}")
            
        return news_items
        
    async def _collect_from_api(self, source_name: str, config: Dict) -> List[Dict[str, Any]]:
        """从API收集新闻"""
        news_items = []
        api_url = config.get("api_url")
        api_key = config.get("api_key")
        
        if not api_url:
            return news_items
            
        try:
            headers = {}
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"
                
            params = config.get("params", {})
            # 添加制裁相关的搜索关键词
            params["q"] = "sanctions OR embargo OR OFAC OR compliance"
            
            async with self.session.get(api_url, headers=headers, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    # 根据不同API的响应格式解析
                    articles = self._parse_api_response(data, config)
                    
                    for article in articles[:config.get("max_items", 50)]:
                        news_item = {
                            "source": source_name,
                            "title": article.get("title", ""),
                            "content": article.get("content", article.get("description", "")),
                            "url": article.get("url", ""),
                            "published_date": article.get("publishedAt", ""),
                            "collected_at": datetime.now(timezone.utc).isoformat(),
                            "type": "api"
                        }
                        
                        if self._is_sanctions_related(news_item["title"] + " " + news_item["content"]):
                            news_items.append(news_item)
                            
        except Exception as e:
            self.logger.error(f"Failed to collect from API {source_name}: {e}")
            
        return news_items
        
    def _parse_api_response(self, data: Dict, config: Dict) -> List[Dict]:
        """解析API响应"""
        articles_key = config.get("articles_key", "articles")
        articles = data.get(articles_key, [])
        
        if not isinstance(articles, list):
            return []
            
        return articles
        
    async def _extract_full_content(self, url: str) -> Optional[str]:
        """提取文章的完整内容"""
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # 移除不需要的元素
                    for element in soup(["script", "style", "nav", "footer", "aside", "ads"]):
                        element.decompose()
                        
                    # 尝试不同的内容选择器
                    content_selectors = [
                        "article",
                        ".article-content",
                        ".post-content", 
                        ".entry-content",
                        ".content",
                        "main",
                        ".story-body"
                    ]
                    
                    content = ""
                    for selector in content_selectors:
                        elements = soup.select(selector)
                        if elements:
                            content = " ".join([elem.get_text().strip() for elem in elements])
                            break
                            
                    # 如果没有找到特定选择器，使用整个body
                    if not content:
                        body = soup.find("body")
                        if body:
                            content = body.get_text().strip()
                            
                    # 清理文本
                    content = re.sub(r'\s+', ' ', content)
                    content = content.strip()
                    
                    # 限制内容长度
                    max_length = 10000
                    if len(content) > max_length:
                        content = content[:max_length] + "..."
                        
                    return content if len(content) > 100 else None
                    
        except Exception as e:
            self.logger.error(f"Failed to extract content from {url}: {e}")
            
        return None
        
    def _is_sanctions_related(self, text: str) -> bool:
        """检查文本是否与制裁相关"""
        if not text:
            return False
            
        # 制裁相关关键词
        sanctions_keywords = [
            "sanction", "sanctions", "embargo", "blacklist", "OFAC", 
            "制裁", "禁运", "黑名单", "冻结", "限制",
            "compliance", "violation", "penalty", "fine",
            "合规", "违规", "处罚", "罚款",
            "treasury", "department", "financial", "banking",
            "财政部", "金融", "银行", "监管"
        ]
        
        text_lower = text.lower()
        
        for keyword in sanctions_keywords:
            if keyword.lower() in text_lower:
                return True
                
        return False
        
    def _parse_date(self, date_str: str) -> str:
        """解析日期字符串"""
        if not date_str:
            return datetime.now(timezone.utc).isoformat()
            
        try:
            # 尝试解析不同的日期格式
            import dateutil.parser
            parsed_date = dateutil.parser.parse(date_str)
            return parsed_date.isoformat()
        except:
            return datetime.now(timezone.utc).isoformat()
            
    def get_statistics(self) -> Dict[str, int]:
        """获取收集统计信息"""
        return {
            "total_urls_collected": len(self.collected_urls)
        }

# 测试函数
async def test_news_collector():
    """测试新闻收集器"""
    import json
    
    # 创建测试配置
    test_config = {
        "reuters_sanctions": {
            "enabled": True,
            "type": "rss",
            "rss_url": "https://www.reuters.com/news/archive/sanctions",
            "max_items": 10
        },
        "treasury_ofac": {
            "enabled": True,
            "type": "web",
            "base_url": "https://home.treasury.gov/news/press-releases",
            "article_selector": "a.field-item",
            "max_items": 5
        }
    }
    
    # 保存测试配置
    with open("test_news_config.json", "w") as f:
        json.dump(test_config, f, indent=2)
        
    # 测试收集器
    async with NewsCollector("test_news_config.json") as collector:
        news = await collector.collect_all_news()
        print(f"Collected {len(news)} news articles")
        
        for article in news[:3]:
            print(f"Title: {article['title'][:100]}...")
            print(f"Source: {article['source']}")
            print(f"URL: {article['url']}")
            print("-" * 50)

if __name__ == "__main__":
    asyncio.run(test_news_collector())
