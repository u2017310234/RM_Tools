"""
动态压力测试模块
实现多情景压力测试和敏感性分析
"""

import numpy as np
import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import json
import matplotlib.pyplot as plt
import seaborn as sns

class StressScenario(Enum):
    """压力测试情景类型"""
    INTEREST_RATE_SHOCK = "interest_rate_shock"
    REVENUE_DECLINE = "revenue_decline"
    COST_INCREASE = "cost_increase"
    MARKET_CRASH = "market_crash"
    REGULATORY_CHANGE = "regulatory_change"
    COMMODITY_PRICE_SHOCK = "commodity_price_shock"
    CUSTOM = "custom"

@dataclass
class StressVariable:
    """压力测试变量"""
    name: str
    base_value: float
    stress_value: float
    unit: str
    description: str

@dataclass
class StressTestResult:
    """压力测试结果"""
    scenario_name: str
    scenario_type: StressScenario
    test_variables: List[StressVariable]
    baseline_metrics: Dict[str, float]
    stressed_metrics: Dict[str, float]
    impact_analysis: Dict[str, Any]
    risk_level: str
    recommendations: List[str]

class DynamicStressTesting:
    """
    动态压力测试系统
    """
    
    def __init__(self):
        """初始化压力测试系统"""
        self.predefined_scenarios = self._initialize_predefined_scenarios()
        self.custom_scenarios = {}
        self.test_history = []
        
        # 关键财务指标计算函数
        self.metric_calculators = {
            'interest_coverage_ratio': self._calculate_interest_coverage,
            'debt_to_equity_ratio': self._calculate_debt_to_equity,
            'current_ratio': self._calculate_current_ratio,
            'cash_flow_coverage': self._calculate_cash_flow_coverage,
            'return_on_equity': self._calculate_roe,
            'debt_service_coverage': self._calculate_debt_service_coverage
        }
        
    def _initialize_predefined_scenarios(self) -> Dict[str, Dict[str, Any]]:
        """初始化预定义压力情景"""
        return {
            'interest_rate_shock': {
                'name': '利率冲击情景',
                'description': '利率大幅上升对项目的影响',
                'variables': [
                    {'name': 'interest_rate', 'base_change': 0.02, 'unit': '%', 'description': '利率上升200基点'}
                ],
                'severity_levels': {
                    'mild': 0.01,      # 100基点
                    'moderate': 0.02,   # 200基点
                    'severe': 0.035     # 350基点
                }
            },
            'revenue_decline': {
                'name': '营收下降情景',
                'description': '市场需求下降导致营收减少',
                'variables': [
                    {'name': 'revenue', 'base_change': -0.30, 'unit': '%', 'description': '营收下降30%'}
                ],
                'severity_levels': {
                    'mild': -0.15,     # 下降15%
                    'moderate': -0.30,  # 下降30%
                    'severe': -0.50     # 下降50%
                }
            },
            'cost_increase': {
                'name': '成本上升情景',
                'description': '原材料或人工成本大幅上升',
                'variables': [
                    {'name': 'operating_cost', 'base_change': 0.50, 'unit': '%', 'description': '运营成本上升50%'}
                ],
                'severity_levels': {
                    'mild': 0.20,      # 上升20%
                    'moderate': 0.50,   # 上升50%
                    'severe': 0.80      # 上升80%
                }
            },
            'market_crash': {
                'name': '市场崩盘情景',
                'description': '整体市场大幅下跌',
                'variables': [
                    {'name': 'market_value', 'base_change': -0.40, 'unit': '%', 'description': '市场价值下跌40%'},
                    {'name': 'revenue', 'base_change': -0.25, 'unit': '%', 'description': '营收下降25%'}
                ],
                'severity_levels': {
                    'mild': {'market_value': -0.20, 'revenue': -0.10},
                    'moderate': {'market_value': -0.40, 'revenue': -0.25},
                    'severe': {'market_value': -0.60, 'revenue': -0.40}
                }
            },
            'commodity_shock': {
                'name': '大宗商品价格冲击',
                'description': '关键原材料价格大幅波动',
                'variables': [
                    {'name': 'commodity_cost', 'base_change': 0.75, 'unit': '%', 'description': '原材料成本上升75%'}
                ],
                'severity_levels': {
                    'mild': 0.30,      # 上升30%
                    'moderate': 0.75,   # 上升75%
                    'severe': 1.20      # 上升120%
                }
            }
        }
    
    def run_stress_test(self, project_data: Dict[str, Any], scenario_type: StressScenario, 
                       severity: str = 'moderate', custom_variables: List[StressVariable] = None) -> StressTestResult:
        """
        执行压力测试
        
        :param project_data: 项目财务数据
        :param scenario_type: 压力情景类型
        :param severity: 严重程度 ('mild', 'moderate', 'severe')
        :param custom_variables: 自定义变量（仅当scenario_type为CUSTOM时使用）
        :return: 压力测试结果
        """
        print(f"开始执行压力测试: {scenario_type.value} ({severity})")
        
        # 获取压力情景配置
        if scenario_type == StressScenario.CUSTOM:
            if not custom_variables:
                raise ValueError("自定义情景需要提供custom_variables参数")
            scenario_config = self._create_custom_scenario_config(custom_variables)
        else:
            scenario_config = self.predefined_scenarios.get(scenario_type.value)
            if not scenario_config:
                raise ValueError(f"未找到压力情景: {scenario_type.value}")
        
        # 计算基准指标
        baseline_metrics = self._calculate_baseline_metrics(project_data)
        print(f"基准指标计算完成")
        
        # 生成压力变量
        stress_variables = self._generate_stress_variables(scenario_config, severity, custom_variables)
        
        # 应用压力变量
        stressed_data = self._apply_stress_variables(project_data, stress_variables)
        
        # 计算压力后指标
        stressed_metrics = self._calculate_baseline_metrics(stressed_data)
        print(f"压力后指标计算完成")
        
        # 影响分析
        impact_analysis = self._analyze_impact(baseline_metrics, stressed_metrics)
        
        # 风险评级
        risk_level = self._assess_risk_level(impact_analysis)
        
        # 生成建议
        recommendations = self._generate_recommendations(impact_analysis, risk_level)
        
        result = StressTestResult(
            scenario_name=scenario_config['name'],
            scenario_type=scenario_type,
            test_variables=stress_variables,
            baseline_metrics=baseline_metrics,
            stressed_metrics=stressed_metrics,
            impact_analysis=impact_analysis,
            risk_level=risk_level,
            recommendations=recommendations
        )
        
        # 保存测试历史
        self.test_history.append({
            'timestamp': datetime.now().isoformat(),
            'scenario': scenario_type.value,
            'severity': severity,
            'result': result
        })
        
        print(f"压力测试完成，风险等级: {risk_level}")
        return result
    
    def run_multi_scenario_test(self, project_data: Dict[str, Any], 
                               scenarios: List[Tuple[StressScenario, str]]) -> List[StressTestResult]:
        """
        运行多情景压力测试
        
        :param project_data: 项目数据
        :param scenarios: 情景列表，每个元素为(情景类型, 严重程度)
        :return: 测试结果列表
        """
        print(f"开始执行多情景压力测试，共 {len(scenarios)} 个情景")
        
        results = []
        for i, (scenario_type, severity) in enumerate(scenarios, 1):
            print(f"\n执行第 {i}/{len(scenarios)} 个情景...")
            try:
                result = self.run_stress_test(project_data, scenario_type, severity)
                results.append(result)
            except Exception as e:
                print(f"情景 {scenario_type.value} 执行失败: {e}")
        
        print(f"\n多情景测试完成，成功执行 {len(results)} 个情景")
        return results
    
    def run_sensitivity_analysis(self, project_data: Dict[str, Any], 
                                variable_name: str, change_range: List[float]) -> Dict[str, Any]:
        """
        敏感性分析
        
        :param project_data: 项目数据
        :param variable_name: 变量名称
        :param change_range: 变化范围列表，如[-0.5, -0.3, -0.1, 0, 0.1, 0.3, 0.5]
        :return: 敏感性分析结果
        """
        print(f"开始执行敏感性分析: {variable_name}")
        
        sensitivity_results = {
            'variable_name': variable_name,
            'change_range': change_range,
            'metric_impacts': {},
            'elasticity': {}
        }
        
        baseline_metrics = self._calculate_baseline_metrics(project_data)
        
        for change in change_range:
            # 创建压力变量
            stress_var = StressVariable(
                name=variable_name,
                base_value=project_data.get(variable_name, 0),
                stress_value=project_data.get(variable_name, 0) * (1 + change),
                unit='%',
                description=f'{variable_name} 变化 {change:.1%}'
            )
            
            # 应用变化
            stressed_data = self._apply_stress_variables(project_data, [stress_var])
            stressed_metrics = self._calculate_baseline_metrics(stressed_data)
            
            # 记录每个指标的变化
            for metric_name, baseline_value in baseline_metrics.items():
                stressed_value = stressed_metrics.get(metric_name, 0)
                impact = (stressed_value - baseline_value) / baseline_value if baseline_value != 0 else 0
                
                if metric_name not in sensitivity_results['metric_impacts']:
                    sensitivity_results['metric_impacts'][metric_name] = []
                
                sensitivity_results['metric_impacts'][metric_name].append({
                    'variable_change': change,
                    'metric_change': impact,
                    'baseline_value': baseline_value,
                    'stressed_value': stressed_value
                })
        
        # 计算弹性系数
        for metric_name, impacts in sensitivity_results['metric_impacts'].items():
            elasticities = []
            for impact in impacts:
                if impact['variable_change'] != 0:
                    elasticity = impact['metric_change'] / impact['variable_change']
                    elasticities.append(elasticity)
            
            sensitivity_results['elasticity'][metric_name] = {
                'average': np.mean(elasticities) if elasticities else 0,
                'std': np.std(elasticities) if elasticities else 0,
                'max': max(elasticities) if elasticities else 0,
                'min': min(elasticities) if elasticities else 0
            }
        
        print(f"敏感性分析完成")
        return sensitivity_results
    
    def _generate_stress_variables(self, scenario_config: Dict[str, Any], severity: str, 
                                 custom_variables: List[StressVariable] = None) -> List[StressVariable]:
        """生成压力变量"""
        if custom_variables:
            return custom_variables
        
        variables = []
        severity_levels = scenario_config.get('severity_levels', {})
        
        for var_config in scenario_config['variables']:
            var_name = var_config['name']
            
            # 获取对应严重程度的变化幅度
            if isinstance(severity_levels.get(severity), dict):
                change = severity_levels[severity].get(var_name, var_config['base_change'])
            else:
                change = severity_levels.get(severity, var_config['base_change'])
            
            variables.append(StressVariable(
                name=var_name,
                base_value=0,  # 基准值在应用时设置
                stress_value=0,  # 压力值在应用时计算
                unit=var_config.get('unit', ''),
                description=f"{var_config['description']} ({severity}级别)"
            ))
        
        return variables
    
    def _apply_stress_variables(self, project_data: Dict[str, Any], 
                              stress_variables: List[StressVariable]) -> Dict[str, Any]:
        """应用压力变量到项目数据"""
        stressed_data = project_data.copy()
        
        for var in stress_variables:
            var_name = var.name
            if var_name in stressed_data:
                base_value = stressed_data[var_name]
                var.base_value = base_value
                
                # 计算压力值
                if var.stress_value == 0:  # 如果未设置，则根据描述计算
                    # 从描述中提取变化百分比
                    import re
                    percent_match = re.search(r'([-+]?\d+(?:\.\d+)?)%', var.description)
                    if percent_match:
                        change_percent = float(percent_match.group(1)) / 100
                        var.stress_value = base_value * (1 + change_percent)
                    else:
                        var.stress_value = base_value
                
                stressed_data[var_name] = var.stress_value
        
        return stressed_data
    
    def _calculate_baseline_metrics(self, data: Dict[str, Any]) -> Dict[str, float]:
        """计算基准财务指标"""
        metrics = {}
        
        for metric_name, calculator in self.metric_calculators.items():
            try:
                metrics[metric_name] = calculator(data)
            except Exception as e:
                print(f"计算指标 {metric_name} 时出错: {e}")
                metrics[metric_name] = 0.0
        
        return metrics
    
    def _calculate_interest_coverage(self, data: Dict[str, Any]) -> float:
        """计算利息覆盖率"""
        ebit = data.get('ebit', data.get('operating_income', 0))
        interest_expense = data.get('interest_expense', 0)
        
        if interest_expense == 0:
            return float('inf')
        
        return ebit / interest_expense
    
    def _calculate_debt_to_equity(self, data: Dict[str, Any]) -> float:
        """计算债务股权比"""
        total_debt = data.get('total_debt', data.get('total_liabilities', 0))
        total_equity = data.get('total_equity', data.get('shareholders_equity', 0))
        
        if total_equity == 0:
            return float('inf')
        
        return total_debt / total_equity
    
    def _calculate_current_ratio(self, data: Dict[str, Any]) -> float:
        """计算流动比率"""
        current_assets = data.get('current_assets', 0)
        current_liabilities = data.get('current_liabilities', 0)
        
        if current_liabilities == 0:
            return float('inf')
        
        return current_assets / current_liabilities
    
    def _calculate_cash_flow_coverage(self, data: Dict[str, Any]) -> float:
        """计算现金流覆盖率"""
        operating_cash_flow = data.get('operating_cash_flow', 0)
        total_debt = data.get('total_debt', 0)
        
        if total_debt == 0:
            return float('inf')
        
        return operating_cash_flow / total_debt
    
    def _calculate_roe(self, data: Dict[str, Any]) -> float:
        """计算净资产收益率"""
        net_income = data.get('net_income', 0)
        total_equity = data.get('total_equity', 0)
        
        if total_equity == 0:
            return 0
        
        return net_income / total_equity
    
    def _calculate_debt_service_coverage(self, data: Dict[str, Any]) -> float:
        """计算偿债覆盖率"""
        operating_cash_flow = data.get('operating_cash_flow', 0)
        debt_service = data.get('debt_service', data.get('interest_expense', 0))
        
        if debt_service == 0:
            return float('inf')
        
        return operating_cash_flow / debt_service
    
    def _analyze_impact(self, baseline: Dict[str, float], stressed: Dict[str, float]) -> Dict[str, Any]:
        """分析压力测试影响"""
        impact_analysis = {
            'metric_changes': {},
            'severe_impacts': [],
            'moderate_impacts': [],
            'mild_impacts': [],
            'overall_impact_score': 0
        }
        
        total_impact_score = 0
        metric_count = 0
        
        for metric_name in baseline:
            baseline_value = baseline[metric_name]
            stressed_value = stressed.get(metric_name, 0)
            
            if baseline_value != 0 and not np.isinf(baseline_value):
                change_percent = (stressed_value - baseline_value) / baseline_value
                change_absolute = stressed_value - baseline_value
                
                impact_info = {
                    'baseline_value': baseline_value,
                    'stressed_value': stressed_value,
                    'change_percent': change_percent,
                    'change_absolute': change_absolute,
                    'impact_severity': self._classify_impact_severity(change_percent, metric_name)
                }
                
                impact_analysis['metric_changes'][metric_name] = impact_info
                
                # 分类影响程度
                severity = impact_info['impact_severity']
                if severity == 'severe':
                    impact_analysis['severe_impacts'].append(metric_name)
                    total_impact_score += 3
                elif severity == 'moderate':
                    impact_analysis['moderate_impacts'].append(metric_name)
                    total_impact_score += 2
                elif severity == 'mild':
                    impact_analysis['mild_impacts'].append(metric_name)
                    total_impact_score += 1
                
                metric_count += 1
        
        # 计算整体影响评分
        if metric_count > 0:
            impact_analysis['overall_impact_score'] = total_impact_score / metric_count
        
        return impact_analysis
    
    def _classify_impact_severity(self, change_percent: float, metric_name: str) -> str:
        """分类影响严重程度"""
        abs_change = abs(change_percent)
        
        # 不同指标的严重程度阈值不同
        if metric_name in ['interest_coverage_ratio', 'current_ratio']:
            # 对于比率指标，下降更严重
            if change_percent < -0.3:  # 下降30%以上
                return 'severe'
            elif change_percent < -0.15:  # 下降15-30%
                return 'moderate'
            elif abs_change > 0.05:  # 变化5%以上
                return 'mild'
        else:
            # 对于其他指标
            if abs_change > 0.5:  # 变化50%以上
                return 'severe'
            elif abs_change > 0.25:  # 变化25-50%
                return 'moderate'
            elif abs_change > 0.1:  # 变化10-25%
                return 'mild'
        
        return 'minimal'
    
    def _assess_risk_level(self, impact_analysis: Dict[str, Any]) -> str:
        """评估整体风险等级"""
        severe_count = len(impact_analysis['severe_impacts'])
        moderate_count = len(impact_analysis['moderate_impacts'])
        overall_score = impact_analysis['overall_impact_score']
        
        if severe_count >= 2 or overall_score >= 2.5:
            return '高风险'
        elif severe_count >= 1 or moderate_count >= 3 or overall_score >= 1.5:
            return '中等风险'
        elif moderate_count >= 1 or overall_score >= 0.5:
            return '低风险'
        else:
            return '可接受风险'
    
    def _generate_recommendations(self, impact_analysis: Dict[str, Any], risk_level: str) -> List[str]:
        """生成建议"""
        recommendations = []
        
        severe_impacts = impact_analysis['severe_impacts']
        moderate_impacts = impact_analysis['moderate_impacts']
        
        if risk_level == '高风险':
            recommendations.append("建议重新评估项目可行性，考虑增加风险缓释措施")
            recommendations.append("建立应急资金储备，确保流动性充足")
            
        if 'interest_coverage_ratio' in severe_impacts:
            recommendations.append("建议优化债务结构，降低利息负担")
            
        if 'current_ratio' in severe_impacts:
            recommendations.append("建议增强短期流动性管理，确保营运资金充足")
            
        if 'debt_to_equity_ratio' in severe_impacts:
            recommendations.append("建议考虑股权融资，优化资本结构")
            
        if len(moderate_impacts) >= 2:
            recommendations.append("建议加强财务监控，定期评估关键指标")
            
        # 通用建议
        if risk_level in ['高风险', '中等风险']:
            recommendations.append("建议建立压力测试常态化机制")
            recommendations.append("考虑购买相关保险产品分散风险")
        
        return recommendations
    
    def _create_custom_scenario_config(self, custom_variables: List[StressVariable]) -> Dict[str, Any]:
        """创建自定义情景配置"""
        return {
            'name': '自定义压力情景',
            'description': '用户自定义的压力测试情景',
            'variables': [
                {
                    'name': var.name,
                    'base_change': 0,  # 自定义变量直接使用stress_value
                    'unit': var.unit,
                    'description': var.description
                }
                for var in custom_variables
            ]
        }

