"""
数据与模型中心模块
集成外部数据源和模型透明度功能
"""

import requests
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
import pandas as pd
import logging

class DataSourceConnector:
    """
    数据源连接器 - 集成主流金融数据库API
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        初始化数据源连接器
        
        :param config: 数据源配置信息
        """
        self.config = config or {}
        self.supported_sources = [
            'wind', 'bloomberg', 'qichacha', 'qixin', 'tianyancha'
        ]
        self.data_cache = {}
        self.logger = logging.getLogger(__name__)
        
    def connect_wind(self, api_key: str, endpoint: str):
        """连接Wind数据库"""
        self.config['wind'] = {
            'api_key': api_key,
            'endpoint': endpoint,
            'connected': True
        }
        
    def connect_bloomberg(self, api_key: str, endpoint: str):
        """连接Bloomberg数据库"""
        self.config['bloomberg'] = {
            'api_key': api_key,
            'endpoint': endpoint,
            'connected': True
        }
        
    def connect_qichacha(self, api_key: str, endpoint: str):
        """连接企查查数据库"""
        self.config['qichacha'] = {
            'api_key': api_key,
            'endpoint': endpoint,
            'connected': True
        }
        
    def fetch_company_data(self, company_name: str, data_types: List[str] = None) -> Dict[str, Any]:
        """
        一键拉取公司相关数据
        
        :param company_name: 公司名称
        :param data_types: 需要获取的数据类型列表
        :return: 整合后的公司数据
        """
        if data_types is None:
            data_types = ['financial', 'shareholders', 'litigation', 'basic_info']
            
        print(f"正在拉取 '{company_name}' 的相关数据...")
        
        company_data = {
            'company_name': company_name,
            'fetch_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'data_sources': [],
            'data': {}
        }
        
        # 基本信息
        if 'basic_info' in data_types:
            basic_info = self._fetch_basic_info(company_name)
            company_data['data']['basic_info'] = basic_info
            company_data['data_sources'].append('企查查-基本信息')
            
        # 财务数据
        if 'financial' in data_types:
            financial_data = self._fetch_financial_data(company_name)
            company_data['data']['financial'] = financial_data
            company_data['data_sources'].append('Wind-财务数据')
            
        # 股东信息
        if 'shareholders' in data_types:
            shareholders = self._fetch_shareholders_data(company_name)
            company_data['data']['shareholders'] = shareholders
            company_data['data_sources'].append('企查查-股东信息')
            
        # 诉讼信息
        if 'litigation' in data_types:
            litigation = self._fetch_litigation_data(company_name)
            company_data['data']['litigation'] = litigation
            company_data['data_sources'].append('启信宝-诉讼信息')
            
        print(f"数据拉取完成，共获取 {len(company_data['data'])} 类数据")
        
        # 缓存数据
        self.data_cache[company_name] = company_data
        
        return company_data
    
    def _fetch_basic_info(self, company_name: str) -> Dict[str, Any]:
        """获取公司基本信息"""
        # 模拟API调用
        return {
            'registered_name': company_name,
            'unified_social_credit_code': '91110000000000000X',
            'legal_representative': '张三',
            'registered_capital': '1000万人民币',
            'establishment_date': '2020-01-01',
            'business_status': '存续',
            'company_type': '有限责任公司',
            'industry': '软件和信息技术服务业',
            'data_source': '企查查',
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def _fetch_financial_data(self, company_name: str) -> Dict[str, Any]:
        """获取财务数据"""
        # 模拟Wind API调用
        return {
            'revenue_2023': 50000000,  # 营业收入
            'profit_2023': 8000000,   # 净利润
            'assets_2023': 80000000,  # 总资产
            'liabilities_2023': 30000000,  # 总负债
            'cash_flow_2023': 12000000,  # 经营活动现金流
            'roe_2023': 0.15,  # 净资产收益率
            'debt_ratio_2023': 0.375,  # 资产负债率
            'data_source': 'Wind',
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def _fetch_shareholders_data(self, company_name: str) -> List[Dict[str, Any]]:
        """获取股东信息"""
        # 模拟企查查API调用
        return [
            {
                'shareholder_name': '李四',
                'shareholder_type': '自然人',
                'shareholding_ratio': 60.0,
                'investment_amount': '600万人民币'
            },
            {
                'shareholder_name': '某某投资有限公司',
                'shareholder_type': '企业法人',
                'shareholding_ratio': 40.0,
                'investment_amount': '400万人民币'
            }
        ]
    
    def _fetch_litigation_data(self, company_name: str) -> List[Dict[str, Any]]:
        """获取诉讼信息"""
        # 模拟启信宝API调用
        return [
            {
                'case_number': '(2023)京01民初123号',
                'case_type': '合同纠纷',
                'plaintiff': company_name,
                'defendant': '某某公司',
                'case_status': '已结案',
                'judgment_date': '2023-06-15',
                'amount_involved': 500000
            }
        ]
    
    def validate_data_quality(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        数据质量检查
        
        :param data: 待检查的数据
        :return: 数据质量报告
        """
        quality_report = {
            'overall_score': 0,
            'completeness': 0,
            'consistency': 0,
            'timeliness': 0,
            'issues': []
        }
        
        # 检查数据完整性
        required_fields = ['basic_info', 'financial']
        missing_fields = [field for field in required_fields if field not in data.get('data', {})]
        
        if missing_fields:
            quality_report['issues'].append(f"缺失关键数据: {', '.join(missing_fields)}")
            quality_report['completeness'] = 60
        else:
            quality_report['completeness'] = 100
            
        # 检查数据一致性
        if 'financial' in data.get('data', {}):
            financial = data['data']['financial']
            if financial.get('debt_ratio_2023', 0) > 1:
                quality_report['issues'].append("资产负债率异常(>100%)")
                quality_report['consistency'] = 70
            else:
                quality_report['consistency'] = 95
                
        # 检查数据时效性
        fetch_time = datetime.strptime(data.get('fetch_time', ''), '%Y-%m-%d %H:%M:%S')
        time_diff = (datetime.now() - fetch_time).days
        
        if time_diff > 30:
            quality_report['issues'].append(f"数据已过期({time_diff}天)")
            quality_report['timeliness'] = 50
        else:
            quality_report['timeliness'] = 100
            
        # 计算总体评分
        quality_report['overall_score'] = (
            quality_report['completeness'] * 0.4 +
            quality_report['consistency'] * 0.3 +
            quality_report['timeliness'] * 0.3
        )
        
        return quality_report


class ModelTransparency:
    """
    模型透明度与解释器
    提供模型可解释性功能
    """
    
    def __init__(self):
        """初始化模型透明度组件"""
        self.model_registry = {}
        self.calculation_history = {}
        
    def register_model(self, model_name: str, model_config: Dict[str, Any]):
        """
        注册模型配置
        
        :param model_name: 模型名称
        :param model_config: 模型配置信息
        """
        self.model_registry[model_name] = {
            'config': model_config,
            'version': model_config.get('version', '1.0'),
            'created_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'description': model_config.get('description', ''),
            'parameters': model_config.get('parameters', {}),
            'weights': model_config.get('weights', {}),
            'formula': model_config.get('formula', '')
        }
        
    def explain_calculation(self, model_name: str, input_data: Dict[str, Any], 
                          result: float) -> Dict[str, Any]:
        """
        解释计算过程
        
        :param model_name: 模型名称
        :param input_data: 输入数据
        :param result: 计算结果
        :return: 详细的计算解释
        """
        if model_name not in self.model_registry:
            raise ValueError(f"模型 '{model_name}' 未注册")
            
        model_info = self.model_registry[model_name]
        
        explanation = {
            'model_name': model_name,
            'model_version': model_info['version'],
            'calculation_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'final_result': result,
            'input_data': input_data,
            'calculation_steps': [],
            'parameter_details': model_info['parameters'],
            'weights_used': model_info['weights'],
            'formula': model_info['formula']
        }
        
        # 详细计算步骤
        if model_name == 'risk_assessment':
            explanation['calculation_steps'] = self._explain_risk_calculation(
                input_data, model_info, result
            )
        elif model_name == 'compliance_score':
            explanation['calculation_steps'] = self._explain_compliance_calculation(
                input_data, model_info, result
            )
            
        # 保存计算历史
        calc_id = f"{model_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.calculation_history[calc_id] = explanation
        
        return explanation
    
    def _explain_risk_calculation(self, input_data: Dict[str, Any], 
                                model_info: Dict[str, Any], result: float) -> List[Dict[str, Any]]:
        """解释风险评估计算过程"""
        steps = []
        
        # 步骤1: 各维度风险评分
        weights = model_info['weights']
        
        market_risk = input_data.get('market_risk', 5.0)
        credit_risk = input_data.get('credit_risk', 5.0)
        operational_risk = input_data.get('operational_risk', 5.0)
        liquidity_risk = input_data.get('liquidity_risk', 5.0)
        
        steps.append({
            'step': 1,
            'description': '各维度风险评分',
            'details': {
                '市场风险': market_risk,
                '信用风险': credit_risk,
                '运营风险': operational_risk,
                '流动性风险': liquidity_risk
            }
        })
        
        # 步骤2: 权重应用
        weighted_scores = {
            '市场风险': market_risk * weights.get('market_risk', 0.3),
            '信用风险': credit_risk * weights.get('credit_risk', 0.3),
            '运营风险': operational_risk * weights.get('operational_risk', 0.2),
            '流动性风险': liquidity_risk * weights.get('liquidity_risk', 0.2)
        }
        
        steps.append({
            'step': 2,
            'description': '权重调整后评分',
            'details': weighted_scores,
            'weights': weights
        })
        
        # 步骤3: 综合评分计算
        total_score = sum(weighted_scores.values())
        
        steps.append({
            'step': 3,
            'description': '综合风险评分计算',
            'calculation': f"{weighted_scores['市场风险']:.2f} + {weighted_scores['信用风险']:.2f} + {weighted_scores['运营风险']:.2f} + {weighted_scores['流动性风险']:.2f} = {total_score:.2f}",
            'result': total_score
        })
        
        return steps
    
    def _explain_compliance_calculation(self, input_data: Dict[str, Any], 
                                      model_info: Dict[str, Any], result: float) -> List[Dict[str, Any]]:
        """解释合规评分计算过程"""
        steps = []
        
        # 模拟合规计算步骤
        total_checks = input_data.get('total_checks', 16)
        passed_checks = input_data.get('passed_checks', 14)
        
        steps.append({
            'step': 1,
            'description': '合规检查统计',
            'details': {
                '总检查项': total_checks,
                '通过项': passed_checks,
                '未通过项': total_checks - passed_checks
            }
        })
        
        compliance_score = (passed_checks / total_checks) * 100
        
        steps.append({
            'step': 2,
            'description': '合规评分计算',
            'calculation': f"({passed_checks} / {total_checks}) × 100 = {compliance_score:.1f}%",
            'result': compliance_score
        })
        
        return steps
    
    def get_model_versions(self, model_name: str) -> List[Dict[str, Any]]:
        """获取模型版本历史"""
        # 简化实现，实际应该从数据库查询
        if model_name not in self.model_registry:
            return []
            
        return [
            {
                'version': '1.0',
                'release_date': '2024-01-01',
                'changes': '初始版本',
                'performance': {'accuracy': 85.2, 'precision': 82.1}
            },
            {
                'version': '1.1',
                'release_date': '2024-06-01',
                'changes': '优化权重配置',
                'performance': {'accuracy': 87.5, 'precision': 84.3}
            }
        ]
    
    def compare_model_performance(self, model_name: str, versions: List[str]) -> Dict[str, Any]:
        """比较不同版本模型性能"""
        comparison = {
            'model_name': model_name,
            'versions_compared': versions,
            'metrics': {},
            'recommendations': []
        }
        
        # 模拟性能对比数据
        for version in versions:
            comparison['metrics'][version] = {
                'accuracy': 85.2 + float(version.replace('1.', '')) * 2,
                'precision': 82.1 + float(version.replace('1.', '')) * 2,
                'recall': 80.5 + float(version.replace('1.', '')) * 1.5
            }
            
        comparison['recommendations'] = [
            f"建议使用版本 {max(versions)}，具有最高的准确率",
            "定期评估模型性能并进行优化"
        ]
        
        return comparison


# 示例用法
if __name__ == '__main__':
    # 数据源连接器演示
    print("=== 数据源连接器演示 ===")
    connector = DataSourceConnector()
    
    # 配置数据源
    connector.connect_wind('test_api_key', 'https://api.wind.com')
    connector.connect_qichacha('test_api_key', 'https://api.qichacha.com')
    
    # 拉取公司数据
    company_data = connector.fetch_company_data('测试科技有限公司')
    
    # 数据质量检查
    quality_report = connector.validate_data_quality(company_data)
    print(f"\n数据质量评分: {quality_report['overall_score']:.1f}/100")
    if quality_report['issues']:
        print(f"发现问题: {quality_report['issues']}")
    
    print("\n=== 模型透明度演示 ===")
    
    # 模型透明度演示
    transparency = ModelTransparency()
    
    # 注册风险评估模型
    risk_model_config = {
        'version': '1.1',
        'description': '多维度风险评估模型',
        'parameters': {
            'max_score': 10,
            'min_score': 1,
            'dimensions': 4
        },
        'weights': {
            'market_risk': 0.3,
            'credit_risk': 0.3,
            'operational_risk': 0.2,
            'liquidity_risk': 0.2
        },
        'formula': '加权平均: Σ(维度得分 × 权重)'
    }
    
    transparency.register_model('risk_assessment', risk_model_config)
    
    # 解释计算过程
    input_data = {
        'market_risk': 6.0,
        'credit_risk': 5.0,
        'operational_risk': 4.0,
        'liquidity_risk': 7.0
    }
    
    result = 5.5  # 模拟计算结果
    
    explanation = transparency.explain_calculation('risk_assessment', input_data, result)
    
    print(f"\n模型: {explanation['model_name']} v{explanation['model_version']}")
    print(f"最终结果: {explanation['final_result']}")
    print("\n计算步骤:")
    
    for step in explanation['calculation_steps']:
        print(f"步骤 {step['step']}: {step['description']}")
        if 'details' in step:
            for key, value in step['details'].items():
                print(f"  {key}: {value}")
        if 'calculation' in step:
            print(f"  计算: {step['calculation']}")
        print()
