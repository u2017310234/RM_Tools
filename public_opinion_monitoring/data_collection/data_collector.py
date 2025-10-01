"""
数据采集模块 - 支持多渠道舆情数据采集
Data Collection Module - Multi-channel Public Opinion Data Collection
"""

import asyncio
import aiohttp
import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import json
import hashlib
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import time
import re

@dataclass
class Article:
    """文章数据结构"""
    id: str
    title: str
    content: str
    url: str
    source: str
    published_time: datetime
    author: Optional[str] = None
    category: Optional[str] = None
    tags: List[str] = None
    sentiment_score: Optional[float] = None

class DataCollector:
    """多源数据采集器"""
    
    def __init__(self, config_path: str = "config/data_sources.json"):
        self.logger = logging.getLogger(__name__)
        self.config = self._load_config(config_path)
        self.session = None
        self.collected_ids = set()  # 用于去重
        
    def _load_config(self, config_path: str) -> Dict:
        """加载数据源配置"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.warning(f"配置文件 {config_path} 未找到，使用默认配置")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict:
        """默认数据源配置"""
        return {
            "rss_sources": [
                {
                    "name": "新浪财经",
                    "url": "http://rss.sina.com.cn/roll/finance/hot_roll.xml",
                    "category": "finance"
                },
                {
                    "name": "人民网",
                    "url": "http://www.people.com.cn/rss/politics.xml",
                    "category": "politics"
                }
            ],
            "news_websites": [
                {
                    "name": "财经网",
                    "base_url": "http://www.caijing.com.cn",
                    "list_selector": ".news-list a",
                    "title_selector": "h1",
                    "content_selector": ".article-content",
                    "category": "finance"
                }
            ],
            "social_media": [
                {
                    "platform": "weibo",
                    "api_endpoint": "/api/weibo/search",
                    "auth_required": True
                }
            ],
            "government_sources": [
                {
                    "name": "上交所公告",
                    "url": "http://www.sse.com.cn/disclosure/listedinfo/announcement/",
                    "category": "announcement"
                }
            ]
        }
    
    async def start_collection(self):
        """启动数据采集"""
        self.session = aiohttp.ClientSession()
        try:
            tasks = []
            
            # RSS源采集
            for source in self.config.get("rss_sources", []):
                tasks.append(self._collect_rss(source))
            
            # 新闻网站采集
            for source in self.config.get("news_websites", []):
                tasks.append(self._collect_news_website(source))
            
            # 社交媒体采集
            for source in self.config.get("social_media", []):
                tasks.append(self._collect_social_media(source))
            
            # 政府公告采集
            for source in self.config.get("government_sources", []):
                tasks.append(self._collect_government_announcements(source))
            
            # 并发执行所有采集任务
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 处理结果
            all_articles = []
            for result in results:
                if isinstance(result, list):
                    all_articles.extend(result)
                elif isinstance(result, Exception):
                    self.logger.error(f"采集错误: {result}")
            
            # 去重处理
            unique_articles = self._deduplicate_articles(all_articles)
            
            self.logger.info(f"采集完成，共获取 {len(unique_articles)} 篇文章")
            return unique_articles
            
        finally:
            await self.session.close()
    
    async def _collect_rss(self, source: Dict) -> List[Article]:
        """采集RSS源数据"""
        articles = []
        try:
            self.logger.info(f"开始采集RSS源: {source['name']}")
            
            async with self.session.get(source['url']) as response:
                content = await response.text()
                feed = feedparser.parse(content)
                
                for entry in feed.entries:
                    article = Article(
                        id=self._generate_id(entry.title + entry.link),
                        title=entry.title,
                        content=getattr(entry, 'summary', ''),
                        url=entry.link,
                        source=source['name'],
                        published_time=self._parse_time(getattr(entry, 'published', '')),
                        category=source.get('category'),
                        author=getattr(entry, 'author', None)
                    )
                    articles.append(article)
                    
            self.logger.info(f"RSS源 {source['name']} 采集完成，获取 {len(articles)} 篇文章")
            
        except Exception as e:
            self.logger.error(f"RSS采集错误 {source['name']}: {e}")
            
        return articles
    
    async def _collect_news_website(self, source: Dict) -> List[Article]:
        """采集新闻网站数据"""
        articles = []
        try:
            self.logger.info(f"开始采集新闻网站: {source['name']}")
            
            # 获取文章列表页
            async with self.session.get(source['base_url']) as response:
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                
                # 提取文章链接
                links = soup.select(source['list_selector'])[:10]  # 限制数量
                
                for link in links:
                    article_url = link.get('href')
                    if not article_url.startswith('http'):
                        article_url = source['base_url'] + article_url
                    
                    # 获取文章详情
                    article = await self._fetch_article_detail(
                        article_url, source
                    )
                    if article:
                        articles.append(article)
                        
            self.logger.info(f"新闻网站 {source['name']} 采集完成，获取 {len(articles)} 篇文章")
            
        except Exception as e:
            self.logger.error(f"新闻网站采集错误 {source['name']}: {e}")
            
        return articles
    
    async def _fetch_article_detail(self, url: str, source: Dict) -> Optional[Article]:
        """获取文章详情"""
        try:
            async with self.session.get(url) as response:
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                
                # 提取标题
                title_elem = soup.select_one(source['title_selector'])
                title = title_elem.text.strip() if title_elem else ''
                
                # 提取内容
                content_elem = soup.select_one(source['content_selector'])
                content = content_elem.text.strip() if content_elem else ''
                
                if title and content:
                    return Article(
                        id=self._generate_id(title + url),
                        title=title,
                        content=content,
                        url=url,
                        source=source['name'],
                        published_time=datetime.now(),
                        category=source.get('category')
                    )
                    
        except Exception as e:
            self.logger.error(f"获取文章详情错误 {url}: {e}")
            
        return None
    
    async def _collect_social_media(self, source: Dict) -> List[Article]:
        """采集社交媒体数据"""
        articles = []
        try:
            self.logger.info(f"开始采集社交媒体: {source['platform']}")
            
            # 这里应该调用具体的社交媒体API
            # 由于API限制，这里提供模拟数据
            sample_posts = [
                {
                    "id": "weibo_001",
                    "content": "某大型企业发布Q3财报，营收同比增长15%，超出市场预期。",
                    "author": "财经观察员",
                    "timestamp": datetime.now() - timedelta(hours=2),
                    "likes": 1200,
                    "reposts": 300
                },
                {
                    "id": "weibo_002", 
                    "content": "环保部门对某化工企业进行突击检查，发现多项违规问题。",
                    "author": "环保监督",
                    "timestamp": datetime.now() - timedelta(hours=1),
                    "likes": 800,
                    "reposts": 450
                }
            ]
            
            for post in sample_posts:
                article = Article(
                    id=post['id'],
                    title=post['content'][:50] + "...",
                    content=post['content'],
                    url=f"https://{source['platform']}.com/post/{post['id']}",
                    source=source['platform'],
                    published_time=post['timestamp'],
                    author=post['author']
                )
                articles.append(article)
                
            self.logger.info(f"社交媒体 {source['platform']} 采集完成，获取 {len(articles)} 条数据")
            
        except Exception as e:
            self.logger.error(f"社交媒体采集错误 {source['platform']}: {e}")
            
        return articles
    
    async def _collect_government_announcements(self, source: Dict) -> List[Article]:
        """采集政府公告数据"""
        articles = []
        try:
            self.logger.info(f"开始采集政府公告: {source['name']}")
            
            # 模拟政府公告数据
            sample_announcements = [
                {
                    "title": "关于某上市公司股票交易异常波动的监管函",
                    "content": "经查，该公司近期股价异常波动，要求公司及时披露相关信息...",
                    "publish_date": datetime.now() - timedelta(days=1),
                    "doc_number": "SH2024001"
                },
                {
                    "title": "某公司重大资产重组事项停牌公告",
                    "content": "因筹划重大资产重组事项，经申请，公司股票自今日起停牌...",
                    "publish_date": datetime.now() - timedelta(hours=6),
                    "doc_number": "SH2024002"
                }
            ]
            
            for ann in sample_announcements:
                article = Article(
                    id=self._generate_id(ann['doc_number']),
                    title=ann['title'],
                    content=ann['content'],
                    url=f"{source['url']}{ann['doc_number']}.html",
                    source=source['name'],
                    published_time=ann['publish_date'],
                    category=source.get('category')
                )
                articles.append(article)
                
            self.logger.info(f"政府公告 {source['name']} 采集完成，获取 {len(articles)} 条公告")
            
        except Exception as e:
            self.logger.error(f"政府公告采集错误 {source['name']}: {e}")
            
        return articles
    
    def _deduplicate_articles(self, articles: List[Article]) -> List[Article]:
        """文章去重"""
        unique_articles = []
        seen_ids = set()
        
        for article in articles:
            if article.id not in seen_ids:
                seen_ids.add(article.id)
                unique_articles.append(article)
            else:
                self.logger.debug(f"发现重复文章: {article.title}")
                
        return unique_articles
    
    def _generate_id(self, text: str) -> str:
        """生成文章唯一ID"""
        return hashlib.md5(text.encode('utf-8')).hexdigest()
    
    def _parse_time(self, time_str: str) -> datetime:
        """解析时间字符串"""
        try:
            # 尝试多种时间格式
            formats = [
                '%a, %d %b %Y %H:%M:%S %z',
                '%Y-%m-%d %H:%M:%S',
                '%Y-%m-%d',
            ]
            
            for fmt in formats:
                try:
                    return datetime.strptime(time_str, fmt)
                except ValueError:
                    continue
                    
        except Exception:
            pass
            
        # 如果解析失败，返回当前时间
        return datetime.now()

class RealTimeCollector:
    """实时数据采集器"""
    
    def __init__(self, collector: DataCollector, interval: int = 300):
        self.collector = collector
        self.interval = interval  # 采集间隔（秒）
        self.is_running = False
        self.logger = logging.getLogger(__name__)
    
    async def start_real_time_collection(self, callback=None):
        """启动实时采集"""
        self.is_running = True
        self.logger.info(f"开始实时数据采集，间隔 {self.interval} 秒")
        
        while self.is_running:
            try:
                articles = await self.collector.start_collection()
                
                if callback and articles:
                    await callback(articles)
                    
                # 等待下次采集
                await asyncio.sleep(self.interval)
                
            except Exception as e:
                self.logger.error(f"实时采集错误: {e}")
                await asyncio.sleep(60)  # 出错时等待1分钟再重试
    
    def stop(self):
        """停止实时采集"""
        self.is_running = False
        self.logger.info("实时数据采集已停止")

# 使用示例
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    async def main():
        # 创建数据采集器
        collector = DataCollector()
        
        # 执行一次性采集
        articles = await collector.start_collection()
        
        print(f"采集到 {len(articles)} 篇文章:")
        for article in articles[:5]:  # 显示前5篇
            print(f"- {article.title} ({article.source})")
    
    asyncio.run(main())
