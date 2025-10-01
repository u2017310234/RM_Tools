"""
供应链风险分析器
Supply Chain Risk Analyzer
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
from collections import defaultdict, deque
import logging

from .supply_chain_entities import *
from ..models.entities import BaseNode, BaseEdge, RiskLevel
from ..graph_construction.graph_store import GraphStore

logger = logging.getLogger(__name__)

class SupplyChainRiskAnalyzer:
    """供应链风险分析器"""
    
    def __init__(self, graph_store: GraphStore):
        self.graph_store = graph_store
        self.risk_weights = {
            'financial': 0.25,
            'operational': 0.25,
            'geographic': 0.20,
            'concentration': 0.15,
            'quality': 0.15
        }
    
    def analyze_supplier_concentration_risk(self, center_entity_id: str) -> Dict[str, Any]:
        """分析供应商集中度风险"""
        logger.info(f"分析供应商集中度风险: {center_entity_id}")
        
        # 获取所有供应商关系
        suppliers = self._get_suppliers(center_entity_id)
        
        if not suppliers:
            return {
                "concentration_risk_level": "low",
                "hhi_index": 0,
                "top5_concentration": 0,
                "single_source_dependencies": [],
                "recommendations": ["建立供应商基础数据"]
            }
        
        # 计算HHI指数 (Herfindahl-Hirschman Index)
        total_volume = sum(s['volume_percentage'] for s in suppliers)
        if total_volume > 0:
            market_shares = [s['volume_percentage'] / total_volume for s in suppliers]
            hhi_index = sum(share ** 2 for share in market_shares) * 10000
        else:
            hhi_index = 0
        
        # 计算前5大供应商集中度
        sorted_suppliers = sorted(suppliers, key=lambda x: x['volume_percentage'], reverse=True)
        top5_concentration = sum(s['volume_percentage'] for s in sorted_suppliers[:5])
        
        # 识别单一供应源依赖
        single_source_deps = [
            s for s in suppliers 
            if s['volume_percentage'] > 80 and s['backup_suppliers_count'] == 0
        ]
        
        # 评估风险等级
        if hhi_index > 2500 or top5_concentration > 75:
            risk_level = "high"
        elif hhi_index > 1500 or top5_concentration > 60:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        # 生成建议
        recommendations = self._generate_concentration_recommendations(
            risk_level, hhi_index, top5_concentration, single_source_deps
        )
        
        return {
            "concentration_risk_level": risk_level,
            "hhi_index": hhi_index,
            "top5_concentration": top5_concentration,
            "total_suppliers": len(suppliers),
            "single_source_dependencies": single_source_deps,
            "supplier_distribution": sorted_suppliers[:10],
            "recommendations": recommendations
        }
    
    def analyze_supply_chain_resilience(self, center_entity_id: str) -> Dict[str, Any]:
        """分析供应链韧性"""
        logger.info(f"分析供应链韧性: {center_entity_id}")
        
        resilience_metrics = {
            "redundancy_score": 0.0,
            "diversity_score": 0.0,
            "adaptability_score": 0.0,
            "robustness_score": 0.0,
            "overall_resilience": 0.0
        }
        
        # 冗余性评分 - 备用供应商数量
        suppliers = self._get_suppliers(center_entity_id)
        if suppliers:
            backup_ratio = sum(1 for s in suppliers if s['backup_suppliers_count'] > 0) / len(suppliers)
            resilience_metrics["redundancy_score"] = min(backup_ratio * 100, 100)
        
        # 多样性评分 - 地理和行业分布
        geographic_diversity = self._calculate_geographic_diversity(suppliers)
        resilience_metrics["diversity_score"] = geographic_diversity
        
        # 适应性评分 - 供应商响应能力
        adaptability = self._calculate_adaptability_score(suppliers)
        resilience_metrics["adaptability_score"] = adaptability
        
        # 鲁棒性评分 - 供应商财务稳定性
        robustness = self._calculate_robustness_score(suppliers)
        resilience_metrics["robustness_score"] = robustness
        
        # 综合韧性评分
        weights = {"redundancy": 0.3, "diversity": 0.25, "adaptability": 0.25, "robustness": 0.2}
        overall_resilience = (
            resilience_metrics["redundancy_score"] * weights["redundancy"] +
            resilience_metrics["diversity_score"] * weights["diversity"] +
            resilience_metrics["adaptability_score"] * weights["adaptability"] +
            resilience_metrics["robustness_score"] * weights["robustness"]
        )
        resilience_metrics["overall_resilience"] = overall_resilience
        
        # 风险等级评估
        if overall_resilience >= 80:
            resilience_level = "high"
        elif overall_resilience >= 60:
            resilience_level = "medium"
        else:
            resilience_level = "low"
        
        return {
            "resilience_level": resilience_level,
            "metrics": resilience_metrics,
            "weak_points": self._identify_resilience_weak_points(resilience_metrics),
            "improvement_suggestions": self._generate_resilience_improvements(resilience_metrics)
        }
    
    def simulate_supply_disruption(self, disruption_scenario: SupplyChainScenario) -> Dict[str, Any]:
        """模拟供应链中断情景"""
        logger.info(f"模拟供应链中断: {disruption_scenario.scenario_name}")
        
        affected_suppliers = disruption_scenario.affected_suppliers
        disruption_severity = disruption_scenario.disruption_severity
        disruption_duration = disruption_scenario.disruption_duration_days
        
        simulation_results = {
            "scenario_id": disruption_scenario.scenario_id,
            "impact_analysis": {},
            "cascade_effects": [],
            "recovery_timeline": {},
            "mitigation_effectiveness": {}
        }
        
        # 直接影响分析
        direct_impact = self._calculate_direct_impact(affected_suppliers, disruption_severity)
        simulation_results["impact_analysis"]["direct"] = direct_impact
        
        # 级联效应分析
        cascade_effects = self._analyze_cascade_effects(affected_suppliers, disruption_duration)
        simulation_results["cascade_effects"] = cascade_effects
        
        # 恢复时间线预测
        recovery_timeline = self._predict_recovery_timeline(
            affected_suppliers, disruption_severity, disruption_duration
        )
        simulation_results["recovery_timeline"] = recovery_timeline
        
        # 缓解措施有效性评估
        mitigation_effectiveness = self._evaluate_mitigation_effectiveness(
            disruption_scenario.recommended_actions, direct_impact
        )
        simulation_results["mitigation_effectiveness"] = mitigation_effectiveness
        
        return simulation_results
    
    def identify_critical_suppliers(self, center_entity_id: str) -> List[Dict[str, Any]]:
        """识别关键供应商"""
        logger.info(f"识别关键供应商: {center_entity_id}")
        
        suppliers = self._get_suppliers(center_entity_id)
        critical_suppliers = []
        
        for supplier in suppliers:
            criticality_score = self._calculate_supplier_criticality(supplier)
            
            if criticality_score >= 0.7:  # 高临界值
                critical_suppliers.append({
                    "supplier_id": supplier["supplier_id"],
                    "supplier_name": supplier["name"],
                    "criticality_score": criticality_score,
                    "criticality_factors": self._analyze_criticality_factors(supplier),
                    "risk_mitigation_priority": "high",
                    "recommended_actions": self._generate_supplier_risk_actions(supplier)
                })
        
        # 按临界性排序
        critical_suppliers.sort(key=lambda x: x["criticality_score"], reverse=True)
        
        return critical_suppliers
    
    def analyze_supply_chain_visibility(self, center_entity_id: str) -> Dict[str, Any]:
        """分析供应链可视性"""
        logger.info(f"分析供应链可视性: {center_entity_id}")
        
        # 获取供应链网络深度
        tier_analysis = self._analyze_supply_tiers(center_entity_id)
        
        # 计算可视性评分
        visibility_metrics = {
            "tier_1_visibility": 100,  # 一级供应商通常完全可视
            "tier_2_visibility": tier_analysis.get("tier_2_coverage", 0),
            "tier_3_visibility": tier_analysis.get("tier_3_coverage", 0),
            "overall_visibility": 0
        }
        
        # 计算整体可视性
        weights = {"tier_1": 0.5, "tier_2": 0.3, "tier_3": 0.2}
        overall_visibility = (
            visibility_metrics["tier_1_visibility"] * weights["tier_1"] +
            visibility_metrics["tier_2_visibility"] * weights["tier_2"] +
            visibility_metrics["tier_3_visibility"] * weights["tier_3"]
        )
        visibility_metrics["overall_visibility"] = overall_visibility
        
        # 识别盲点
        blind_spots = self._identify_visibility_blind_spots(tier_analysis)
        
        return {
            "visibility_score": overall_visibility,
            "tier_metrics": visibility_metrics,
            "supply_network_depth": len(tier_analysis),
            "blind_spots": blind_spots,
            "visibility_gaps": self._analyze_visibility_gaps(tier_analysis),
            "improvement_recommendations": self._generate_visibility_improvements(visibility_metrics)
        }
    
    def calculate_supply_chain_carbon_footprint(self, center_entity_id: str) -> Dict[str, Any]:
        """计算供应链碳足迹"""
        logger.info(f"计算供应链碳足迹: {center_entity_id}")
        
        # 获取物流关系
        logistics_relations = self._get_logistics_relations(center_entity_id)
        
        carbon_analysis = {
            "total_emissions": 0.0,
            "emissions_by_mode": {},
            "emissions_by_route": {},
            "high_emission_routes": [],
            "reduction_opportunities": []
        }
        
        # 按运输方式计算排放
        transport_emissions = {
            "陆运": 0.021,  # kg CO2/km/吨
            "海运": 0.011,
            "空运": 0.602,
            "铁路": 0.022
        }
        
        for relation in logistics_relations:
            mode = relation.get("transportation_mode", "陆运")
            distance = relation.get("distance_km", 0)
            
            # 假设平均货物重量
            estimated_weight = 1.0  # 吨
            
            emission_factor = transport_emissions.get(mode, 0.021)
            route_emissions = distance * estimated_weight * emission_factor
            
            carbon_analysis["total_emissions"] += route_emissions
            
            if mode not in carbon_analysis["emissions_by_mode"]:
                carbon_analysis["emissions_by_mode"][mode] = 0
            carbon_analysis["emissions_by_mode"][mode] += route_emissions
            
            # 识别高排放路线
            if route_emissions > 100:  # kg CO2
                carbon_analysis["high_emission_routes"].append({
                    "route": relation.get("route_description", ""),
                    "mode": mode,
                    "distance": distance,
                    "emissions": route_emissions
                })
        
        # 生成减排建议
        carbon_analysis["reduction_opportunities"] = self._generate_carbon_reduction_suggestions(
            carbon_analysis["emissions_by_mode"],
            carbon_analysis["high_emission_routes"]
        )
        
        return carbon_analysis
    
    def _get_suppliers(self, center_entity_id: str) -> List[Dict[str, Any]]:
        """获取供应商信息"""
        # 模拟供应商数据
        suppliers = [
            {
                "supplier_id": f"supplier_{i}",
                "name": f"供应商_{i}",
                "volume_percentage": np.random.uniform(5, 25),
                "backup_suppliers_count": np.random.randint(0, 3),
                "financial_stability_score": np.random.uniform(0.5, 1.0),
                "geographic_location": np.random.choice(["华东", "华南", "华北", "西南", "东北"]),
                "lead_time_days": np.random.randint(7, 30),
                "quality_score": np.random.uniform(0.7, 1.0)
            }
            for i in range(1, np.random.randint(8, 16))
        ]
        return suppliers
    
    def _calculate_geographic_diversity(self, suppliers: List[Dict]) -> float:
        """计算地理多样性"""
        if not suppliers:
            return 0
        
        locations = [s["geographic_location"] for s in suppliers]
        unique_locations = len(set(locations))
        max_diversity = min(len(suppliers), 5)  # 最多考虑5个地区
        
        return (unique_locations / max_diversity) * 100
    
    def _calculate_adaptability_score(self, suppliers: List[Dict]) -> float:
        """计算适应性评分"""
        if not suppliers:
            return 0
        
        # 基于交货时间和质量评分计算适应性
        avg_lead_time = np.mean([s["lead_time_days"] for s in suppliers])
        avg_quality = np.mean([s["quality_score"] for s in suppliers])
        
        # 交货时间越短，适应性越强
        lead_time_score = max(0, (30 - avg_lead_time) / 30 * 100)
        quality_score = avg_quality * 100
        
        return (lead_time_score + quality_score) / 2
    
    def _calculate_robustness_score(self, suppliers: List[Dict]) -> float:
        """计算鲁棒性评分"""
        if not suppliers:
            return 0
        
        avg_financial_stability = np.mean([s["financial_stability_score"] for s in suppliers])
        return avg_financial_stability * 100
    
    def _generate_concentration_recommendations(self, risk_level: str, hhi: float, 
                                              top5_conc: float, single_deps: List) -> List[str]:
        """生成集中度风险建议"""
        recommendations = []
        
        if risk_level == "high":
            recommendations.extend([
                "立即启动供应商多元化计划",
                "为关键原料寻找至少2个备用供应商",
                "考虑垂直整合关键供应环节"
            ])
        
        if hhi > 2000:
            recommendations.append("HHI指数过高，需要分散供应商采购比例")
        
        if top5_conc > 70:
            recommendations.append("前5大供应商集中度过高，增加中小供应商采购")
        
        if single_deps:
            recommendations.append(f"发现{len(single_deps)}个单一供应源依赖，需要紧急建立备选方案")
        
        return recommendations
    
    def _identify_resilience_weak_points(self, metrics: Dict[str, float]) -> List[str]:
        """识别韧性弱点"""
        weak_points = []
        
        for metric, score in metrics.items():
            if score < 50:
                weak_points.append(f"{metric}: {score:.1f}分 - 需要重点改进")
        
        return weak_points
    
    def _generate_resilience_improvements(self, metrics: Dict[str, float]) -> List[str]:
        """生成韧性改进建议"""
        improvements = []
        
        if metrics["redundancy_score"] < 60:
            improvements.append("增加备用供应商数量，提高供应冗余度")
        
        if metrics["diversity_score"] < 60:
            improvements.append("拓展供应商地理分布，降低区域集中风险")
        
        if metrics["adaptability_score"] < 60:
            improvements.append("选择响应更快、更灵活的供应商")
        
        if metrics["robustness_score"] < 60:
            improvements.append("加强供应商财务健康度监控")
        
        return improvements
    
    def _calculate_direct_impact(self, affected_suppliers: List[str], severity: RiskLevel) -> Dict:
        """计算直接影响"""
        severity_multipliers = {
            RiskLevel.LOW: 0.2,
            RiskLevel.MEDIUM: 0.5,
            RiskLevel.HIGH: 0.8,
            RiskLevel.CRITICAL: 1.0
        }
        
        multiplier = severity_multipliers[severity]
        
        return {
            "affected_suppliers_count": len(affected_suppliers),
            "estimated_capacity_loss": len(affected_suppliers) * 0.15 * multiplier,
            "immediate_cost_impact": len(affected_suppliers) * 50000 * multiplier,
            "service_level_impact": min(0.9, len(affected_suppliers) * 0.1 * multiplier)
        }
    
    def _analyze_cascade_effects(self, affected_suppliers: List[str], duration: int) -> List[Dict]:
        """分析级联效应"""
        cascade_effects = []
        
        # 模拟级联效应
        for day in range(1, min(duration + 1, 15)):  # 最多分析15天
            if day <= 3:
                effect_type = "immediate_shortage"
                impact_level = "medium"
            elif day <= 7:
                effect_type = "production_slowdown"
                impact_level = "high"
            else:
                effect_type = "customer_service_degradation"
                impact_level = "critical"
            
            cascade_effects.append({
                "day": day,
                "effect_type": effect_type,
                "impact_level": impact_level,
                "description": f"第{day}天：{effect_type}影响"
            })
        
        return cascade_effects
    
    def _predict_recovery_timeline(self, affected_suppliers: List[str], 
                                 severity: RiskLevel, duration: int) -> Dict:
        """预测恢复时间线"""
        base_recovery_days = {
            RiskLevel.LOW: 3,
            RiskLevel.MEDIUM: 7,
            RiskLevel.HIGH: 14,
            RiskLevel.CRITICAL: 30
        }
        
        recovery_days = base_recovery_days[severity] + duration
        
        return {
            "estimated_recovery_days": recovery_days,
            "phases": [
                {"phase": "应急响应", "duration_days": 1, "activities": ["启动应急计划", "联系备用供应商"]},
                {"phase": "临时替代", "duration_days": recovery_days // 3, "activities": ["激活备用供应", "调整生产计划"]},
                {"phase": "全面恢复", "duration_days": recovery_days * 2 // 3, "activities": ["恢复正常供应", "评估改进"]}
            ]
        }
    
    def _evaluate_mitigation_effectiveness(self, actions: List[str], impact: Dict) -> Dict:
        """评估缓解措施有效性"""
        # 简化的有效性评估
        effectiveness_scores = {
            "启动备用供应商": 0.7,
            "增加安全库存": 0.5,
            "调整生产计划": 0.6,
            "寻找临时供应源": 0.4
        }
        
        total_effectiveness = 0
        for action in actions:
            for key, score in effectiveness_scores.items():
                if key in action:
                    total_effectiveness += score
                    break
        
        return {
            "overall_effectiveness": min(total_effectiveness, 1.0),
            "risk_reduction_percentage": min(total_effectiveness * 100, 90),
            "recommended_additional_actions": [
                "建立供应商风险监控系统",
                "定期进行供应链压力测试"
            ]
        }
    
    def _calculate_supplier_criticality(self, supplier: Dict) -> float:
        """计算供应商临界性"""
        # 多因素评估供应商临界性
        volume_weight = supplier["volume_percentage"] / 100 * 0.4
        backup_weight = (1 - supplier["backup_suppliers_count"] / 3) * 0.3
        quality_weight = (1 - supplier["quality_score"]) * 0.2
        lead_time_weight = min(supplier["lead_time_days"] / 30, 1) * 0.1
        
        criticality = volume_weight + backup_weight + quality_weight + lead_time_weight
        return min(criticality, 1.0)
    
    def _analyze_criticality_factors(self, supplier: Dict) -> List[str]:
        """分析临界性因素"""
        factors = []
        
        if supplier["volume_percentage"] > 30:
            factors.append("供应量占比过高")
        
        if supplier["backup_suppliers_count"] == 0:
            factors.append("缺乏备用供应商")
        
        if supplier["quality_score"] < 0.8:
            factors.append("质量稳定性风险")
        
        if supplier["lead_time_days"] > 20:
            factors.append("交货周期较长")
        
        return factors
    
    def _generate_supplier_risk_actions(self, supplier: Dict) -> List[str]:
        """生成供应商风险行动建议"""
        actions = []
        
        if supplier["backup_suppliers_count"] == 0:
            actions.append("立即寻找并认证备用供应商")
        
        if supplier["volume_percentage"] > 40:
            actions.append("逐步降低对该供应商的依赖度")
        
        if supplier["financial_stability_score"] < 0.7:
            actions.append("加强供应商财务监控")
        
        actions.append("建立供应商风险预警机制")
        
        return actions
    
    def _analyze_supply_tiers(self, center_entity_id: str) -> Dict:
        """分析供应层级"""
        # 模拟供应层级分析
        return {
            "tier_1_suppliers": 15,
            "tier_2_suppliers": 45,
            "tier_3_suppliers": 120,
            "tier_2_coverage": 75,  # 可视性百分比
            "tier_3_coverage": 25,
            "max_depth": 4
        }
    
    def _identify_visibility_blind_spots(self, tier_analysis: Dict) -> List[str]:
        """识别可视性盲点"""
        blind_spots = []
        
        if tier_analysis.get("tier_2_coverage", 0) < 80:
            blind_spots.append("二级供应商可视性不足")
        
        if tier_analysis.get("tier_3_coverage", 0) < 50:
            blind_spots.append("三级供应商缺乏监控")
        
        if tier_analysis.get("max_depth", 0) > 4:
            blind_spots.append("供应链过于复杂，存在深层风险")
        
        return blind_spots
    
    def _analyze_visibility_gaps(self, tier_analysis: Dict) -> List[Dict]:
        """分析可视性差距"""
        gaps = []
        
        for tier in ["tier_2", "tier_3"]:
            coverage = tier_analysis.get(f"{tier}_coverage", 0)
            if coverage < 70:
                gaps.append({
                    "tier": tier,
                    "current_coverage": coverage,
                    "target_coverage": 80,
                    "gap": 80 - coverage
                })
        
        return gaps
    
    def _generate_visibility_improvements(self, metrics: Dict) -> List[str]:
        """生成可视性改进建议"""
        improvements = []
        
        if metrics["tier_2_visibility"] < 80:
            improvements.append("要求一级供应商提供二级供应商信息")
        
        if metrics["tier_3_visibility"] < 50:
            improvements.append("实施供应链映射项目")
        
        improvements.extend([
            "部署供应链可视性平台",
            "建立供应商信息共享机制",
            "定期进行供应链审计"
        ])
        
        return improvements
    
    def _get_logistics_relations(self, center_entity_id: str) -> List[Dict]:
        """获取物流关系"""
        # 模拟物流关系数据
        return [
            {
                "transportation_mode": "陆运",
                "distance_km": 500,
                "route_description": "华东-华南"
            },
            {
                "transportation_mode": "海运",
                "distance_km": 2000,
                "route_description": "上海-广州"
            },
            {
                "transportation_mode": "空运",
                "distance_km": 1200,
                "route_description": "北京-深圳"
            }
        ]
    
    def _generate_carbon_reduction_suggestions(self, emissions_by_mode: Dict, 
                                             high_emission_routes: List[Dict]) -> List[str]:
        """生成碳减排建议"""
        suggestions = []
        
        # 分析高排放运输方式
        if "空运" in emissions_by_mode and emissions_by_mode["空运"] > 100:
            suggestions.append("减少空运比例，优先使用海运或铁路运输")
        
        # 针对高排放路线
        if high_emission_routes:
            suggestions.append("优化高排放运输路线，考虑就近采购")
        
        suggestions.extend([
            "选择具有碳中和承诺的物流供应商",
            "推广使用电动货车和清洁能源",
            "实施碳排放监测和报告系统",
            "考虑碳抵消项目投资"
        ])
        
        return suggestions