# 示例用法
if __name__ == '__main__':
    print("=== 动态压力测试演示 ===")
    
    # 创建压力测试系统
    stress_tester = DynamicStressTesting()
    
    # 示例项目数据
    project_data = {
        'revenue': 50000000,           # 营业收入5000万
        'operating_income': 12000000,  # 营业利润1200万
        'ebit': 12000000,             # 息税前利润
        'net_income': 8000000,        # 净利润800万
        'interest_expense': 2000000,   # 利息费用200万
        'total_assets': 80000000,      # 总资产8000万
        'current_assets': 30000000,    # 流动资产3000万
        'total_liabilities': 30000000, # 总负债3000万
        'current_liabilities': 15000000, # 流动负债1500万
        'total_equity': 50000000,      # 股东权益5000万
        'operating_cash_flow': 10000000, # 经营现金流1000万
        'total_debt': 25000000,        # 总债务2500万
        'debt_service': 3000000        # 债务服务300万
    }
    
    print("项目基础数据加载完成")
    
    # 单一情景压力测试
    print("\n=== 利率冲击压力测试 ===")
    result1 = stress_tester.run_stress_test(
        project_data, 
        StressScenario.INTEREST_RATE_SHOCK, 
        severity='moderate'
    )
    
    print(f"情景: {result1.scenario_name}")
    print(f"风险等级: {result1.risk_level}")
    print("主要影响:")
    for metric, change_info in result1.impact_analysis['metric_changes'].items():
        if change_info['impact_severity'] != 'minimal':
            print(f"- {metric}: 变化 {change_info['change_percent']:.2%} ({change_info['impact_severity']})")
    
    print("\n=== 营收下降压力测试 ===")
    result2 = stress_tester.run_stress_test(
        project_data, 
        StressScenario.REVENUE_DECLINE, 
        severity='severe'
    )
    
    print(f"情景: {result2.scenario_name}")
    print(f"风险等级: {result2.risk_level}")
    print("建议措施:")
    for i, rec in enumerate(result2.recommendations, 1):
        print(f"{i}. {rec}")
    
    # 多情景压力测试
    print("\n=== 多情景压力测试 ===")
    scenarios = [
        (StressScenario.INTEREST_RATE_SHOCK, 'moderate'),
        (StressScenario.REVENUE_DECLINE, 'moderate'),
        (StressScenario.COST_INCREASE, 'moderate')
    ]
    
    multi_results = stress_tester.run_multi_scenario_test(project_data, scenarios)
    
    print(f"多情景测试结果汇总:")
    for result in multi_results:
        print(f"- {result.scenario_name}: {result.risk_level}")
    
    # 敏感性分析
    print("\n=== 敏感性分析 ===")
    sensitivity_result = stress_tester.run_sensitivity_analysis(
        project_data, 
        'revenue', 
        [-0.5, -0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3, 0.5]
    )
    
    print(f"敏感性分析: {sensitivity_result['variable_name']}")
    print("弹性系数:")
    for metric, elasticity in sensitivity_result['elasticity'].items():
        print(f"- {metric}: 平均弹性 {elasticity['average']:.2f}")
