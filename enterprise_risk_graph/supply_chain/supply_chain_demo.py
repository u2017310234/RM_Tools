#!/usr/bin/env python3
"""
供应链风险分析演示
Supply Chain Risk Analysis Demo
"""

import sys
import os
import json
import time
from datetime import datetime, timedelta
from decimal import Decimal
import random

# 添加项目路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from supply_chain.supply_chain_entities import *
from supply_chain.supply_chain_analyzer import SupplyChainRiskAnalyzer
from graph_construction.graph_store import SQLiteGraphStore

class SupplyChainAnalysisDemo:
    """供应链风险分析演示类"""
    
    def __init__(self):
        """初始化演示系统"""
        print("🔗 正在初始化供应链风险分析系统...")
        
        # 初始化组件
        self.graph_store = SQLiteGraphStore("supply_chain_demo.db")
        self.analyzer = SupplyChainRiskAnalyzer(self.graph_store)
        
        print("✅ 供应链分析系统初始化完成")
    
    def generate_supply_chain_data(self):
        """生成供应链演示数据"""
        print("\n📊 生成供应链演示数据...")
        
        # 核心企业
        core_enterprise = {
            "id": "core_enterprise_001",
            "name": "智能制造科技有限公司",
            "type": "制造业",
            "location": "上海",
            "annual_revenue": 50000000000,  # 500亿
            "business_scope": "智能设备制造、新能源汽车零部件"
        }
        
        # 一级供应商数据
        tier1_suppliers = [
            {
                "id": "supplier_t1_001",
                "name": "精密零件制造商A",
                "location": "江苏苏州",
                "supply_volume_percentage": 35.0,
                "tier_level": "tier_1",
                "product_category": "核心零部件",
                "backup_suppliers_count": 1,
                "financial_stability_score": 0.85,
                "quality_score": 0.92,
                "lead_time_days": 15,
                "criticality_level": "high"
            },
            {
                "id": "supplier_t1_002", 
                "name": "电子元器件供应商B",
                "location": "广东深圳",
                "supply_volume_percentage": 28.0,
                "tier_level": "tier_1",
                "product_category": "电子元器件",
                "backup_suppliers_count": 2,
                "financial_stability_score": 0.78,
                "quality_score": 0.88,
                "lead_time_days": 10,
                "criticality_level": "medium"
            },
            {
                "id": "supplier_t1_003",
                "name": "原材料供应商C",
                "location": "山东青岛", 
                "supply_volume_percentage": 22.0,
                "tier_level": "tier_1",
                "product_category": "原材料",
                "backup_suppliers_count": 3,
                "financial_stability_score": 0.82,
                "quality_score": 0.90,
                "lead_time_days": 20,
                "criticality_level": "medium"
            },
            {
                "id": "supplier_t1_004",
                "name": "包装材料供应商D",
                "location": "浙江杭州",
                "supply_volume_percentage": 15.0,
                "tier_level": "tier_1", 
                "product_category": "包装材料",
                "backup_suppliers_count": 4,
                "financial_stability_score": 0.75,
                "quality_score": 0.85,
                "lead_time_days": 7,
                "criticality_level": "low"
            }
        ]
        
        # 二级供应商数据
        tier2_suppliers = [
            {
                "id": "supplier_t2_001",
                "name": "钢材供应商E",
                "location": "河北唐山",
                "supply_to": "supplier_t1_001",
                "tier_level": "tier_2",
                "financial_stability_score": 0.65,
                "quality_score": 0.80,
                "environmental_risk": "medium"
            },
            {
                "id": "supplier_t2_002",
                "name": "芯片制造商F",
                "location": "台湾新竹",
                "supply_to": "supplier_t1_002",
                "tier_level": "tier_2",
                "financial_stability_score": 0.90,
                "quality_score": 0.95,
                "geopolitical_risk": "high"
            },
            {
                "id": "supplier_t2_003",
                "name": "化工原料供应商G",
                "location": "江苏南京",
                "supply_to": "supplier_t1_003",
                "tier_level": "tier_2",
                "financial_stability_score": 0.72,
                "quality_score": 0.83,
                "environmental_risk": "high"
            }
        ]
        
        # 物流供应商数据
        logistics_providers = [
            {
                "id": "logistics_001",
                "name": "顺丰物流",
                "transportation_modes": ["陆运", "空运"],
                "coverage_area": "全国",
                "on_time_rate": 0.96,
                "carbon_emission_level": "medium"
            },
            {
                "id": "logistics_002", 
                "name": "中远海运",
                "transportation_modes": ["海运", "陆运"],
                "coverage_area": "国际",
                "on_time_rate": 0.92,
                "carbon_emission_level": "low"
            }
        ]
        
        # 供应链风险事件
        risk_events = [
            {
                "event_id": "risk_event_001",
                "event_type": "natural_disaster",
                "description": "台风影响华东地区供应商生产",
                "occurrence_date": datetime.now() - timedelta(days=30),
                "affected_suppliers": ["supplier_t1_001", "supplier_t1_003"],
                "severity_level": "high",
                "recovery_days": 7
            },
            {
                "event_id": "risk_event_002",
                "event_type": "supplier_financial",
                "description": "二级供应商财务困难",
                "occurrence_date": datetime.now() - timedelta(days=15),
                "affected_suppliers": ["supplier_t2_001"],
                "severity_level": "medium",
                "recovery_days": 14
            }
        ]
        
        return {
            "core_enterprise": core_enterprise,
            "tier1_suppliers": tier1_suppliers,
            "tier2_suppliers": tier2_suppliers,
            "logistics_providers": logistics_providers,
            "risk_events": risk_events
        }
    
    def demonstrate_concentration_analysis(self, enterprise_id):
        """演示供应商集中度分析"""
        print(f"\n📈 供应商集中度风险分析 - {enterprise_id}")
        print("=" * 50)
        
        # 执行集中度分析
        concentration_analysis = self.analyzer.analyze_supplier_concentration_risk(enterprise_id)
        
        print(f"🔍 分析结果:")
        print(f"   HHI指数: {concentration_analysis['hhi_index']}")
        print(f"   前5大供应商集中度: {concentration_analysis['top5_concentration']}%")
        print(f"   单一供应源依赖数量: {len(concentration_analysis['single_source_dependencies'])}")
        print(f"   风险等级: {concentration_analysis['concentration_risk_level']}")
        
        print(f"\n📋 改进建议:")
        for i, recommendation in enumerate(concentration_analysis['recommendations'], 1):
            print(f"   {i}. {recommendation}")
        
        # 显示供应商分布
        print(f"\n📊 主要供应商分布:")
        for supplier in concentration_analysis['supplier_distribution'][:5]:
            print(f"   • {supplier.get('name', 'N/A')}: {supplier.get('volume_percentage', 0):.1f}%")
        
        return concentration_analysis
    
    def demonstrate_resilience_analysis(self, enterprise_id):
        """演示供应链韧性分析"""
        print(f"\n🛡️ 供应链韧性评估 - {enterprise_id}")
        print("=" * 50)
        
        # 执行韧性分析
        resilience_analysis = self.analyzer.analyze_supply_chain_resilience(enterprise_id)
        
        print(f"🎯 韧性评分:")
        metrics = resilience_analysis['metrics']
        print(f"   综合韧性评分: {metrics['overall_resilience']:.1f}/100")
        print(f"   冗余性评分: {metrics['redundancy_score']:.1f}/100")
        print(f"   多样性评分: {metrics['diversity_score']:.1f}/100")
        print(f"   适应性评分: {metrics['adaptability_score']:.1f}/100")
        print(f"   鲁棒性评分: {metrics['robustness_score']:.1f}/100")
        
        print(f"\n⚠️ 薄弱环节:")
        for weak_point in resilience_analysis['weak_points']:
            print(f"   • {weak_point}")
        
        print(f"\n💡 改进建议:")
        for suggestion in resilience_analysis['improvement_suggestions']:
            print(f"   • {suggestion}")
        
        return resilience_analysis
    
    def demonstrate_critical_supplier_identification(self, enterprise_id):
        """演示关键供应商识别"""
        print(f"\n🎯 关键供应商识别 - {enterprise_id}")
        print("=" * 50)
        
        # 识别关键供应商
        critical_suppliers = self.analyzer.identify_critical_suppliers(enterprise_id)
        
        print(f"🔍 发现 {len(critical_suppliers)} 个关键供应商:")
        
        for supplier in critical_suppliers:
            print(f"\n📍 {supplier['supplier_name']}")
            print(f"   临界性评分: {supplier['criticality_score']:.3f}")
            print(f"   风险缓解优先级: {supplier['risk_mitigation_priority']}")
            
            print(f"   关键因素:")
            for factor in supplier['criticality_factors']:
                print(f"     • {factor}")
            
            print(f"   推荐行动:")
            for action in supplier['recommended_actions']:
                print(f"     • {action}")
        
        return critical_suppliers
    
    def demonstrate_disruption_simulation(self):
        """演示供应链中断情景模拟"""
        print(f"\n🎮 供应链中断情景模拟")
        print("=" * 50)
        
        # 创建中断情景
        scenario = SupplyChainScenario(
            scenario_id="scenario_001",
            scenario_name="华东地区自然灾害影响",
            scenario_description="台风导致华东地区多个供应商停产",
            affected_suppliers=["supplier_t1_001", "supplier_t1_003", "supplier_t2_001"],
            disruption_type=SupplyChainRiskType.NATURAL_DISASTER,
            disruption_duration_days=10,
            disruption_severity=RiskLevel.HIGH,
            recommended_actions=[
                "启动备用供应商",
                "调整生产计划",
                "增加安全库存",
                "寻找临时供应源"
            ]
        )
        
        print(f"📋 模拟情景: {scenario.scenario_name}")
        print(f"   影响供应商数量: {len(scenario.affected_suppliers)}")
        print(f"   中断类型: {scenario.disruption_type.value}")
        print(f"   严重程度: {scenario.disruption_severity.value}")
        print(f"   持续天数: {scenario.disruption_duration_days}")
        
        # 运行模拟
        simulation_results = self.analyzer.simulate_supply_disruption(scenario)
        
        print(f"\n📊 模拟结果:")
        direct_impact = simulation_results['impact_analysis']['direct']
        print(f"   受影响供应商: {direct_impact['affected_suppliers_count']}")
        print(f"   估计产能损失: {direct_impact['estimated_capacity_loss']:.1%}")
        print(f"   即时成本影响: ¥{direct_impact['immediate_cost_impact']:,.0f}")
        
        print(f"\n⏰ 恢复时间线:")
        recovery = simulation_results['recovery_timeline']
        print(f"   预计恢复天数: {recovery['estimated_recovery_days']}")
        
        for phase in recovery['phases']:
            print(f"   📅 {phase['phase']} ({phase['duration_days']}天)")
            for activity in phase['activities']:
                print(f"      • {activity}")
        
        print(f"\n🔀 级联效应:")
        for effect in simulation_results['cascade_effects'][:3]:
            print(f"   第{effect['day']}天: {effect['description']} ({effect['impact_level']})")
        
        return simulation_results
    
    def demonstrate_visibility_analysis(self, enterprise_id):
        """演示供应链可视性分析"""
        print(f"\n👁️ 供应链可视性分析 - {enterprise_id}")
        print("=" * 50)
        
        # 分析可视性
        visibility_analysis = self.analyzer.analyze_supply_chain_visibility(enterprise_id)
        
        print(f"🔍 可视性评分:")
        metrics = visibility_analysis['tier_metrics']
        print(f"   整体可视性: {visibility_analysis['visibility_score']:.1f}%")
        print(f"   一级供应商可视性: {metrics['tier_1_visibility']:.1f}%")
        print(f"   二级供应商可视性: {metrics['tier_2_visibility']:.1f}%")
        print(f"   三级供应商可视性: {metrics['tier_3_visibility']:.1f}%")
        
        print(f"\n⚠️ 可视性盲点:")
        for blind_spot in visibility_analysis['blind_spots']:
            print(f"   • {blind_spot}")
        
        print(f"\n💡 改进建议:")
        for recommendation in visibility_analysis['improvement_recommendations']:
            print(f"   • {recommendation}")
        
        return visibility_analysis
    
    def demonstrate_carbon_footprint_analysis(self, enterprise_id):
        """演示供应链碳足迹分析"""
        print(f"\n🌱 供应链碳足迹分析 - {enterprise_id}")
        print("=" * 50)
        
        # 分析碳足迹
        carbon_analysis = self.analyzer.calculate_supply_chain_carbon_footprint(enterprise_id)
        
        print(f"📊 碳排放统计:")
        print(f"   总排放量: {carbon_analysis['total_emissions']:.1f} kg CO₂")
        print(f"   高排放路线数量: {len(carbon_analysis['high_emission_routes'])}")
        
        print(f"\n🚛 按运输方式排放分布:")
        for mode, emissions in carbon_analysis['emissions_by_mode'].items():
            percentage = (emissions / carbon_analysis['total_emissions']) * 100
            print(f"   {mode}: {emissions:.1f} kg CO₂ ({percentage:.1f}%)")
        
        if carbon_analysis['high_emission_routes']:
            print(f"\n⚠️ 高排放路线:")
            for route in carbon_analysis['high_emission_routes']:
                print(f"   • {route['route']}: {route['emissions']:.1f} kg CO₂ ({route['mode']})")
        
        print(f"\n🌿 减排建议:")
        for suggestion in carbon_analysis['reduction_opportunities']:
            print(f"   • {suggestion}")
        
        return carbon_analysis
    
    def generate_supply_chain_report(self, enterprise_id, analyses):
        """生成供应链综合分析报告"""
        print(f"\n📋 生成供应链综合分析报告")
        print("=" * 60)
        
        report = {
            "report_id": f"supply_chain_report_{enterprise_id}_{datetime.now().strftime('%Y%m%d')}",
            "enterprise_id": enterprise_id,
            "report_date": datetime.now().isoformat(),
            "executive_summary": {},
            "detailed_analysis": analyses,
            "recommendations": [],
            "action_plan": []
        }
        
        # 执行摘要
        concentration = analyses.get('concentration', {})
        resilience = analyses.get('resilience', {})
        
        report["executive_summary"] = {
            "overall_risk_level": self._determine_overall_risk_level(concentration, resilience),
            "key_findings": [
                f"供应商集中度风险: {concentration.get('concentration_risk_level', 'unknown')}",
                f"供应链韧性水平: {resilience.get('resilience_level', 'unknown')}",
                f"关键供应商数量: {len(analyses.get('critical_suppliers', []))}"
            ],
            "priority_actions": [
                "建立供应商多元化策略",
                "加强关键供应商监控",
                "完善应急响应计划"
            ]
        }
        
        print(f"📊 执行摘要:")
        print(f"   整体风险等级: {report['executive_summary']['overall_risk_level']}")
        print(f"   关键发现:")
        for finding in report['executive_summary']['key_findings']:
            print(f"     • {finding}")
        
        print(f"\n🎯 优先行动:")
        for action in report['executive_summary']['priority_actions']:
            print(f"     • {action}")
        
        # 保存报告
        report_file = f"supply_chain_report_{enterprise_id}_{datetime.now().strftime('%Y%m%d')}.json"
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2, default=str)
            print(f"\n💾 报告已保存: {report_file}")
        except Exception as e:
            print(f"\n❌ 报告保存失败: {e}")
        
        return report
    
    def _determine_overall_risk_level(self, concentration, resilience):
        """确定整体风险等级"""
        concentration_risk = concentration.get('concentration_risk_level', 'low')
        resilience_level = resilience.get('resilience_level', 'high')
        
        if concentration_risk == 'high' or resilience_level == 'low':
            return 'high'
        elif concentration_risk == 'medium' or resilience_level == 'medium':
            return 'medium'
        else:
            return 'low'
    
    def run_complete_demo(self):
        """运行完整的供应链分析演示"""
        print("🚀 供应链风险分析系统演示开始")
        print("=" * 60)
        
        try:
            # 1. 生成演示数据
            supply_chain_data = self.generate_supply_chain_data()
            enterprise_id = supply_chain_data['core_enterprise']['id']
            
            print(f"🏭 目标企业: {supply_chain_data['core_enterprise']['name']}")
            print(f"📍 企业位置: {supply_chain_data['core_enterprise']['location']}")
            print(f"💰 年营收: ¥{supply_chain_data['core_enterprise']['annual_revenue']:,}")
            
            # 等待用户确认
            input("\n按 Enter 键开始分析...")
            
            # 存储分析结果
            analyses = {}
            
            # 2. 供应商集中度分析
            analyses['concentration'] = self.demonstrate_concentration_analysis(enterprise_id)
            input("\n按 Enter 键继续...")
            
            # 3. 供应链韧性分析
            analyses['resilience'] = self.demonstrate_resilience_analysis(enterprise_id)
            input("\n按 Enter 键继续...")
            
            # 4. 关键供应商识别
            analyses['critical_suppliers'] = self.demonstrate_critical_supplier_identification(enterprise_id)
            input("\n按 Enter 键继续...")
            
            # 5. 中断情景模拟
            analyses['disruption_simulation'] = self.demonstrate_disruption_simulation()
            input("\n按 Enter 键继续...")
            
            # 6. 可视性分析
            analyses['visibility'] = self.demonstrate_visibility_analysis(enterprise_id)
            input("\n按 Enter 键继续...")
            
            # 7. 碳足迹分析
            analyses['carbon_footprint'] = self.demonstrate_carbon_footprint_analysis(enterprise_id)
            input("\n按 Enter 键继续...")
            
            # 8. 生成综合报告
            report = self.generate_supply_chain_report(enterprise_id, analyses)
            
            print("\n" + "=" * 60)
            print("✅ 供应链风险分析演示完成")
            
            print("\n💡 系统功能亮点:")
            print("   🔸 多维度风险评估 - 集中度、韧性、可视性、碳足迹")
            print("   🔸 关键供应商识别 - 基于多因素临界性评估模型")
            print("   🔸 情景模拟分析 - 预测中断影响和恢复时间")
            print("   🔸 实时监控预警 - 供应链风险动态跟踪")
            print("   🔸 智能优化建议 - AI驱动的改进方案推荐")
            
            print("\n🌐 应用场景:")
            print("   📈 制造业供应链优化")
            print("   🚗 汽车行业供应商管理")
            print("   💊 医药供应链合规")
            print("   🛒 零售供应链敏捷性")
            print("   🌱 绿色供应链转型")
            
            print(f"\n📊 访问可视化界面:")
            print(f"   打开 enterprise_risk_graph/supply_chain/supply_chain_visualization.html")
            
        except KeyboardInterrupt:
            print("\n\n⏹️ 演示被用户中断")
        except Exception as e:
            print(f"\n❌ 演示过程中发生错误: {e}")
            import traceback
            traceback.print_exc()

def main():
    """主函数"""
    print("供应链风险分析系统")
    print("Supply Chain Risk Analysis System")
    print("Version 1.0.0")
    print()
    
    demo = SupplyChainAnalysisDemo()
    demo.run_complete_demo()

if __name__ == "__main__":
    main()
