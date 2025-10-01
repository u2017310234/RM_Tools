"""
Intelligent Risk Scoring System with Gemini Integration
基于 Gemini 的智能风险评分系统
"""
import json
import logging
import asyncio
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timezone
from analysis.gemini_analyzer import GeminiAnalyzer, SemanticAnalysisResult
from enum import Enum

class RiskLevel(Enum):
    """风险等级"""
    CRITICAL = "critical"
    HIGH = "high" 
    MEDIUM = "medium"
    LOW = "low"
    MINIMAL = "minimal"

@dataclass
class IntelligentRiskAssessment:
    """智能风险评估结果"""
    entity_name: str
    entity_type: str
    overall_risk_score: float
    risk_level: RiskLevel
    gemini_analysis: SemanticAnalysisResult
    risk_factors: Dict[str, float]
    risk_indicators: List[str]
    compliance_issues: List[str]
    geographic_risks: List[str]
    temporal_factors: List[str]
    confidence_score: float
    assessment_timestamp: str
    data_sources: List[str]
    recommendations: List[str]
    alert_priority: str

class IntelligentRiskEvaluator:
    """智能风险评估器"""
    
    def __init__(self, config_path: str = "config/mcp_config.json"):
        self.logger = self._setup_logger()
        self.config = self._load_config(config_path)
        
        # 初始化 Gemini 分析器
        self.gemini_analyzer = GeminiAnalyzer(config_path)
        
        # 风险权重配置
        self.risk_weights = self._load_risk_weights()
        self.geographic_risk_data = self._load_geographic_risks()
        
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
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Failed to load config: {e}")
            return {}
            
    def _load_risk_weights(self) -> Dict[str, float]:
        """加载风险权重配置"""
        return {
            "gemini_semantic_score": 0.35,      # Gemini 语义分析权重
            "sanctions_list_match": 0.25,       # 制裁清单匹配权重  
            "ofac_mentions": 0.20,              # OFAC 提及权重
            "geographic_risk": 0.15,            # 地理风险权重
            "temporal_urgency": 0.10,           # 时间紧迫性权重
            "entity_type": 0.08,                # 实体类型权重
            "source_credibility": 0.07,         # 来源可信度权重
            "compliance_indicators": 0.15       # 合规指标权重
        }
        
    def _load_geographic_risks(self) -> Dict[str, float]:
        """加载地理风险数据"""
        return {
            # 高风险国家/地区
            "iran": 0.9, "north korea": 0.9, "syria": 0.9, "cuba": 0.8,
            "russia": 0.8, "belarus": 0.7, "myanmar": 0.7, "venezuela": 0.8,
            "afghanistan": 0.8, "somalia": 0.7, "sudan": 0.7, "yemen": 0.7,
            
            # 中等风险
            "china": 0.6, "turkey": 0.5, "lebanon": 0.6, "iraq": 0.6,
            "libya": 0.6, "pakistan": 0.5, "ukraine": 0.4,
            
            # 较低风险但需监控
            "hong kong": 0.3, "singapore": 0.2, "uae": 0.3, "switzerland": 0.2
        }
        
    async def evaluate_comprehensive_risk(
        self, 
        content: str, 
        source: str = "",
        url: str = "",
        context_data: Optional[Dict] = None
    ) -> IntelligentRiskAssessment:
        """综合智能风险评估"""
        
        self.logger.info(f"Starting comprehensive risk evaluation for content from {source}")
        
        try:
            # 1. 使用 Gemini 进行语义分析
            gemini_result = await self.gemini_analyzer.analyze_sanctions_content(
                content, source, url
            )
            
            # 2. 计算多维度风险评分
            risk_factors = await self._calculate_multidimensional_risk(
                gemini_result, context_data or {}
            )
            
            # 3. 确定整体风险等级
            overall_score, risk_level = self._determine_overall_risk(risk_factors)
            
            # 4. 生成风险指标和建议
            risk_indicators = self._identify_risk_indicators(gemini_result, risk_factors)
            compliance_issues = self._identify_compliance_issues(gemini_result)
            geographic_risks = self._assess_geographic_risks(gemini_result.geographic_mentions)
            temporal_factors = self._assess_temporal_factors(content, gemini_result)
            recommendations = self._generate_risk_recommendations(risk_level, risk_factors)
            
            # 5. 确定告警优先级
            alert_priority = self._determine_alert_priority(risk_level, risk_factors)
            
            # 6. 计算置信度
            confidence_score = self._calculate_confidence_score(gemini_result, risk_factors)
            
            return IntelligentRiskAssessment(
                entity_name=self._extract_primary_entity(gemini_result),
                entity_type=self._determine_entity_type(gemini_result),
                overall_risk_score=overall_score,
                risk_level=risk_level,
                gemini_analysis=gemini_result,
                risk_factors=risk_factors,
                risk_indicators=risk_indicators,
                compliance_issues=compliance_issues,
                geographic_risks=geographic_risks,
                temporal_factors=temporal_factors,
                confidence_score=confidence_score,
                assessment_timestamp=datetime.now(timezone.utc).isoformat(),
                data_sources=[source] if source else ["unknown"],
                recommendations=recommendations,
                alert_priority=alert_priority
            )
            
        except Exception as e:
            self.logger.error(f"Risk evaluation failed: {e}")
            return self._create_error_assessment(content, source, str(e))
            
    async def _calculate_multidimensional_risk(
        self, 
        gemini_result: SemanticAnalysisResult,
        context_data: Dict
    ) -> Dict[str, float]:
        """计算多维度风险因子"""
        
        risk_factors = {}
        
        # 1. Gemini 语义分析评分
        risk_factors["gemini_semantic_score"] = gemini_result.sanctions_relevance_score
        
        # 2. OFAC 提及评分
        risk_factors["ofac_mentions"] = self._score_ofac_mentions(gemini_result.ofac_mentions)
        
        # 3. 地理风险评分
        risk_factors["geographic_risk"] = self._score_geographic_risk(
            gemini_result.geographic_mentions
        )
        
        # 4. 实体类型风险评分
        risk_factors["entity_type"] = self._score_entity_types(gemini_result.entities)
        
        # 5. 合规指标评分
        risk_factors["compliance_indicators"] = self._score_compliance_indicators(
            gemini_result.compliance_indicators
        )
        
        # 6. 时间紧迫性评分
        risk_factors["temporal_urgency"] = self._score_temporal_urgency(
            gemini_result.key_topics, gemini_result.text
        )
        
        # 7. 来源可信度评分（基于上下文数据）
        risk_factors["source_credibility"] = context_data.get("source_credibility", 0.5)
        
        # 8. 制裁清单匹配评分（如果有相关数据）
        risk_factors["sanctions_list_match"] = self._score_sanctions_match(
            gemini_result.entities, context_data
        )
        
        return risk_factors
        
    def _score_ofac_mentions(self, ofac_mentions: List[Dict]) -> float:
        """OFAC 提及评分"""
        if not ofac_mentions:
            return 0.0
            
        total_score = 0.0
        for mention in ofac_mentions:
            relevance = mention.get("relevance_score", 0.5)
            total_score += relevance
            
        # 标准化到 0-1 范围
        return min(total_score / len(ofac_mentions), 1.0)
        
    def _score_geographic_risk(self, geographic_mentions: List[str]) -> float:
        """地理风险评分"""
        if not geographic_mentions:
            return 0.0
            
        max_risk = 0.0
        for location in geographic_mentions:
            location_lower = location.lower()
            for risk_location, risk_score in self.geographic_risk_data.items():
                if risk_location in location_lower:
                    max_risk = max(max_risk, risk_score)
                    break
                    
        return max_risk
        
    def _score_entity_types(self, entities: List[Dict]) -> float:
        """实体类型风险评分"""
        if not entities:
            return 0.0
            
        # 不同实体类型的风险权重
        entity_risk_weights = {
            "PERSON": 0.7,      # 个人实体较高风险
            "ORG": 0.8,         # 组织实体高风险  
            "GPE": 0.6,         # 地理政治实体中等风险
            "MONEY": 0.9,       # 金额实体很高风险
            "DATE": 0.3         # 日期实体低风险
        }
        
        total_risk = 0.0
        entity_count = 0
        
        for entity in entities:
            entity_type = entity.get("type", "")
            risk_weight = entity_risk_weights.get(entity_type, 0.5)
            relevance = entity.get("relevance", 0.5)
            
            total_risk += risk_weight * relevance
            entity_count += 1
            
        return total_risk / max(entity_count, 1) if entity_count > 0 else 0.0
        
    def _score_compliance_indicators(self, compliance_indicators: List[str]) -> float:
        """合规指标评分"""
        if not compliance_indicators:
            return 0.0
            
        # 合规指标权重
        indicator_weights = {
            "violation": 0.9,
            "enforcement": 0.8, 
            "penalty": 0.7,
            "investigation": 0.6,
            "compliance": 0.5,
            "monitoring": 0.4,
            "reporting": 0.3
        }
        
        total_score = 0.0
        matched_indicators = 0
        
        for indicator in compliance_indicators:
            indicator_lower = indicator.lower()
            for keyword, weight in indicator_weights.items():
                if keyword in indicator_lower:
                    total_score += weight
                    matched_indicators += 1
                    break
                    
        return min(total_score / max(matched_indicators, 1), 1.0) if matched_indicators > 0 else 0.0
        
    def _score_temporal_urgency(self, key_topics: List[str], text: str) -> float:
        """时间紧迫性评分"""
        urgency_keywords = [
            "immediate", "urgent", "breaking", "alert", "emergency",
            "now", "today", "recently", "latest", "new", "updated"
        ]
        
        text_lower = text.lower()
        topics_text = " ".join(key_topics).lower()
        
        urgency_count = 0
        for keyword in urgency_keywords:
            if keyword in text_lower or keyword in topics_text:
                urgency_count += 1
                
        return min(urgency_count / len(urgency_keywords), 1.0)
        
    def _score_sanctions_match(self, entities: List[Dict], context_data: Dict) -> float:
        """制裁清单匹配评分"""
        # 这里可以集成实际的制裁清单匹配逻辑
        # 目前返回基于实体数量的简单评分
        if not entities:
            return 0.0
            
        # 简化版：基于实体数量和相关性
        total_relevance = sum(entity.get("relevance", 0.5) for entity in entities)
        return min(total_relevance / len(entities), 1.0)
        
    def _determine_overall_risk(self, risk_factors: Dict[str, float]) -> Tuple[float, RiskLevel]:
        """确定整体风险等级"""
        weighted_score = 0.0
        total_weight = 0.0
        
        for factor, score in risk_factors.items():
            weight = self.risk_weights.get(factor, 0.1)
            weighted_score += score * weight
            total_weight += weight
            
        overall_score = weighted_score / total_weight if total_weight > 0 else 0.0
        
        # 确定风险等级
        if overall_score >= 0.8:
            risk_level = RiskLevel.CRITICAL
        elif overall_score >= 0.6:
            risk_level = RiskLevel.HIGH
        elif overall_score >= 0.4:
            risk_level = RiskLevel.MEDIUM
        elif overall_score >= 0.2:
            risk_level = RiskLevel.LOW
        else:
            risk_level = RiskLevel.MINIMAL
            
        return overall_score, risk_level
        
    def _identify_risk_indicators(
        self, 
        gemini_result: SemanticAnalysisResult, 
        risk_factors: Dict[str, float]
    ) -> List[str]:
        """识别风险指标"""
        indicators = []
        
        if gemini_result.sanctions_relevance_score > 0.7:
            indicators.append("高制裁相关性")
            
        if gemini_result.ofac_mentions:
            indicators.append(f"明确OFAC提及 ({len(gemini_result.ofac_mentions)}次)")
            
        if risk_factors.get("geographic_risk", 0) > 0.7:
            indicators.append("高风险地理区域")
            
        if gemini_result.risk_level in ["high", "critical"]:
            indicators.append(f"Gemini评估为{gemini_result.risk_level}风险")
            
        if risk_factors.get("temporal_urgency", 0) > 0.6:
            indicators.append("时间敏感内容")
            
        return indicators
        
    def _identify_compliance_issues(self, gemini_result: SemanticAnalysisResult) -> List[str]:
        """识别合规问题"""
        issues = []
        
        if gemini_result.compliance_indicators:
            for indicator in gemini_result.compliance_indicators:
                if "violation" in indicator.lower():
                    issues.append(f"疑似违规行为: {indicator}")
                elif "penalty" in indicator.lower():
                    issues.append(f"处罚相关: {indicator}")
                elif "enforcement" in indicator.lower():
                    issues.append(f"执法行动: {indicator}")
                    
        return issues
        
    def _assess_geographic_risks(self, geographic_mentions: List[str]) -> List[str]:
        """评估地理风险"""
        risks = []
        
        for location in geographic_mentions:
            location_lower = location.lower()
            for risk_location, risk_score in self.geographic_risk_data.items():
                if risk_location in location_lower and risk_score > 0.5:
                    risk_description = f"{location} (风险评分: {risk_score:.2f})"
                    if risk_score > 0.8:
                        risk_description += " - 高风险区域"
                    elif risk_score > 0.6:
                        risk_description += " - 中等风险区域"
                    risks.append(risk_description)
                    break
                    
        return risks
        
    def _assess_temporal_factors(self, content: str, gemini_result: SemanticAnalysisResult) -> List[str]:
        """评估时间因素"""
        factors = []
        
        # 检查时间相关的关键词
        if any(keyword in content.lower() for keyword in ["recently", "new", "latest", "updated"]):
            factors.append("最新事件或更新")
            
        if any(keyword in content.lower() for keyword in ["immediate", "urgent", "emergency"]):
            factors.append("紧急或即时事件")
            
        # 基于情感分析
        if gemini_result.sentiment == "negative":
            factors.append("负面情感倾向")
            
        return factors
        
    def _generate_risk_recommendations(self, risk_level: RiskLevel, risk_factors: Dict[str, float]) -> List[str]:
        """生成风险建议"""
        recommendations = []
        
        if risk_level == RiskLevel.CRITICAL:
            recommendations.extend([
                "立即启动高级别风险应对程序",
                "通知合规和法务部门",
                "考虑暂停相关业务活动",
                "准备监管报告"
            ])
        elif risk_level == RiskLevel.HIGH:
            recommendations.extend([
                "加强监控和尽职调查",
                "评估业务关系和交易",
                "更新风险评估档案",
                "考虑额外的合规措施"
            ])
        elif risk_level == RiskLevel.MEDIUM:
            recommendations.extend([
                "持续监控相关情况",
                "定期审查风险状况",
                "保持警惕并记录相关信息"
            ])
            
        # 基于具体风险因子的建议
        if risk_factors.get("geographic_risk", 0) > 0.7:
            recommendations.append("特别关注地理风险区域的业务活动")
            
        if risk_factors.get("ofac_mentions", 0) > 0.6:
            recommendations.append("详细审查OFAC相关制裁清单")
            
        return recommendations
        
    def _determine_alert_priority(self, risk_level: RiskLevel, risk_factors: Dict[str, float]) -> str:
        """确定告警优先级"""
        if risk_level == RiskLevel.CRITICAL:
            return "P1-Critical"
        elif risk_level == RiskLevel.HIGH:
            return "P2-High"
        elif risk_level == RiskLevel.MEDIUM:
            return "P3-Medium"
        else:
            return "P4-Low"
            
    def _calculate_confidence_score(
        self, 
        gemini_result: SemanticAnalysisResult, 
        risk_factors: Dict[str, float]
    ) -> float:
        """计算置信度分数"""
        # 基于 Gemini 的置信度
        base_confidence = gemini_result.confidence_score
        
        # 基于数据完整性调整
        completeness_bonus = 0.0
        if gemini_result.entities:
            completeness_bonus += 0.1
        if gemini_result.geographic_mentions:
            completeness_bonus += 0.1
        if gemini_result.compliance_indicators:
            completeness_bonus += 0.1
            
        return min(base_confidence + completeness_bonus, 1.0)
        
    def _extract_primary_entity(self, gemini_result: SemanticAnalysisResult) -> str:
        """提取主要实体"""
        if gemini_result.entities:
            # 选择相关性最高的实体
            primary_entity = max(gemini_result.entities, key=lambda x: x.get("relevance", 0))
            return primary_entity.get("text", "Unknown Entity")
        return "Unknown Entity"
        
    def _determine_entity_type(self, gemini_result: SemanticAnalysisResult) -> str:
        """确定实体类型"""
        if gemini_result.entities:
            primary_entity = max(gemini_result.entities, key=lambda x: x.get("relevance", 0))
            return primary_entity.get("type", "Unknown")
        return "Unknown"
        
    def _create_error_assessment(self, content: str, source: str, error_msg: str) -> IntelligentRiskAssessment:
        """创建错误评估结果"""
        from analysis.gemini_analyzer import SemanticAnalysisResult
        
        empty_gemini_result = SemanticAnalysisResult(
            text=content,
            language="unknown",
            entities=[],
            sanctions_relevance_score=0.0,
            risk_level="low",
            key_topics=[],
            sentiment="neutral",
            summary="Analysis failed",
            ofac_mentions=[],
            compliance_indicators=[],
            geographic_mentions=[],
            confidence_score=0.0
        )
        
        return IntelligentRiskAssessment(
            entity_name="Error",
            entity_type="Unknown",
            overall_risk_score=0.0,
            risk_level=RiskLevel.MINIMAL,
            gemini_analysis=empty_gemini_result,
            risk_factors={},
            risk_indicators=[f"Analysis Error: {error_msg}"],
            compliance_issues=[],
            geographic_risks=[],
            temporal_factors=[],
            confidence_score=0.0,
            assessment_timestamp=datetime.now(timezone.utc).isoformat(),
            data_sources=[source] if source else [],
            recommendations=["重新执行风险评估"],
            alert_priority="P4-Low"
        )