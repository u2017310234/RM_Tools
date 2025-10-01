"""
风险评估模块 - 综合风险评估与预警
Risk Assessment Module - Comprehensive Risk Evaluation and Early Warning
"""

import json
import logging
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
import numpy as np
from enum import Enum
import math

# 导入LLM趋势预测模块
try:
    from ..prediction.llm_trend_predictor import (
        LLMTrendPredictor, 
        TrendPrediction, 
        HistoricalData,
        TrendPredictionManager
    )
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False
    logging.warning("LLM趋势预测模块不可用，将使用传统预测方法")

class RiskLevel(Enum):
    """风险等级枚举"""
    LOW = "低风险"
    MEDIUM = "中等风险"
    HIGH = "高风险"
    CRITICAL = "极高风险"

class EventType(Enum):
    """事件类型枚举"""
    FINANCIAL = "财务事件"
    LEGAL = "法律事件"
    OPERATIONAL = "运营事件"
    MARKET = "市场事件"
    REPUTATION = "声誉事件"
    REGULATORY = "监管事件"
    ESG = "ESG事件"

@dataclass
class RiskEvent:
    """风险事件结构"""
    id: str
    title: str
    description: str
    event_type: EventType
    severity: float  # 0-1
    confidence: float  # 0-1
    timestamp: datetime
    entities: List[str]
    keywords: List[str]
    source_articles: List[str]
    geographic_scope: Optional[str] = None
    industry_impact: Optional[str] = None

@dataclass
class RiskAssessment:
    """风险评估结果"""
    entity: str  # 评估实体（公司、人物等）
    overall_risk_score: float  # 综合风险分数 0-1
    risk_level: RiskLevel
    risk_trend: str  # "上升", "稳定", "下降"
    category_scores: Dict[str, float]  # 各类别风险分数
    recent_events: List[RiskEvent]
    risk_factors: List[str]
    recommendations: List[str]
    assessment_time: datetime
    confidence: float

@dataclass
class AlertConfig:
    """预警配置"""
    entity: str
    risk_threshold: float = 0.7
    sentiment_threshold: float = -0.5
    event_count_threshold: int = 5
    time_window_hours: int = 24
    notification_channels: List[str] = None

