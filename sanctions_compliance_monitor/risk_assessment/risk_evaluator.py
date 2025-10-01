"""
Sanctions Risk Evaluator
制裁风险评估器 - 基于多维度数据进行风险量化评估
"""
import json
import logging
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import re
import math

class RiskLevel(Enum):
    """风险等级"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    MINIMAL = "minimal"

@dataclass
class RiskFactors:
    """风险因子数据结构"""
    sanctions_match_score: float = 0.0
    keyword_relevance_score: float = 0.0
    geographic_risk_score: float = 0.0
    entity_risk_score: float = 0.0
    temporal_risk_score: float = 0.0
    source_credibility_score: float = 0.0
    sentiment_intensity_score: float = 0.0
    
@dataclass
class RiskAssessment:
    """风险评估结果"""
    entity_name: str
    entity_type: str
    overall_risk_score: float
    risk_level: RiskLevel
    risk_factors: RiskFactors
    key_indicators: List[str]
    risk_explanation: str
    confidence_score: float
    assessment_timestamp: str
    data_sources: List[str]
    recommendations: List[str]

class SanctionsRiskEvaluator:
    """制裁风险评估器"""
    
    def __init__(self, 
                 keywords_config_path: str = "config/risk_keywords.json",
                 weights_config_path: str = "config/risk_weights.json"):
        self.logger = self._setup_logger()
        self.keywords_config = self._load_config(keywords_config_path)
        self.weights_config = self._load_weights_config(weights_config_path)
        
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
        """加载关键词配置"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Failed to load keywords config: {e}")
            return {}
            
    def _load_weights_config(self, weights_path: str) -> Dict:
        """加载权重配置"""
        default_weights = {
            "risk_factors_weights": {
                "sanctions_match": 0.25,
                "keyword_relevance": 0.20,
                "geographic_risk": 0.15,
                "entity_risk": 0.15,
                "temporal_risk": 0.10,
                "source_credibility": 0.10,
                "sentiment_intensity": 0.05
            },
            "risk_thresholds": {
                "critical": 0.8,
                "high": 0.6,
                "medium": 0.4,
                "low": 0.2
            }
        }
        
        try:
            with open(weights_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                # 合并默认配置
                for key, value in default_weights.items():
                    if key not in config:
                        config[key] = value
                return config
        except Exception as e:
            self.logger.warning(f"Failed to load weights config, using defaults: {e}")
            return default_weights
            
    def evaluate_entity_risk(self, 
                           entity_name: str,
                           entity_type: str,
                           content_data: Dict[str, Any],
                           sanctions_data: List[Dict] = None) -> RiskAssessment:
        """评估实体的制裁风险"""
        
        # 计算各项风险因子
        risk_factors = self._calculate_risk_factors(
            entity_name, entity_type, content_data, sanctions_data
        )
        
        # 计算综合风险分数
        overall_score = self._calculate_overall_risk_score(risk_factors)
        
        # 确定风险等级
        risk_level = self._determine_risk_level(overall_score)
        
        # 生成关键指标
        key_indicators = self._generate_key_indicators(risk_factors, content_data)
        
        # 生成风险解释
        risk_explanation = self._generate_risk_explanation(risk_factors, risk_level)
        
        # 计算置信度
        confidence_score = self._calculate_confidence_score(risk_factors, content_data)
        
        # 生成建议
        recommendations = self._generate_recommendations(risk_level, risk_factors)
        
        return RiskAssessment(
            entity_name=entity_name,
            entity_type=entity_type,
            overall_risk_score=overall_score,
            risk_level=risk_level,
            risk_factors=risk_factors,
            key_indicators=key_indicators,
            risk_explanation=risk_explanation,
            confidence_score=confidence_score,
            assessment_timestamp=datetime.now(timezone.utc).isoformat(),
            data_sources=content_data.get('sources', []),
            recommendations=recommendations
        )
        
    def _calculate_risk_factors(self, 
                              entity_name: str,
                              entity_type: str,
                              content_data: Dict[str, Any],
                              sanctions_data: List[Dict] = None) -> RiskFactors:
        """计算各项风险因子"""
        
        # 制裁清单匹配分数
        sanctions_match_score = self._calculate_sanctions_match_score(
            entity_name, sanctions_data or []
        )
        
        # 关键词相关性分数
        keyword_relevance_score = self._calculate_keyword_relevance_score(
            content_data.get('content', ''),
            content_data.get('title', '')
        )
        
        # 地理风险分数
        geographic_risk_score = self._calculate_geographic_risk_score(
            content_data.get('content', ''),
            content_data.get('entities', {})
        )
        
        # 实体风险分数
        entity_risk_score = self._calculate_entity_risk_score(
            entity_name, entity_type, content_data.get('entities', {})
        )
        
        # 时间风险分数
        temporal_risk_score = self._calculate_temporal_risk_score(
            content_data.get('publish_date', ''),
            content_data.get('content', '')
        )
        
        # 来源可信度分数
        source_credibility_score = self._calculate_source_credibility_score(
            content_data.get('source', ''),
            content_data.get('source_type', '')
        )
        
        # 情绪强度分数
        sentiment_intensity_score = self._calculate_sentiment_intensity_score(
            content_data.get('sentiment', {}),
            content_data.get('content', '')
        )
        
        return RiskFactors(
            sanctions_match_score=sanctions_match_score,
            keyword_relevance_score=keyword_relevance_score,
            geographic_risk_score=geographic_risk_score,
            entity_risk_score=entity_risk_score,
            temporal_risk_score=temporal_risk_score,
            source_credibility_score=source_credibility_score,
            sentiment_intensity_score=sentiment_intensity_score
        )
        
    def _calculate_sanctions_match_score(self, entity_name: str, sanctions_data: List[Dict]) -> float:
        """计算制裁清单匹配分数"""
        if not sanctions_data:
            return 0.0
            
        max_score = 0.0
        entity_name_lower = entity_name.lower().strip()
        
        for sanction in sanctions_data:
            # 直接名称匹配
            sanction_name = sanction.get('name', '').lower().strip()
            if sanction_name and self._fuzzy_match(entity_name_lower, sanction_name):
                max_score = max(max_score, 1.0)
                continue
                
            # 别名匹配
            aliases = sanction.get('aliases', [])
            if aliases:
                for alias in aliases:
                    if alias and self._fuzzy_match(entity_name_lower, alias.lower().strip()):
                        max_score = max(max_score, 0.9)
                        
        return min(max_score, 1.0)
        
    def _calculate_keyword_relevance_score(self, content: str, title: str) -> float:
        """计算关键词相关性分数"""
        if not content and not title:
            return 0.0
            
        full_text = f"{title} {content}".lower()
        total_score = 0.0
        keyword_weights = self.keywords_config.get('keyword_weights', {})
        
        # 检查各类关键词
        for category, subcategories in self.keywords_config.get('sanctions_keywords', {}).items():
            if not isinstance(subcategories, dict):
                continue
                
            for subcategory, keywords in subcategories.items():
                weight = keyword_weights.get('sanctions_keywords', {}).get(subcategory, 0.5)
                
                for keyword in keywords:
                    if keyword.lower() in full_text:
                        total_score += weight
                        
        # 检查风险指标
        for risk_level, keywords in self.keywords_config.get('risk_indicators', {}).items():
            weight = keyword_weights.get('risk_indicators', {}).get(risk_level, 0.5)
            
            for keyword in keywords:
                if keyword.lower() in full_text:
                    total_score += weight
                    
        return min(total_score / 5.0, 1.0)  # 归一化到0-1
        
    def _calculate_geographic_risk_score(self, content: str, entities: Dict) -> float:
        """计算地理风险分数"""
        if not content:
            return 0.0
            
        content_lower = content.lower()
        max_score = 0.0
        
        # 高风险国家
        high_risk_countries = self.keywords_config.get('geographic_indicators', {}).get('high_risk_countries', [])
        for country in high_risk_countries:
            if country.lower() in content_lower:
                max_score = max(max_score, 0.9)
                
        # 高风险地区
        high_risk_regions = self.keywords_config.get('geographic_indicators', {}).get('high_risk_regions', [])
        for region in high_risk_regions:
            if region.lower() in content_lower:
                max_score = max(max_score, 0.8)
                
        # 监控国家
        monitoring_countries = self.keywords_config.get('geographic_indicators', {}).get('monitoring_countries', [])
        for country in monitoring_countries:
            if country.lower() in content_lower:
                max_score = max(max_score, 0.5)
                
        return max_score
        
    def _calculate_entity_risk_score(self, entity_name: str, entity_type: str, entities: Dict) -> float:
        """计算实体风险分数"""
        base_score = 0.0
        
        # 根据实体类型评估基础风险
        if entity_type == 'individual':
            base_score = 0.3  # 个人相对风险较低
        elif entity_type == 'entity':
            base_score = 0.5  # 实体风险中等
        elif entity_type in ['government', 'state_owned']:
            base_score = 0.7  # 政府/国有实体风险较高
            
        # 检查是否涉及高风险行业
        high_risk_sectors = self.keywords_config.get('entity_types', {}).get('sectors', [])
        entity_name_lower = entity_name.lower()
        
        for sector in high_risk_sectors:
            if sector.lower() in entity_name_lower:
                base_score = max(base_score, 0.6)
                
        return base_score
        
    def _calculate_temporal_risk_score(self, publish_date: str, content: str) -> float:
        """计算时间风险分数"""
        score = 0.0
        
        # 检查紧急性关键词
        urgency_keywords = self.keywords_config.get('sentiment_modifiers', {}).get('urgency', [])
        content_lower = content.lower()
        
        urgency_count = sum(1 for keyword in urgency_keywords if keyword.lower() in content_lower)
        score += min(urgency_count * 0.2, 0.6)
        
        # 基于发布时间的新鲜度评估
        if publish_date:
            try:
                pub_date = datetime.fromisoformat(publish_date.replace('Z', '+00:00'))
                now = datetime.now(timezone.utc)
                days_ago = (now - pub_date).days
                
                if days_ago <= 1:
                    score += 0.3
                elif days_ago <= 7:
                    score += 0.2
                elif days_ago <= 30:
                    score += 0.1
                    
            except Exception:
                pass
                
        return min(score, 1.0)
        
    def _calculate_source_credibility_score(self, source: str, source_type: str) -> float:
        """计算来源可信度分数"""
        base_score = 0.5
        
        # 官方来源可信度更高
        if source_type in ['government', 'regulatory', 'official']:
            base_score = 0.9
        elif source_type in ['news', 'media']:
            base_score = 0.7
        elif source_type in ['social', 'blog']:
            base_score = 0.3
            
        # 特定来源的可信度调整
        high_credibility_sources = [
            'reuters', 'bloomberg', 'financial times', 'wall street journal',
            'ofac', 'treasury', 'un', 'eu council', 'bbc', 'cnn'
        ]
        
        source_lower = source.lower()
        for credible_source in high_credibility_sources:
            if credible_source in source_lower:
                base_score = max(base_score, 0.8)
                break
                
        return base_score
        
    def _calculate_sentiment_intensity_score(self, sentiment: Dict, content: str) -> float:
        """计算情绪强度分数"""
        score = 0.0
        
        # 基于情绪分析结果
        if sentiment:
            sentiment_score = sentiment.get('compound', 0)
            # 负面情绪可能表示风险
            if sentiment_score < -0.3:
                score += 0.4
            elif sentiment_score < -0.1:
                score += 0.2
                
        # 检查升级/恶化关键词
        escalation_keywords = self.keywords_config.get('sentiment_modifiers', {}).get('escalation', [])
        content_lower = content.lower()
        
        escalation_count = sum(1 for keyword in escalation_keywords if keyword.lower() in content_lower)
        score += min(escalation_count * 0.15, 0.6)
        
        return min(score, 1.0)
        
    def _calculate_overall_risk_score(self, risk_factors: RiskFactors) -> float:
        """计算综合风险分数"""
        weights = self.weights_config.get('risk_factors_weights', {})
        
        score = (
            risk_factors.sanctions_match_score * weights.get('sanctions_match', 0.25) +
            risk_factors.keyword_relevance_score * weights.get('keyword_relevance', 0.20) +
            risk_factors.geographic_risk_score * weights.get('geographic_risk', 0.15) +
            risk_factors.entity_risk_score * weights.get('entity_risk', 0.15) +
            risk_factors.temporal_risk_score * weights.get('temporal_risk', 0.10) +
            risk_factors.source_credibility_score * weights.get('source_credibility', 0.10) +
            risk_factors.sentiment_intensity_score * weights.get('sentiment_intensity', 0.05)
        )
        
        return min(score, 1.0)
        
    def _determine_risk_level(self, overall_score: float) -> RiskLevel:
        """确定风险等级"""
        thresholds = self.weights_config.get('risk_thresholds', {})
        
        if overall_score >= thresholds.get('critical', 0.8):
            return RiskLevel.CRITICAL
        elif overall_score >= thresholds.get('high', 0.6):
            return RiskLevel.HIGH
        elif overall_score >= thresholds.get('medium', 0.4):
            return RiskLevel.MEDIUM
        elif overall_score >= thresholds.get('low', 0.2):
            return RiskLevel.LOW
        else:
            return RiskLevel.MINIMAL
            
    def _generate_key_indicators(self, risk_factors: RiskFactors, content_data: Dict) -> List[str]:
        """生成关键风险指标"""
        indicators = []
        
        if risk_factors.sanctions_match_score > 0.8:
            indicators.append("高度疑似制裁清单匹配")
        elif risk_factors.sanctions_match_score > 0.5:
            indicators.append("可能的制裁清单匹配")
            
        if risk_factors.keyword_relevance_score > 0.7:
            indicators.append("高关键词相关性")
            
        if risk_factors.geographic_risk_score > 0.8:
            indicators.append("高风险地理区域")
            
        if risk_factors.temporal_risk_score > 0.6:
            indicators.append("时效性风险")
            
        if risk_factors.sentiment_intensity_score > 0.6:
            indicators.append("负面情绪强烈")
            
        return indicators
        
    def _generate_risk_explanation(self, risk_factors: RiskFactors, risk_level: RiskLevel) -> str:
        """生成风险解释"""
        explanations = []
        
        if risk_factors.sanctions_match_score > 0.5:
            explanations.append(f"存在制裁清单匹配可能性({risk_factors.sanctions_match_score:.2f})")
            
        if risk_factors.keyword_relevance_score > 0.5:
            explanations.append(f"制裁相关关键词匹配度较高({risk_factors.keyword_relevance_score:.2f})")
            
        if risk_factors.geographic_risk_score > 0.5:
            explanations.append(f"涉及高风险地理区域({risk_factors.geographic_risk_score:.2f})")
            
        base_explanation = f"综合风险评级为{risk_level.value}。"
        
        if explanations:
            base_explanation += "主要风险因素：" + "；".join(explanations)
            
        return base_explanation
        
    def _calculate_confidence_score(self, risk_factors: RiskFactors, content_data: Dict) -> float:
        pass  # TODO: 實現置信度計算邏輯
