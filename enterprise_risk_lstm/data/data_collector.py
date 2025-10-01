"""
企业风险数据收集器
负责从多个数据源收集企业财务、行为和交易数据
"""

import pandas as pd
import numpy as np
import json
import requests
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnterpriseDataCollector:
    """企业数据收集器"""
    
    def __init__(self, config_path: str = "config/model_config.json"):
        """初始化数据收集器"""
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        self.feature_categories = self.config['data']['features']
        
    def generate_sample_data(self, 
                           num_companies: int = 100, 
                           time_periods: int = 24) -> pd.DataFrame:
        """
        生成示例企业数据
        
        Args:
            num_companies: 企业数量
            time_periods: 时间期数（月份）
            
        Returns:
            包含所有企业时序数据的DataFrame
        """
        logger.info(f"生成 {num_companies} 家企业 {time_periods} 个时期的示例数据")
        
        all_data = []
        
        for company_id in range(num_companies):
            company_data = self._generate_company_data(company_id, time_periods)
            all_data.append(company_data)
        
        # 合并所有企业数据
        df = pd.concat(all_data, ignore_index=True)
        logger.info(f"生成数据完成，数据形状: {df.shape}")
        
        return df
    
    def _generate_company_data(self, company_id: int, time_periods: int) -> pd.DataFrame:
        """生成单个企业的时序数据"""
        
        # 生成时间序列
        dates = pd.date_range(
            start=datetime.now() - timedelta(days=30*time_periods),
            periods=time_periods,
            freq='M'
        )
        
        data = []
        
        # 设置企业基本风险水平
        base_risk = np.random.choice([0, 1], p=[0.7, 0.3])  # 70%正常，30%风险
        risk_trend = np.random.normal(0, 0.1, time_periods)  # 风险趋势
        
        for i, date in enumerate(dates):
            row_data = {
                'company_id': f'COMP_{company_id:04d}',
                'date': date,
                'period': i
            }
            
            # 生成财务指标
            financial_data = self._generate_financial_features(i, base_risk, risk_trend[i])
            row_data.update(financial_data)
            
            # 生成行为数据
            behavioral_data = self._generate_behavioral_features(i, base_risk, risk_trend[i])
            row_data.update(behavioral_data)
            
            # 生成供应链数据
            supply_chain_data = self._generate_supply_chain_features(i, base_risk, risk_trend[i])
            row_data.update(supply_chain_data)
            
            # 生成宏观指标
            macro_data = self._generate_macro_features(i)
            row_data.update(macro_data)
            
            # 计算风险标签
            current_risk = self._calculate_risk_label(row_data, base_risk, risk_trend[i])
            row_data['risk_label'] = current_risk
            
            data.append(row_data)
        
        return pd.DataFrame(data)
    
    def _generate_financial_features(self, period: int, base_risk: int, risk_trend: float) -> Dict:
        """生成财务特征"""
        
        # 基础财务指标
        base_revenue = 1000000 * (1 + np.random.normal(0.05, 0.1))
        
        # 风险影响财务指标
        risk_factor = 1.0
        if base_risk == 1:
            risk_factor = 1 - abs(risk_trend) * 0.5
        
        financial_features = {}
        
        for feature in self.feature_categories['financial']:
            if feature == 'revenue':
                value = base_revenue * (1 + period * 0.02) * risk_factor
            elif feature == 'profit':
                value = base_revenue * 0.1 * risk_factor * np.random.uniform(0.5, 1.5)
            elif feature == 'cash_flow':
                value = base_revenue * 0.15 * risk_factor * np.random.uniform(0.8, 1.2)
            elif feature == 'debt_ratio':
                value = 0.3 + (1 - risk_factor) * 0.4 + np.random.normal(0, 0.1)
                value = np.clip(value, 0, 1)
            elif feature == 'current_ratio':
                value = 2.0 * risk_factor + np.random.normal(0, 0.3)
                value = max(0.5, value)
            elif feature == 'quick_ratio':
                value = 1.5 * risk_factor + np.random.normal(0, 0.2)
                value = max(0.3, value)
            elif feature == 'roe':
                value = 0.15 * risk_factor + np.random.normal(0, 0.05)
            elif feature == 'roa':
                value = 0.08 * risk_factor + np.random.normal(0, 0.03)
            else:
                value = np.random.normal(1, 0.2) * risk_factor
            
            financial_features[feature] = value
        
        return financial_features
    
    def _generate_behavioral_features(self, period: int, base_risk: int, risk_trend: float) -> Dict:
        """生成行为特征"""
        
        risk_factor = 1.0
        if base_risk == 1:
            risk_factor = 1 + abs(risk_trend) * 0.3
        
        behavioral_features = {}
        
        for feature in self.feature_categories['behavioral']:
            if feature == 'purchase_volume':
                value = 10000 * (1 + period * 0.01) * np.random.uniform(0.8, 1.2)
            elif feature == 'sales_volume':
                value = 12000 * (1 + period * 0.01) * np.random.uniform(0.8, 1.2)
            elif feature == 'return_rate':
                value = 0.05 * risk_factor + np.random.normal(0, 0.02)
                value = np.clip(value, 0, 0.3)
            elif feature == 'abnormal_transactions':
                value = int(5 * risk_factor + np.random.poisson(2))
            elif feature == 'payment_delay_rate':
                value = 0.1 * risk_factor + np.random.normal(0, 0.03)
                value = np.clip(value, 0, 0.5)
            else:
                value = np.random.normal(0.5, 0.1) * risk_factor
            
            behavioral_features[feature] = value
        
        return behavioral_features
    
    def _generate_supply_chain_features(self, period: int, base_risk: int, risk_trend: float) -> Dict:
        """生成供应链特征"""
        
        risk_factor = 1.0
        if base_risk == 1:
            risk_factor = 1 - abs(risk_trend) * 0.2
        
        supply_chain_features = {}
        
        for feature in self.feature_categories['supply_chain']:
            if feature == 'upstream_partners_count':
                value = int(50 * risk_factor + np.random.poisson(10))
            elif feature == 'downstream_partners_count':
                value = int(80 * risk_factor + np.random.poisson(15))
            elif feature == 'avg_transaction_amount':
                value = 50000 * risk_factor * np.random.uniform(0.8, 1.2)
            elif feature == 'payment_cycle_days':
                value = 30 + (1 - risk_factor) * 20 + np.random.normal(0, 5)
                value = max(15, value)
            elif feature == 'supply_chain_stability':
                value = 0.8 * risk_factor + np.random.normal(0, 0.1)
                value = np.clip(value, 0, 1)
            else:
                value = np.random.normal(100, 20) * risk_factor
            
            supply_chain_features[feature] = value
        
        return supply_chain_features
    
    def _generate_macro_features(self, period: int) -> Dict:
        """生成宏观经济特征"""
        
        macro_features = {}
        
        for feature in self.feature_categories['macro']:
            if feature == 'industry_growth_rate':
                value = 0.05 + np.sin(period * 0.1) * 0.02 + np.random.normal(0, 0.01)
            elif feature == 'gdp_growth':
                value = 0.03 + np.random.normal(0, 0.005)
            elif feature == 'inflation_rate':
                value = 0.02 + np.random.normal(0, 0.003)
            elif feature == 'interest_rate':
                value = 0.04 + np.random.normal(0, 0.002)
            elif feature == 'industry_avg_profit_margin':
                value = 0.12 + np.random.normal(0, 0.01)
            else:
                value = np.random.normal(0, 1)
            
            macro_features[feature] = value
        
        return macro_features
    
    def _calculate_risk_label(self, data: Dict, base_risk: int, risk_trend: float) -> int:
        """基于特征计算风险标签"""
        
        # 简化的风险计算逻辑
        risk_score = 0
        
        # 财务风险因素
        if data['debt_ratio'] > 0.6:
            risk_score += 0.3
        if data['current_ratio'] < 1.5:
            risk_score += 0.2
        if data['roe'] < 0.05:
            risk_score += 0.2
        
        # 行为风险因素
        if data['return_rate'] > 0.1:
            risk_score += 0.15
        if data['payment_delay_rate'] > 0.2:
            risk_score += 0.15
        
        # 加入基础风险和趋势
        risk_score += base_risk * 0.3 + abs(risk_trend) * 0.2
        
        return 1 if risk_score > 0.5 else 0
    
    def save_data(self, df: pd.DataFrame, filepath: str):
        """保存数据到文件"""
        df.to_csv(filepath, index=False)
        logger.info(f"数据已保存到 {filepath}")
    
    def load_data(self, filepath: str) -> pd.DataFrame:
        """从文件加载数据"""
        df = pd.read_csv(filepath)
        df['date'] = pd.to_datetime(df['date'])
        logger.info(f"从 {filepath} 加载数据，数据形状: {df.shape}")
        return df

if __name__ == "__main__":
    # 测试数据收集器
    collector = EnterpriseDataCollector()
    
    # 生成示例数据
    df = collector.generate_sample_data(num_companies=50, time_periods=24)
    
    # 保存数据
    collector.save_data(df, "data/enterprise_risk_data.csv")
    
    # 显示数据统计
    print("\n数据概览:")
    print(df.head())
    print(f"\n数据形状: {df.shape}")
    print(f"\n风险分布:")
    print(df['risk_label'].value_counts())
    print(f"\n特征列表:")
    print(df.columns.tolist())