class RiskEventDetector:
    """风险事件检测器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.event_patterns = self._load_event_patterns()
        self.severity_rules = self._load_severity_rules()
    
    def _load_event_patterns(self) -> Dict[EventType, List[Dict]]:
        """加载事件检测模式"""
        return {
            EventType.FINANCIAL: [
                {
                    "keywords": ["亏损", "债务", "破产", "资金链", "现金流", "违约", "财务造假"],
                    "min_keyword_count": 1,
                    "severity_base": 0.7
                },
                {
                    "keywords": ["业绩", "营收", "利润", "财报"],
                    "negative_context": ["下降", "减少", "不及预期", "暴跌"],
                    "severity_base": 0.5
                }
            ],
            EventType.LEGAL: [
                {
                    "keywords": ["诉讼", "起诉", "法院", "判决", "败诉", "赔偿"],
                    "min_keyword_count": 1,
                    "severity_base": 0.6
                },
                {
                    "keywords": ["调查", "立案", "涉嫌", "违法", "犯罪"],
                    "min_keyword_count": 1,
                    "severity_base": 0.8
                }
            ],
            EventType.OPERATIONAL: [
                {
                    "keywords": ["事故", "停产", "故障", "质量", "召回", "安全"],
                    "min_keyword_count": 1,
                    "severity_base": 0.6
                },
                {
                    "keywords": ["污染", "环保", "排放", "超标"],
                    "min_keyword_count": 1,
                    "severity_base": 0.7
                }
            ],
            EventType.MARKET: [
                {
                    "keywords": ["股价", "暴跌", "跌停", "停牌", "退市"],
                    "min_keyword_count": 1,
                    "severity_base": 0.6
                },
                {
                    "keywords": ["做空", "抛售", "减持", "清仓"],
                    "min_keyword_count": 1,
                    "severity_base": 0.5
                }
            ],
            EventType.REPUTATION: [
                {
                    "keywords": ["丑闻", "欺诈", "造假", "腐败", "舞弊"],
                    "min_keyword_count": 1,
                    "severity_base": 0.8
                },
                {
                    "keywords": ["抗议", "抵制", "投诉", "纠纷"],
                    "min_keyword_count": 1,
                    "severity_base": 0.4
                }
            ]
        }
    
    def _load_severity_rules(self) -> Dict[str, float]:
        """加载严重程度规则"""
        return {
            "死亡": 1.0,
            "重伤": 0.9,
            "破产": 1.0,
            "退市": 0.9,
            "停产": 0.8,
            "罚款": 0.6,
            "警告": 0.3,
            "整改": 0.4
        }
    
    def detect_events(self, analysis_results: List[Any]) -> List[RiskEvent]:
        """检测风险事件"""
        events = []
        
        for result in analysis_results:
            # 基于关键词检测事件
            detected_events = self._detect_by_keywords(result)
            events.extend(detected_events)
            
            # 基于情感和风险分数检测异常
            if result.risk_score > 0.6 or result.sentiment.get("negative", 0) > 0.7:
                anomaly_event = self._create_anomaly_event(result)
                if anomaly_event:
                    events.append(anomaly_event)
        
        return self._deduplicate_events(events)
    
    def _detect_by_keywords(self, analysis_result: Any) -> List[RiskEvent]:
        """基于关键词检测事件"""
        events = []
        text = analysis_result.summary
        keywords = analysis_result.keywords
        
        for event_type, patterns in self.event_patterns.items():
            for pattern in patterns:
                matched_keywords = []
                
                # 检查关键词匹配
                for keyword in pattern["keywords"]:
                    if keyword in text or keyword in keywords:
                        matched_keywords.append(keyword)
                
                # 检查是否满足最小关键词数量要求
                if len(matched_keywords) >= pattern.get("min_keyword_count", 1):
                    # 计算事件严重程度
                    severity = self._calculate_event_severity(
                        pattern["severity_base"],
                        analysis_result,
                        matched_keywords
                    )
                    
                    event = RiskEvent(
                        id=f"event_{analysis_result.article_id}_{event_type.value}",
                        title=f"{event_type.value}: {analysis_result.summary[:50]}...",
                        description=analysis_result.summary,
                        event_type=event_type,
                        severity=severity,
                        confidence=0.8,
                        timestamp=datetime.now(),
                        entities=[e.text for e in analysis_result.entities],
                        keywords=matched_keywords,
                        source_articles=[analysis_result.article_id]
                    )
                    events.append(event)
        
        return events
    
    def _calculate_event_severity(self, base_severity: float, analysis_result: Any, keywords: List[str]) -> float:
        """计算事件严重程度"""
        severity = base_severity
        
        # 基于情感调整
        negative_sentiment = analysis_result.sentiment.get("negative", 0)
        severity += negative_sentiment * 0.3
        
        # 基于风险分数调整
        severity += analysis_result.risk_score * 0.2
        
        # 基于特定关键词调整
        for keyword in keywords:
            if keyword in self.severity_rules:
                severity = max(severity, self.severity_rules[keyword])
        
        return min(severity, 1.0)
    
    def _create_anomaly_event(self, analysis_result: Any) -> Optional[RiskEvent]:
        """创建异常事件"""
        if analysis_result.risk_score > 0.8:
            return RiskEvent(
                id=f"anomaly_{analysis_result.article_id}",
                title=f"风险异常: {analysis_result.summary[:50]}...",
                description=analysis_result.summary,
                event_type=EventType.REPUTATION,
                severity=analysis_result.risk_score,
                confidence=0.6,
                timestamp=datetime.now(),
                entities=[e.text for e in analysis_result.entities],
                keywords=analysis_result.keywords,
                source_articles=[analysis_result.article_id]
            )
        return None
    
    def _deduplicate_events(self, events: List[RiskEvent]) -> List[RiskEvent]:
        """事件去重"""
        unique_events = []
        seen_signatures = set()
        
        for event in events:
            # 创建事件签名用于去重
            signature = (
                event.event_type,
                tuple(sorted(event.entities)),
                tuple(sorted(event.keywords[:3]))  # 只使用前3个关键词
            )
            
            if signature not in seen_signatures:
                seen_signatures.add(signature)
                unique_events.append(event)
        
        return unique_events

class RiskScoreCalculator:
    """风险分数计算器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.category_weights = {
            "财务风险": 0.25,
            "法律风险": 0.20,
            "运营风险": 0.20,
            "市场风险": 0.15,
            "声誉风险": 0.10,
            "监管风险": 0.10
        }
    
    def calculate_entity_risk(self, entity: str, events: List[RiskEvent], 
                            analysis_results: List[Any], time_window_days: int = 30) -> RiskAssessment:
        """计算实体综合风险"""
        cutoff_time = datetime.now() - timedelta(days=time_window_days)
        
        # 筛选时间窗口内的事件
        recent_events = [
            event for event in events 
            if event.timestamp >= cutoff_time
        ]
        
        # 筛选相关的分析结果
        entity_results = [
            result for result in analysis_results
            if any(e.text == entity for e in result.entities)
        ]
        
        # 计算各类别风险分数
        category_scores = self._calculate_category_scores(recent_events, entity_results)
        
        # 计算综合风险分数
        overall_score = sum(
            score * self.category_weights.get(category, 0.1)
            for category, score in category_scores.items()
        )
        
        # 确定风险等级
        risk_level = self._determine_risk_level(overall_score)
        
        # 分析风险趋势
        risk_trend = self._analyze_risk_trend(entity_results)
        
        # 生成风险因素和建议
        risk_factors = self._extract_risk_factors(recent_events, entity_results)
        recommendations = self._generate_recommendations(risk_level, recent_events)
        
        # 计算置信度
        confidence = self._calculate_confidence(entity_results, recent_events)
        
        return RiskAssessment(
            entity=entity,
            overall_risk_score=overall_score,
            risk_level=risk_level,
            risk_trend=risk_trend,
            category_scores=category_scores,
            recent_events=recent_events,
            risk_factors=risk_factors,
            recommendations=recommendations,
            assessment_time=datetime.now(),
            confidence=confidence
        )
    
    def _calculate_category_scores(self, events: List[RiskEvent], 
                                 analysis_results: List[Any]) -> Dict[str, float]:
        """计算各类别风险分数"""
        category_scores = {}
        
        # 基于事件计算风险分数
        event_scores = defaultdict(list)
        for event in events:
            category = self._map_event_type_to_category(event.event_type)
            event_scores[category].append(event.severity)
        
        # 基于分析结果计算风险分数
        if analysis_results:
            avg_risk = np.mean([result.risk_score for result in analysis_results])
            avg_negative_sentiment = np.mean([
                result.sentiment.get("negative", 0) for result in analysis_results
            ])
        else:
            avg_risk = 0.0
            avg_negative_sentiment = 0.0
        
        # 综合计算各类别分数
        for category in self.category_weights.keys():
            if category in event_scores:
                event_score = np.mean(event_scores[category])
            else:
                event_score = 0.0
            
            # 结合事件风险和整体分析结果
            combined_score = (event_score * 0.7 + 
                            avg_risk * 0.2 + 
                            avg_negative_sentiment * 0.1)
            
            category_scores[category] = min(combined_score, 1.0)
        
        return category_scores
    
    def _map_event_type_to_category(self, event_type: EventType) -> str:
        """将事件类型映射到风险类别"""
        mapping = {
            EventType.FINANCIAL: "财务风险",
            EventType.LEGAL: "法律风险",
            EventType.OPERATIONAL: "运营风险",
            EventType.MARKET: "市场风险",
            EventType.REPUTATION: "声誉风险",
            EventType.REGULATORY: "监管风险",
            EventType.ESG: "运营风险"
        }
        return mapping.get(event_type, "其他风险")
    
    def _determine_risk_level(self, overall_score: float) -> RiskLevel:
        """确定风险等级"""
        if overall_score >= 0.8:
            return RiskLevel.CRITICAL
        elif overall_score >= 0.6:
            return RiskLevel.HIGH
        elif overall_score >= 0.4:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW
    
    def _analyze_risk_trend(self, analysis_results: List[Any]) -> str:
        """分析风险趋势"""
        if len(analysis_results) < 2:
            return "稳定"
        
        # 按时间排序
        sorted_results = sorted(analysis_results, 
                              key=lambda x: x.summary)  # 简化处理
        
        recent_scores = [result.risk_score for result in sorted_results[-7:]]
        
        if len(recent_scores) < 2:
            return "稳定"
        
        # 计算趋势斜率
        x = np.arange(len(recent_scores))
        slope = np.polyfit(x, recent_scores, 1)[0]
        
        if slope > 0.02:
            return "上升"
        elif slope < -0.02:
            return "下降"
        else:
            return "稳定"
    
    def _extract_risk_factors(self, events: List[RiskEvent], 
                            analysis_results: List[Any]) -> List[str]:
        """提取风险因素"""
        factors = []
        
        # 基于事件类型
        event_types = [event.event_type.value for event in events]
        for event_type in set(event_types):
            count = event_types.count(event_type)
            if count > 1:
                factors.append(f"多起{event_type}事件 ({count}起)")
            elif count == 1:
                factors.append(f"{event_type}事件")
        
        # 基于分析结果
        if analysis_results:
            avg_negative = np.mean([
                result.sentiment.get("negative", 0) for result in analysis_results
            ])
            if avg_negative > 0.6:
                factors.append("负面情感显著")
            
            common_keywords = defaultdict(int)
            for result in analysis_results:
                for keyword in result.keywords:
                    common_keywords[keyword] += 1
            
            # 添加高频关键词
            top_keywords = sorted(common_keywords.items(), 
                                key=lambda x: x[1], reverse=True)[:3]
            for keyword, count in top_keywords:
                if count > 1:
                    factors.append(f"关键词频繁出现: {keyword}")
        
        return factors[:5]  # 限制数量
    
    def _generate_recommendations(self, risk_level: RiskLevel, 
                                events: List[RiskEvent]) -> List[str]:
        """生成建议"""
        recommendations = []
        
        if risk_level == RiskLevel.CRITICAL:
            recommendations.extend([
                "立即启动危机应对预案",
                "成立专项风险管理小组",
                "准备对外沟通方案"
            ])
        elif risk_level == RiskLevel.HIGH:
            recommendations.extend([
                "加强风险监控频率",
                "评估潜在影响范围",
                "准备应对措施"
            ])
        elif risk_level == RiskLevel.MEDIUM:
            recommendations.extend([
                "持续关注风险发展",
                "完善相关应对计划"
            ])
        else:
            recommendations.append("保持常规监控")
        
        # 基于事件类型的具体建议
        event_types = [event.event_type for event in events]
        if EventType.FINANCIAL in event_types:
            recommendations.append("关注财务状况变化")
        if EventType.LEGAL in event_types:
            recommendations.append("咨询法律专业意见")
        if EventType.REPUTATION in event_types:
            recommendations.append("制定公关应对策略")
        
        return recommendations
    
    def _calculate_confidence(self, analysis_results: List[Any], 
                            events: List[RiskEvent]) -> float:
        """计算置信度"""
        confidence = 0.5  # 基础置信度
        
        # 基于数据量
        data_volume_factor = min(len(analysis_results) / 10, 0.3)
        confidence += data_volume_factor
        
        # 基于事件确定性
        if events:
            avg_event_confidence = np.mean([event.confidence for event in events])
            confidence += avg_event_confidence * 0.2
        
        return min(confidence, 1.0)

