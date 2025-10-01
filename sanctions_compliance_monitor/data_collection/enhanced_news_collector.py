"""
Enhanced News Collector with Firecrawl MCP and Gemini Integration
使用 Firecrawl MCP 和 Gemini 的增强新闻收集器
"""
import asyncio
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from data_collection.firecrawl_collector import FirecrawlMCPClient
from analysis.gemini_analyzer import GeminiAnalyzer

class EnhancedNewsCollector:
    """增强新闻收集器"""
    
    def __init__(self, mcp_config_path: str = "config/mcp_config.json"):
        self.logger = self._setup_logger()
        
        # 加载配置
        self.config = self._load_config("config/news_sources.json")  # 使用专门的新闻源配置
        
        # 初始化组件
        self.firecrawl_client = FirecrawlMCPClient(mcp_config_path)
        self.gemini_analyzer = GeminiAnalyzer(mcp_config_path)
        
        # 统计信息
        self.collected_urls = set()
        self.stats = {
            "total_crawled": 0,
            "successful_crawls": 0,
            "failed_crawls": 0,
            "sanctions_related": 0,
            "ofac_mentions": 0
        }
        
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
        
    def _load_config(self, config_path: str) -> Dict:
        """加载配置文件"""
        try:
            import json
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Failed to load config: {e}")
            return {}
            
    async def __aenter__(self):
        """异步上下文管理器入口"""
        await self.firecrawl_client.__aenter__()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        await self.firecrawl_client.__aexit__(exc_type, exc_val, exc_tb)
        
    async def collect_all_news(self) -> List[Dict[str, Any]]:
        """收集所有配置的新闻源"""
        self.logger.info("Starting enhanced news collection with Firecrawl MCP + Gemini")
        
        all_news = []
        
        # 使用 Firecrawl 爬取新闻
        news_items = await self.firecrawl_client.crawl_news_sources(self.config)
        
        if news_items:
            self.logger.info(f"Firecrawl collected {len(news_items)} raw articles")
            
            # 使用 Gemini 进行语义分析和过滤
            enhanced_news = await self._enhance_with_gemini_analysis(news_items)
            
            all_news.extend(enhanced_news)
            
        self._log_collection_stats()
        return all_news
        
    async def _enhance_with_gemini_analysis(self, news_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """使用 Gemini 增强新闻分析"""
        enhanced_news = []
        
        self.logger.info(f"Analyzing {len(news_items)} articles with Gemini")
        
        for item in news_items:
            try:
                # 使用 Gemini 进行语义分析
                text_content = item.get("content", "")
                source = item.get("source", "")
                url = item.get("url", "")
                
                if len(text_content.strip()) < 50:  # 跳过内容太少的文章
                    continue
                    
                analysis_result = await self.gemini_analyzer.analyze_sanctions_content(
                    text_content, source, url
                )
                
                # 根据语义分析结果过滤
                if self._should_include_article(analysis_result):
                    # 增强新闻条目
                    enhanced_item = {
                        **item,
                        "gemini_analysis": {
                            "sanctions_relevance_score": analysis_result.sanctions_relevance_score,
                            "risk_level": analysis_result.risk_level,
                            "entities": analysis_result.entities,
                            "key_topics": analysis_result.key_topics,
                            "sentiment": analysis_result.sentiment,
                            "summary": analysis_result.summary,
                            "ofac_mentions": analysis_result.ofac_mentions,
                            "compliance_indicators": analysis_result.compliance_indicators,
                            "geographic_mentions": analysis_result.geographic_mentions,
                            "confidence_score": analysis_result.confidence_score,
                            "language": analysis_result.language
                        },
                        "enhanced_title": self._generate_enhanced_title(item.get("title", ""), analysis_result),
                        "risk_score": analysis_result.sanctions_relevance_score,
                        "collection_method": "firecrawl_mcp_gemini"
                    }
                    
                    enhanced_news.append(enhanced_item)
                    
                    # 更新统计
                    if analysis_result.ofac_mentions:
                        self.stats["ofac_mentions"] += 1
                    self.stats["sanctions_related"] += 1
                    
                    self.logger.info(
                        f"Enhanced article: {enhanced_item['enhanced_title'][:100]}... "
                        f"(Risk: {analysis_result.risk_level}, Score: {analysis_result.sanctions_relevance_score:.2f})"
                    )
                    
                # 添加延迟避免API限制
                await asyncio.sleep(0.5)
                
            except Exception as e:
                self.logger.error(f"Failed to enhance article from {item.get('source', 'unknown')}: {e}")
                continue
                
        self.logger.info(f"Enhanced {len(enhanced_news)} articles with Gemini analysis")
        return enhanced_news
        
    def _should_include_article(self, analysis_result) -> bool:
        """判断是否应该包含这篇文章"""
        # 基于语义分析结果的智能过滤
        
        # 最低相关性阈值
        if analysis_result.sanctions_relevance_score < 0.2:
            return False
            
        # 如果明确提到 OFAC，即使相关性较低也包含
        if analysis_result.ofac_mentions and len(analysis_result.ofac_mentions) > 0:
            return True
            
        # 如果风险等级较高，包含
        if analysis_result.risk_level in ["high", "critical"]:
            return True
            
        # 如果有合规指标且相关性中等以上，包含
        if analysis_result.compliance_indicators and analysis_result.sanctions_relevance_score >= 0.3:
            return True
            
        # 如果置信度高且相关性中等以上，包含
        if analysis_result.confidence_score >= 0.7 and analysis_result.sanctions_relevance_score >= 0.3:
            return True
            
        return False
        
    def _generate_enhanced_title(self, original_title: str, analysis_result) -> str:
        """生成增强标题"""
        enhanced_title = original_title
        
        # 添加风险等级标识
        if analysis_result.risk_level in ["high", "critical"]:
            enhanced_title = f"[{analysis_result.risk_level.upper()}] {enhanced_title}"
            
        # 添加 OFAC 标识
        if analysis_result.ofac_mentions:
            enhanced_title = f"[OFAC] {enhanced_title}"
            
        return enhanced_title
        
    def _log_collection_stats(self):
        """记录收集统计信息"""
        self.logger.info("=== Enhanced Collection Statistics ===")
        self.logger.info(f"Total articles processed: {self.stats['total_crawled']}")
        self.logger.info(f"Successful crawls: {self.stats['successful_crawls']}")
        self.logger.info(f"Failed crawls: {self.stats['failed_crawls']}")
        self.logger.info(f"Sanctions-related articles: {self.stats['sanctions_related']}")
        self.logger.info(f"Articles mentioning OFAC: {self.stats['ofac_mentions']}")
        
    async def collect_targeted_ofac_news(self, keywords: List[str] = None) -> List[Dict[str, Any]]:
        """专门收集 OFAC 相关新闻"""
        if keywords is None:
            keywords = [
                "OFAC", "Office of Foreign Assets Control", 
                "Treasury sanctions", "financial sanctions",
                "sanctions enforcement", "sanctions violation"
            ]
            
        self.logger.info(f"Collecting targeted OFAC news with keywords: {keywords}")
        
        # 特定的 OFAC 新闻源配置
        ofac_sources = {
            "treasury_ofac": {
                "enabled": True,
                "type": "web",
                "base_url": "https://home.treasury.gov/news/press-releases",
                "keywords": keywords,
                "max_items": 15
            },
            "reuters_sanctions": {
                "enabled": True,
                "type": "rss",
                "rss_url": "https://feeds.reuters.com/reuters/businessNews",
                "keywords": keywords,
                "max_items": 10
            },
            "bloomberg_regulation": {
                "enabled": True,
                "type": "rss", 
                "rss_url": "https://feeds.bloomberg.com/politics/news.rss",
                "keywords": keywords,
                "max_items": 10
            }
        }
        
        # 使用专门配置收集新闻
        news_items = await self.firecrawl_client.crawl_news_sources(ofac_sources)
        
        if news_items:
            # 使用 Gemini 进行更严格的 OFAC 相关性分析
            enhanced_news = await self._enhance_with_ofac_focus(news_items, keywords)
            return enhanced_news
            
        return []
        
    async def _enhance_with_ofac_focus(self, news_items: List[Dict[str, Any]], keywords: List[str]) -> List[Dict[str, Any]]:
        """专注于 OFAC 的增强分析"""
        enhanced_news = []
        
        for item in news_items:
            try:
                text_content = item.get("content", "")
                source = item.get("source", "")
                url = item.get("url", "")
                
                # 预过滤：必须包含关键词
                if not any(keyword.lower() in text_content.lower() for keyword in keywords):
                    continue
                    
                # Gemini 分析
                analysis_result = await self.gemini_analyzer.analyze_sanctions_content(
                    text_content, source, url
                )
                
                # 更严格的 OFAC 相关性判断
                if self._is_ofac_relevant(analysis_result, keywords):
                    enhanced_item = {
                        **item,
                        "gemini_analysis": {
                            "sanctions_relevance_score": analysis_result.sanctions_relevance_score,
                            "risk_level": analysis_result.risk_level,
                            "entities": analysis_result.entities,
                            "key_topics": analysis_result.key_topics,
                            "sentiment": analysis_result.sentiment,
                            "summary": analysis_result.summary,
                            "ofac_mentions": analysis_result.ofac_mentions,
                            "compliance_indicators": analysis_result.compliance_indicators,
                            "geographic_mentions": analysis_result.geographic_mentions,
                            "confidence_score": analysis_result.confidence_score,
                            "language": analysis_result.language
                        },
                        "ofac_relevance_score": self._calculate_ofac_score(analysis_result, keywords),
                        "collection_method": "targeted_ofac_collection"
                    }
                    
                    enhanced_news.append(enhanced_item)
                    
                await asyncio.sleep(0.3)
                
            except Exception as e:
                self.logger.error(f"Failed to analyze OFAC article: {e}")
                continue
                
        return enhanced_news
        
    def _is_ofac_relevant(self, analysis_result, keywords: List[str]) -> bool:
        """判断是否与 OFAC 相关"""
        # 明确的 OFAC 提及
        if analysis_result.ofac_mentions:
            return True
            
        # 高相关性评分
        if analysis_result.sanctions_relevance_score >= 0.5:
            return True
            
        # 关键主题匹配
        key_topics_text = " ".join(analysis_result.key_topics).lower()
        if any(keyword.lower() in key_topics_text for keyword in keywords):
            return True
            
        return False
        
    def _calculate_ofac_score(self, analysis_result, keywords: List[str]) -> float:
        """计算 OFAC 相关性评分"""
        score = analysis_result.sanctions_relevance_score
        
        # OFAC 明确提及加分
        if analysis_result.ofac_mentions:
            score += 0.3 * len(analysis_result.ofac_mentions)
            
        # 合规指标加分  
        if analysis_result.compliance_indicators:
            score += 0.1 * len(analysis_result.compliance_indicators)
            
        # 关键词匹配加分
        text_content = (analysis_result.summary + " " + " ".join(analysis_result.key_topics)).lower()
        keyword_matches = sum(1 for keyword in keywords if keyword.lower() in text_content)
        score += 0.05 * keyword_matches
        
        return min(score, 1.0)