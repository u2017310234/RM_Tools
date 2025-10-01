"""
智能舆情监控模块
基于AI的舆情分析和预警系统
"""

import re
import json
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import pandas as pd
import numpy as np

class SentimentType(Enum):
    """情感类型"""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MIXED = "mixed"

class SourceType(Enum):
    """信息源类型"""
    NEWS = "news"
    SOCIAL_MEDIA = "social_media"
    OFFICIAL_ANNOUNCEMENT = "official_announcement"
    FORUM = "forum"
    BLOG = "blog"
    REGULATORY = "regulatory"

class RiskLevel(Enum):
    """风险等级"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class SentimentItem:
    """舆情项目"""
    item_id: str
    title: str
    content: str
    source_type: SourceType
    source_name: str
    url: str
    publish_time: str
    sentiment_type: SentimentType
    sentiment_score: float  # -1到1之间，负数为负面，正数为正面
    confidence: float  # 0到1之间的置信度
    keywords: List[str]
    risk_level: RiskLevel
    impact_score: float  # 0到1之间的影响评分
    related_entities: List[str]  # 相关实体

@dataclass
class AlertRule:
    """预警规则"""
    rule_id: str
    rule_name: str
    keywords: List[str]
    source_types: List[SourceType]
    sentiment_threshold: float  # 负面情感阈值
    volume_threshold: int  # 数量阈值
    time_window: int  # 时间窗口（小时）
    is_active: bool

class IntelligentSentimentMonitor:
    """
    智能舆情监控系统
    """
    
    def __init__(self, llm_config: Dict[str, Any] = None):
        """
        初始化舆情监控系统
        
        :param llm_config: LLM配置信息
        """
        self.llm_config = llm_config or {
            'model_name': 'private-sentiment-model-v1.0',
            'endpoint': 'http://internal-sentiment-service:8080',
            'api_key': 'internal_key'
        }
        
        # 监控配置
        self.monitored_entities = {}  # 监控的实体
        self.alert_rules = {}  # 预警规则
        self.sentiment_history = []  # 舆情历史
        self.alert_history = []  # 预警历史
        
        # 数据源配置
        self.data_sources = {
            'news_apis': [
                {'name': '新华网', 'url': 'http://api.xinhuanet.com', 'type': SourceType.NEWS},
                {'name': '人民网', 'url': 'http://api.people.com.cn', 'type': SourceType.NEWS}
            ],
            'social_media': [
                {'name': '微博', 'url': 'http://api.weibo.com', 'type': SourceType.SOCIAL_MEDIA},
                {'name': '微信公众号', 'url': 'http://api.wechat.com', 'type': SourceType.SOCIAL_MEDIA}
            ],
            'regulatory': [
                {'name': '证监会', 'url': 'http://www.csrc.gov.cn', 'type': SourceType.REGULATORY},
                {'name': '银保监会', 'url': 'http://www.cbirc.gov.cn', 'type': SourceType.REGULATORY}
            ]
        }
        
        # 初始化关键词词典
        self._initialize_keyword_dictionary()
        
        # 初始化风险关键词
        self._initialize_risk_keywords()
    
    def _initialize_keyword_dictionary(self):
        """初始化关键词词典"""
        self.keyword_dictionary = {
            'positive_keywords': [
                '成功', '增长', '盈利', '优秀', '创新', '突破', '领先', '合作',
                '发展', '提升', '改善', '稳定', '可持续', '战略', '机会'
            ],
            'negative_keywords': [
                '失败', '下降', '亏损', '问题', '风险', '危机', '违规', '处罚',
                '投诉', '纠纷', '延期', '停牌', '调查', '质疑', '担忧'
            ],
            'financial_keywords': [
                '财报', '业绩', '收入', '利润', '股价', '市值', '融资', '投资',
                '债务', '现金流', '分红', '重组', '并购', '上市', '退市'
            ],
            'regulatory_keywords': [
                '监管', '合规', '违法', '处罚', '整改', '审查', '批准', '许可',
                '法规', '政策', '规定', '要求', '标准', '指导', '通知'
            ]
        }
    
    def _initialize_risk_keywords(self):
        """初始化风险关键词"""
        self.risk_keywords = {
            RiskLevel.CRITICAL: [
                '重大违法', '刑事责任', '破产', '退市', '停牌', '查封', '冻结',
                '重大事故', '环境污染', '人员伤亡', '系统性风险'
            ],
            RiskLevel.HIGH: [
                '行政处罚', '监管约谈', '整改要求', '业务暂停', '高管变更',
                '重大诉讼', '债务违约', '流动性危机', '信用评级下调'
            ],
            RiskLevel.MEDIUM: [
                '合规问题', '客户投诉', '业绩下滑', '市场传言', '负面报道',
                '内部控制缺陷', '风险提示', '关注函'
            ],
            RiskLevel.LOW: [
                '一般性问题', '市场波动', '行业调整', '政策变化', '竞争加剧'
            ]
        }
    
    def add_monitoring_entity(self, entity_name: str, entity_type: str, 
                            keywords: List[str] = None) -> str:
        """
        添加监控实体
        
        :param entity_name: 实体名称
        :param entity_type: 实体类型
        :param keywords: 相关关键词
        :return: 实体ID
        """
        entity_id = f"ENTITY_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(self.monitored_entities):03d}"
        
        self.monitored_entities[entity_id] = {
            'entity_name': entity_name,
            'entity_type': entity_type,
            'keywords': keywords or [entity_name],
            'created_time': datetime.now().isoformat(),
            'is_active': True,
            'last_scan_time': None
        }
        
        print(f"添加监控实体: {entity_name} (ID: {entity_id})")
        return entity_id
    
    def add_alert_rule(self, rule: AlertRule) -> str:
        """
        添加预警规则
        
        :param rule: 预警规则
        :return: 规则ID
        """
        if not rule.rule_id:
            rule.rule_id = f"RULE_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(self.alert_rules):03d}"
        
        self.alert_rules[rule.rule_id] = rule
        
        print(f"添加预警规则: {rule.rule_name} (ID: {rule.rule_id})")
        return rule.rule_id
    
    def scan_sentiment_data(self, entity_id: str, hours_back: int = 24) -> List[SentimentItem]:
        """
        扫描舆情数据
        
        :param entity_id: 实体ID
        :param hours_back: 回溯小时数
        :return: 舆情项目列表
        """
        if entity_id not in self.monitored_entities:
            raise ValueError(f"实体 {entity_id} 不存在")
        
        entity = self.monitored_entities[entity_id]
        print(f"开始扫描实体 '{entity['entity_name']}' 的舆情数据...")
        
        # 模拟数据抓取和分析
        sentiment_items = []
        
        # 从各个数据源获取数据
        for source_category, sources in self.data_sources.items():
            for source in sources:
                items = self._fetch_from_source(source, entity['keywords'], hours_back)
                sentiment_items.extend(items)
        
        # AI情感分析
        analyzed_items = []
        for item in sentiment_items:
            analyzed_item = self._analyze_sentiment(item)
            analyzed_items.append(analyzed_item)
        
        # 更新扫描时间
        entity['last_scan_time'] = datetime.now().isoformat()
        
        # 保存历史记录
        self.sentiment_history.extend(analyzed_items)
        
        print(f"扫描完成，共获取 {len(analyzed_items)} 条舆情数据")
        return analyzed_items
    
    def _fetch_from_source(self, source: Dict[str, Any], keywords: List[str], 
                          hours_back: int) -> List[Dict[str, Any]]:
        """
        从数据源获取数据（模拟实现）
        
        :param source: 数据源配置
        :param keywords: 关键词列表
        :param hours_back: 回溯小时数
        :return: 原始数据列表
        """
        # 模拟API调用
        print(f"正在从 {source['name']} 获取数据...")
        
        # 模拟返回数据
        mock_data = []
        
        # 根据数据源类型生成不同的模拟数据
        if source['type'] == SourceType.NEWS:
            mock_data = [
                {
                    'title': f"{keywords[0]}公司发布2024年第三季度财报",
                    'content': f"{keywords[0]}公司今日发布第三季度财报，营收同比增长15%，净利润增长12%。公司表示业务发展稳健，未来将继续加大研发投入。",
                    'url': f"http://{source['name']}.com/news/20241201001",
                    'publish_time': (datetime.now() - timedelta(hours=2)).isoformat()
                },
                {
                    'title': f"监管部门关注{keywords[0]}公司合规情况",
                    'content': f"有消息称监管部门正在关注{keywords[0]}公司的合规情况，要求公司就相关问题进行说明。公司回应称将积极配合监管工作。",
                    'url': f"http://{source['name']}.com/news/20241201002",
                    'publish_time': (datetime.now() - timedelta(hours=5)).isoformat()
                }
            ]
        elif source['type'] == SourceType.SOCIAL_MEDIA:
            mock_data = [
                {
                    'title': f"网友讨论{keywords[0]}公司新产品",
                    'content': f"看了{keywords[0]}公司的新产品发布会，感觉创新能力还是很强的，期待后续表现。",
                    'url': f"http://{source['name']}.com/post/123456",
                    'publish_time': (datetime.now() - timedelta(hours=1)).isoformat()
                }
            ]
        elif source['type'] == SourceType.REGULATORY:
            mock_data = [
                {
                    'title': f"关于{keywords[0]}公司的监管通知",
                    'content': f"根据相关法规，要求{keywords[0]}公司在规定时间内提交合规报告，确保业务操作符合监管要求。",
                    'url': f"http://{source['name']}.gov.cn/notice/20241201",
                    'publish_time': (datetime.now() - timedelta(hours=8)).isoformat()
                }
            ]
        
        # 为每个数据项添加源信息
        for item in mock_data:
            item['source_type'] = source['type']
            item['source_name'] = source['name']
        
        return mock_data
    
    def _analyze_sentiment(self, raw_item: Dict[str, Any]) -> SentimentItem:
        """
        使用AI分析情感
        
        :param raw_item: 原始数据项
        :return: 分析后的舆情项目
        """
        # 模拟LLM情感分析
        content = raw_item['content']
        
        # 简化的情感分析逻辑
        positive_score = 0
        negative_score = 0
        
        # 基于关键词的简单情感分析
        for keyword in self.keyword_dictionary['positive_keywords']:
            if keyword in content:
                positive_score += 1
        
        for keyword in self.keyword_dictionary['negative_keywords']:
            if keyword in content:
                negative_score += 1
        
        # 计算情感得分
        total_score = positive_score + negative_score
        if total_score > 0:
            sentiment_score = (positive_score - negative_score) / total_score
        else:
            sentiment_score = 0
        
        # 确定情感类型
        if sentiment_score > 0.3:
            sentiment_type = SentimentType.POSITIVE
        elif sentiment_score < -0.3:
            sentiment_type = SentimentType.NEGATIVE
        else:
            sentiment_type = SentimentType.NEUTRAL
        
        # 计算置信度（模拟）
        confidence = min(0.9, max(0.6, abs(sentiment_score) + 0.5))
        
        # 提取关键词
        keywords = self._extract_keywords(content)
        
        # 评估风险等级
        risk_level = self._assess_risk_level(content, sentiment_type)
        
        # 计算影响评分
        impact_score = self._calculate_impact_score(raw_item['source_type'], sentiment_score, risk_level)
        
        # 识别相关实体
        related_entities = self._identify_entities(content)
        
        return SentimentItem(
            item_id=f"SENT_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{hash(content) % 10000:04d}",
            title=raw_item['title'],
            content=content,
            source_type=raw_item['source_type'],
            source_name=raw_item['source_name'],
            url=raw_item['url'],
            publish_time=raw_item['publish_time'],
            sentiment_type=sentiment_type,
            sentiment_score=sentiment_score,
            confidence=confidence,
            keywords=keywords,
            risk_level=risk_level,
            impact_score=impact_score,
            related_entities=related_entities
        )
    
    def _extract_keywords(self, content: str) -> List[str]:
        """提取关键词"""
        keywords = []
        
        # 简化的关键词提取
        for category, word_list in self.keyword_dictionary.items():
            for word in word_list:
                if word in content:
                    keywords.append(word)
        
        return list(set(keywords))[:10]  # 最多返回10个关键词
    
    def _assess_risk_level(self, content: str, sentiment_type: SentimentType) -> RiskLevel:
        """评估风险等级"""
        # 如果是正面情感，风险较低
        if sentiment_type == SentimentType.POSITIVE:
            return RiskLevel.LOW
        
        # 检查风险关键词
        for level, keywords in self.risk_keywords.items():
            for keyword in keywords:
                if keyword in content:
                    return level
        
        # 默认风险等级
        if sentiment_type == SentimentType.NEGATIVE:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW
    
    def _calculate_impact_score(self, source_type: SourceType, sentiment_score: float, 
                              risk_level: RiskLevel) -> float:
        """计算影响评分"""
        # 基础影响分数（基于情感得分）
        base_score = abs(sentiment_score)
        
        # 数据源权重
        source_weights = {
            SourceType.REGULATORY: 1.0,
            SourceType.NEWS: 0.8,
            SourceType.OFFICIAL_ANNOUNCEMENT: 0.9,
            SourceType.SOCIAL_MEDIA: 0.6,
            SourceType.FORUM: 0.4,
            SourceType.BLOG: 0.3
        }
        
        # 风险等级权重
        risk_weights = {
            RiskLevel.CRITICAL: 1.0,
            RiskLevel.HIGH: 0.8,
            RiskLevel.MEDIUM: 0.6,
            RiskLevel.LOW: 0.3
        }
        
        # 计算综合影响评分
        impact_score = base_score * source_weights.get(source_type, 0.5) * risk_weights.get(risk_level, 0.5)
        
        return min(1.0, impact_score)
    
    def _identify_entities(self, content: str) -> List[str]:
        """识别相关实体"""
        entities = []
        
        # 简化的实体识别
        for entity_id, entity_info in self.monitored_entities.items():
            entity_name = entity_info['entity_name']
            if entity_name in content:
                entities.append(entity_name)
        
        return entities
    
    def check_alert_rules(self, sentiment_items: List[SentimentItem]) -> List[Dict[str, Any]]:
        """
        检查预警规则
        
        :param sentiment_items: 舆情项目列表
        :return: 触发的预警列表
        """
        triggered_alerts = []
        
        for rule_id, rule in self.alert_rules.items():
            if not rule.is_active:
                continue
            
            # 筛选符合规则的舆情项目
            matched_items = []
            for item in sentiment_items:
                # 检查关键词匹配
                keyword_match = any(keyword in item.content or keyword in item.title 
                                  for keyword in rule.keywords)
                
                # 检查数据源类型
                source_match = not rule.source_types or item.source_type in rule.source_types
                
                # 检查情感阈值
                sentiment_match = item.sentiment_score <= rule.sentiment_threshold
                
                # 检查时间窗口
                item_time = datetime.fromisoformat(item.publish_time)
                time_threshold = datetime.now() - timedelta(hours=rule.time_window)
                time_match = item_time >= time_threshold
                
                if keyword_match and source_match and sentiment_match and time_match:
                    matched_items.append(item)
            
            # 检查数量阈值
            if len(matched_items) >= rule.volume_threshold:
                alert = {
                    'alert_id': f"ALERT_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{rule_id}",
                    'rule_id': rule_id,
                    'rule_name': rule.rule_name,
                    'triggered_time': datetime.now().isoformat(),
                    'matched_count': len(matched_items),
                    'matched_items': [asdict(item) for item in matched_items],
                    'alert_level': self._determine_alert_level(matched_items),
                    'summary': self._generate_alert_summary(rule, matched_items)
                }
                
                triggered_alerts.append(alert)
                self.alert_history.append(alert)
                
                print(f"触发预警: {rule.rule_name} (匹配 {len(matched_items)} 条)")
        
        return triggered_alerts
    
    def _determine_alert_level(self, items: List[SentimentItem]) -> str:
        """确定预警级别"""
        critical_count = sum(1 for item in items if item.risk_level == RiskLevel.CRITICAL)
        high_count = sum(1 for item in items if item.risk_level == RiskLevel.HIGH)
        
        if critical_count > 0:
            return "严重"
        elif high_count >= 3:
            return "重要"
        elif high_count > 0:
            return "一般"
        else:
            return "提醒"
    
    def _generate_alert_summary(self, rule: AlertRule, items: List[SentimentItem]) -> str:
        """生成预警摘要"""
        total_items = len(items)
        negative_items = sum(1 for item in items if item.sentiment_type == SentimentType.NEGATIVE)
        avg_sentiment = sum(item.sentiment_score for item in items) / total_items if total_items > 0 else 0
        
        # 主要来源
        source_counts = {}
        for item in items:
            source_counts[item.source_name] = source_counts.get(item.source_name, 0) + 1
        main_source = max(source_counts.items(), key=lambda x: x[1])[0] if source_counts else "未知"
        
        # 主要关键词
        all_keywords = []
        for item in items:
            all_keywords.extend(item.keywords)
        keyword_counts = {}
        for keyword in all_keywords:
            keyword_counts[keyword] = keyword_counts.get(keyword, 0) + 1
        top_keywords = sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        
        summary = f"规则'{rule.rule_name}'触发预警：发现{total_items}条相关舆情，其中{negative_items}条为负面。"
        summary += f"平均情感得分{avg_sentiment:.2f}，主要来源为{main_source}。"
        if top_keywords:
            keyword_str = "、".join([kw[0] for kw in top_keywords])
            summary += f"主要关键词：{keyword_str}。"
        
        return summary
    
    def generate_sentiment_report(self, entity_id: str, days: int = 7) -> Dict[str, Any]:
        """
        生成舆情分析报告
        
        :param entity_id: 实体ID
        :param days: 分析天数
        :return: 舆情报告
        """
        if entity_id not in self.monitored_entities:
            raise ValueError(f"实体 {entity_id} 不存在")
        
        entity = self.monitored_entities[entity_id]
        entity_name = entity['entity_name']
        
        print(f"生成实体 '{entity_name}' 的舆情报告...")
        
        # 筛选相关舆情数据
        cutoff_time = datetime.now() - timedelta(days=days)
        relevant_items = []
        
        for item in self.sentiment_history:
            if entity_name in item.related_entities or entity_name in item.content:
                item_time = datetime.fromisoformat(item.publish_time)
                if item_time >= cutoff_time:
                    relevant_items.append(item)
        
        # 生成报告
        report = {
            'entity_name': entity_name,
            'report_period': f"{days}天",
            'generation_time': datetime.now().isoformat(),
            'total_mentions': len(relevant_items),
            'sentiment_distribution': self._analyze_sentiment_distribution(relevant_items),
            'risk_analysis': self._analyze_risk_distribution(relevant_items),
            'source_analysis': self._analyze_source_distribution(relevant_items),
            'trend_analysis': self._analyze_sentiment_trend(relevant_items, days),
            'key_events': self._identify_key_events(relevant_items),
            'recommendations': self._generate_recommendations(relevant_items)
        }
        
        print(f"舆情报告生成完成，涵盖 {len(relevant_items)} 条舆情")
        return report
    
    def _analyze_sentiment_distribution(self, items: List[SentimentItem]) -> Dict[str, Any]:
        """分析情感分布"""
        if not items:
            return {}
        
        sentiment_counts = {
            'positive': 0,
            'negative': 0,
            'neutral': 0,
            'mixed': 0
        }
        
        sentiment_scores = []
        
        for item in items:
            sentiment_counts[item.sentiment_type.value] += 1
            sentiment_scores.append(item.sentiment_score)
        
        return {
            'counts': sentiment_counts,
            'percentages': {k: v/len(items)*100 for k, v in sentiment_counts.items()},
            'average_score': np.mean(sentiment_scores),
            'score_std': np.std(sentiment_scores)
        }
    
    def _analyze_risk_distribution(self, items: List[SentimentItem]) -> Dict[str, Any]:
        """分析风险分布"""
        if not items:
            return {}
        
        risk_counts = {
            'critical': 0,
            'high': 0,
            'medium': 0,
            'low': 0
        }
        
        for item in items:
            risk_counts[item.risk_level.value] += 1
        
        return {
            'counts': risk_counts,
            'percentages': {k: v/len(items)*100 for k, v in risk_counts.items()}
        }
    
    def _analyze_source_distribution(self, items: List[SentimentItem]) -> Dict[str, Any]:
        """分析来源分布"""
        if not items:
            return {}
        
        source_counts = {}
        for item in items:
            source_counts[item.source_name] = source_counts.get(item.source_name, 0) + 1
        
        return {
            'counts': source_counts,
            'percentages': {k: v/len(items)*100 for k, v in source_counts.items()}
        }
    
    def _analyze_sentiment_trend(self, items: List[SentimentItem], days: int) -> List[Dict[str, Any]]:
        """分析情感趋势"""
        if not items:
            return []
        
        # 按天分组
        daily_data = {}
        for i in range(days):
            date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
            daily_data[date] = []
        
        for item in items:
            item_date = datetime.fromisoformat(item.publish_time).strftime('%Y-%m-%d')
            if item_date in daily_data:
                daily_data[item_date].append(item)
        
        # 计算每日趋势
        trend_data = []
        for date, day_items in sorted(daily_data.items()):
            if day_items:
                avg_sentiment = np.mean([item.sentiment_score for item in day_items])
                negative_count = sum(1 for item in day_items if item.sentiment_type == SentimentType.NEGATIVE)
            else:
                avg_sentiment = 0
                negative_count = 0
            
            trend_data.append({
                'date': date,
                'total_count': len(day_items),
                'average_sentiment': avg_sentiment,
                'negative_count': negative_count
            })
        
        return trend_data
    
    def _identify_key_events(self, items: List[SentimentItem]) -> List[Dict[str, Any]]:
        """识别关键事件"""
        # 筛选高影响力的舆情项目
        key_events = []
        
        # 按影响评分排序
        sorted_items = sorted(items, key=lambda x: x.impact_score, reverse=True)
        
        # 取前5个高影响事件
        for item in sorted_items[:5]:
            if item.impact_score > 0.6:  # 影响评分阈值
                key_events.append({
                    'title': item.title,
                    'publish_time': item.publish_time,
                    'sentiment_type': item.sentiment_type.value,
                    'risk_level': item.risk_level.value,
                    'impact_score': item.impact_score,
                    'source': item.source_name,
                    'url': item.url
                })
        
        return key_events
    
    def _generate_recommendations(self, items: List[SentimentItem]) -> List[str]:
        """生成建议"""
        recommendations = []
        
        if not items:
            return ["暂无舆情数据，建议继续监控"]
        
        # 基于风险等级的建议
        critical_items = [item for item in items if item.risk_level == RiskLevel.CRITICAL]
        high_risk_items = [item for item in items if item.risk_level == RiskLevel.HIGH]
        negative_items = [item for item in items if item.sentiment_type == SentimentType.NEGATIVE]
        
        if critical_items:
            recommendations.append("发现严重风险舆情，建议立即启动应急预案")
        
        if high_risk_items:
            recommendations.append("存在高风险舆情，建议加强监控并准备回应方案")
        
        if len(negative_items) > len(items) * 0.3:
            recommendations.append("负面舆情占比较高，建议分析原因并制定改善措施")
        
        # 基于来源的建议
        regulatory_items = [item for item in items if item.source_type == SourceType.REGULATORY]
        if regulatory_items:
            recommendations.append("发现监管相关舆情，建议及时关注并做好合规应对")
        
        if not recommendations:
            recommendations.append("舆情状况总体稳定，建议继续保持监控")
        
        return recommendations

# 示例用法
if __name__ == '__main__':
    print("=== 智能舆情监控系统演示 ===")
    
    # 创建舆情监控系统
    monitor = IntelligentSentimentMonitor()
    
    # 添加监控实体
    entity_id = monitor.add_monitoring_entity(
        entity_name="测试科技有限公司",
        entity_type="company",
        keywords=["测试科技", "测试公司"]
    )
    
    # 添加预警规则
    alert_rule = AlertRule(
        rule_id="",
        rule_name="负面舆情预警",
        keywords=["测试科技", "测试公司"],
        source_types=[SourceType.NEWS, SourceType.SOCIAL_MEDIA],
        sentiment_threshold=-0.3,  # 负面情感阈值
        volume_threshold=2,  # 至少2条
        time_window=24,  # 24小时内
        is_active=True
    )
    
    rule_id = monitor.add_alert_rule(alert_rule)
    
    # 扫描舆情数据
    print(f"\n=== 扫描舆情数据 ===")
    sentiment_items = monitor.scan_sentiment_data(entity_id, hours_back=24)
    
    print(f"获取舆情数据 {len(sentiment_items)} 条")
    for item in sentiment_items:
        print(f"- {item.title}")
        print(f"  情感: {item.sentiment_type.value} (评分: {item.sentiment_score:.2f})")
        print(f"  风险: {item.risk_level.value}")
        print(f"  来源: {item.source_name}")
        print()
    
    # 检查预警规则
    print(f"=== 检查预警规则 ===")
    alerts = monitor.check_alert_rules(sentiment_items)
    
    if alerts:
        for alert in alerts:
            print(f"预警触发: {alert['rule_name']}")
            print(f"  级别: {alert['alert_level']}")
            print(f"  匹配数量: {alert['matched_count']}")
            print(f"  摘要: {alert['summary']}")
            print()
    else:
        print("未触发预警")
    
    # 生成舆情报告
    print(f"=== 生成舆情报告 ===")
    report = monitor.generate_sentiment_report(entity_id, days=7)
    
    print(f"报告实体: {report['entity_name']}")
    print(f"报告周期: {report['report_period']}")
    print(f"舆情总数: {report['total_mentions']}")
    
    if report['sentiment_distribution']:
        print("情感分布:")
        for sentiment, percentage in report['sentiment_distribution']['percentages'].items():
            print(f"  {sentiment}: {percentage:.1f}%")
    
    print("管理建议:")
    for i, rec in enumerate(report['recommendations'], 1):
        print(f"  {i}. {rec}")