class EnhancedRiskEvaluator:
    """增强型风险评估器 - 集成LLM趋势预测"""
    
    def __init__(self, config_path: str = "config/llm_config.json"):
        self.logger = logging.getLogger(__name__)
        self.config = self._load_config(config_path)
        
        # 传统风险评估组件
        self.event_detector = RiskEventDetector()
        self.score_calculator = RiskScoreCalculator()
        
        # LLM趋势预测组件
        self.llm_predictor = None
        self.prediction_manager = None
        
        if LLM_AVAILABLE and self.config.get("enable_llm_prediction", False):
            self._initialize_llm_components()
        
        # 历史数据存储
        self.historical_data = defaultdict(lambda: {
            "dates": deque(maxlen=30),
            "risk_scores": deque(maxlen=30),
            "sentiment_scores": deque(maxlen=30),
            "article_counts": deque(maxlen=30),
            "events": deque(maxlen=50)
        })
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """加载配置"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.warning(f"配置文件 {config_path} 未找到，使用默认配置")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """默认配置"""
        return {
            "enable_llm_prediction": False,
            "llm_config": {
                "model": "gpt-4",
                "openai_api_key": "",
                "prediction_days": 7,
                "cache_ttl_minutes": 30
            },
            "prediction_schedule": {
                "interval_hours": 24,
                "entities": []
            }
        }
    
    def _initialize_llm_components(self):
        """初始化LLM组件"""
        try:
            llm_config = self.config.get("llm_config", {})
            self.llm_predictor = LLMTrendPredictor(llm_config)
            self.prediction_manager = TrendPredictionManager(self.llm_predictor)
            self.logger.info("LLM趋势预测组件初始化成功")
        except Exception as e:
            self.logger.error(f"LLM组件初始化失败: {e}")
            self.llm_predictor = None
            self.prediction_manager = None
    
    async def evaluate_comprehensive_risk(self, 
                                        entity: str,
                                        analysis_results: List[Any],
                                        include_prediction: bool = True) -> Dict[str, Any]:
        """综合风险评估 - 结合传统评估和LLM预测"""
        
        # 传统风险评估
        events = self.event_detector.detect_events(analysis_results)
        traditional_assessment = self.score_calculator.calculate_entity_risk(
            entity, events, analysis_results
        )
        
        # 更新历史数据
        self._update_historical_data(entity, analysis_results, events)
        
        result = {
            "entity": entity,
            "timestamp": datetime.now().isoformat(),
            "traditional_assessment": asdict(traditional_assessment),
            "llm_prediction": None,
            "combined_insights": [],
            "recommendations": traditional_assessment.recommendations
        }
        
        # LLM趋势预测 (如果启用)
        if (include_prediction and self.llm_predictor and 
            len(self.historical_data[entity]["dates"]) >= 3):
            
            try:
                prediction = await self._get_llm_prediction(entity)
                result["llm_prediction"] = asdict(prediction)
                
                # 综合分析
                result["combined_insights"] = self._generate_combined_insights(
                    traditional_assessment, prediction
                )
                
                # 增强建议
                result["recommendations"] = self._enhance_recommendations(
                    traditional_assessment.recommendations,
                    prediction
                )
                
            except Exception as e:
                self.logger.error(f"LLM预测失败 {entity}: {e}")
        
        return result
    
    def _update_historical_data(self, entity: str, 
                              analysis_results: List[Any],
                              events: List[RiskEvent]):
        """更新历史数据"""
        today = datetime.now().strftime("%Y-%m-%d")
        
        if analysis_results:
            avg_risk = np.mean([result.risk_score for result in analysis_results])
            avg_sentiment = np.mean([
                result.sentiment.get("negative", 0) - result.sentiment.get("positive", 0)
                for result in analysis_results
            ])
            article_count = len(analysis_results)
        else:
            avg_risk = 0.0
            avg_sentiment = 0.0
            article_count = 0
        
        hist_data = self.historical_data[entity]
        
        # 避免重复添加同一天的数据
        if not hist_data["dates"] or hist_data["dates"][-1] != today:
            hist_data["dates"].append(today)
            hist_data["risk_scores"].append(avg_risk)
            hist_data["sentiment_scores"].append(avg_sentiment)
            hist_data["article_counts"].append(article_count)
        
        # 添加事件
        for event in events:
            hist_data["events"].append({
                "title": event.title,
                "severity": event.severity,
                "timestamp": event.timestamp.isoformat(),
                "type": event.event_type.value
            })
    
    async def _get_llm_prediction(self, entity: str) -> TrendPrediction:
        """获取LLM预测"""
        hist_data = self.historical_data[entity]
        
        # 构建历史数据
        historical_data = HistoricalData(
            dates=list(hist_data["dates"]),
            risk_scores=list(hist_data["risk_scores"]),
            sentiment_scores=list(hist_data["sentiment_scores"]),
            article_counts=list(hist_data["article_counts"]),
            key_events=list(hist_data["events"])[-10:],  # 最近10个事件
            entities_mentioned=[entity]
        )
        
        prediction_days = self.config.get("llm_config", {}).get("prediction_days", 7)
        return await self.llm_predictor.predict_trend(
            entity, historical_data, prediction_days
        )
    
    def _generate_combined_insights(self, 
                                  traditional: RiskAssessment,
                                  prediction: TrendPrediction) -> List[str]:
        """生成综合洞察"""
        insights = []
        
        # 趋势一致性分析
        trad_trend = traditional.risk_trend
        pred_trend = prediction.risk_trend
        
        if trad_trend == pred_trend:
            insights.append(f"传统评估与AI预测趋势一致: {trad_trend}")
        else:
            insights.append(f"趋势预测存在分歧: 传统评估显示{trad_trend}，AI预测{pred_trend}")
        
        # 置信度分析
        if prediction.confidence_score > 0.8:
            insights.append("AI预测置信度很高，建议重点关注")
        elif prediction.confidence_score < 0.5:
            insights.append("AI预测置信度较低，建议结合人工判断")
        
        # 风险水平对比
        current_risk = traditional.overall_risk_score
        future_risk = np.mean(prediction.predicted_risk_scores)
        
        if future_risk > current_risk + 0.1:
            insights.append("预测显示风险可能进一步上升")
        elif future_risk < current_risk - 0.1:
            insights.append("预测显示风险可能有所缓解")
        
        return insights
    
    def _enhance_recommendations(self, 
                               traditional_recs: List[str],
                               prediction: TrendPrediction) -> List[str]:
        """增强建议"""
        enhanced_recs = traditional_recs.copy()
        
        # 添加AI预测相关建议
        if prediction.recommendation:
            enhanced_recs.append(f"AI建议: {prediction.recommendation}")
        
        # 基于潜在事件的建议
        for event in prediction.potential_events:
            enhanced_recs.append(f"关注潜在风险: {event}")
        
        return enhanced_recs
    
    async def batch_evaluate_entities(self, 
                                    entities_data: Dict[str, List[Any]]) -> Dict[str, Dict[str, Any]]:
        """批量评估多个实体"""
        results = {}
        
        for entity, analysis_results in entities_data.items():
            try:
                result = await self.evaluate_comprehensive_risk(entity, analysis_results)
                results[entity] = result
            except Exception as e:
                self.logger.error(f"评估实体 {entity} 失败: {e}")
                results[entity] = {"error": str(e)}
        
        return results
    
    def get_entity_trend_data(self, entity: str) -> Dict[str, Any]:
        """获取实体历史趋势数据"""
        hist_data = self.historical_data[entity]
        
        return {
            "entity": entity,
            "dates": list(hist_data["dates"]),
            "risk_scores": list(hist_data["risk_scores"]),
            "sentiment_scores": list(hist_data["sentiment_scores"]),
            "article_counts": list(hist_data["article_counts"]),
            "recent_events": list(hist_data["events"])[-5:]
        }

# 兼容性别名
RiskEvaluator = EnhancedRiskEvaluator

# 使用示例
if __name__ == "__main__":
    import asyncio
    
    async def main():
        # 创建增强型风险评估器
        evaluator = EnhancedRiskEvaluator()
        
        # 模拟分析结果
        mock_analysis_results = [
            type('AnalysisResult', (), {
                'article_id': 'test_001',
                'risk_score': 0.7,
                'sentiment': {'positive': 0.2, 'neutral': 0.3, 'negative': 0.5},
                'entities': [type('Entity', (), {'text': '测试公司'})()],
                'keywords': ['风险', '财务', '调查'],
                'summary': '测试公司面临财务调查风险'
            })()
        ]
        
        # 执行综合评估
        result = await evaluator.evaluate_comprehensive_risk(
            "测试公司", mock_analysis_results
        )
        
        print("综合风险评估结果:")
        print(f"实体: {result['entity']}")
        print(f"传统评估风险等级: {result['traditional_assessment']['risk_level']}")
        
        if result['llm_prediction']:
            print(f"AI预测趋势: {result['llm_prediction']['risk_trend']}")
            print(f"AI预测置信度: {result['llm_prediction']['confidence_score']}")
        
        print("综合洞察:")
        for insight in result['combined_insights']:
            print(f"- {insight}")
    
    asyncio.run(main())
