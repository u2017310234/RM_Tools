"""
企业风险预测器
提供风险预测、评估和解释功能
"""

import numpy as np
import pandas as pd
import torch
from typing import Dict, List, Tuple, Optional
import json
import logging
from datetime import datetime, timedelta
import joblib

from models.lstm_model import LSTMRiskModel, RiskModelTrainer
from data.data_processor import EnterpriseDataProcessor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnterpriseRiskPredictor:
    """企业风险预测器"""
    
    def __init__(self, 
                 model_path: Optional[str] = None,
                 processor_path: Optional[str] = None,
                 config_path: str = "config/model_config.json"):
        """
        初始化风险预测器
        
        Args:
            model_path: 训练好的模型路径
            processor_path: 数据处理器路径
            config_path: 配置文件路径
        """
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        self.risk_thresholds = self.config['prediction']['risk_thresholds']
        self.output_format = self.config['prediction']['output_format']
        
        self.trainer = None
        self.processor = None
        self.feature_names = []
        
        # 加载模型和处理器
        if model_path:
            self.load_model(model_path)
        
        if processor_path:
            self.load_processor(processor_path)
    
    def load_model(self, model_path: str):
        """加载训练好的模型"""
        self.trainer = RiskModelTrainer()
        self.trainer.load_model(model_path)
        logger.info(f"模型已从 {model_path} 加载")
    
    def load_processor(self, processor_path: str):
        """加载数据处理器"""
        self.processor = EnterpriseDataProcessor()
        self.processor.load_preprocessor(processor_path)
        self.feature_names = self.processor.get_feature_importance_names()
        logger.info(f"数据处理器已从 {processor_path} 加载")
    
    def predict_single_company(self, 
                              company_data: pd.DataFrame,
                              company_id: str) -> Dict:
        """
        预测单个企业的风险
        
        Args:
            company_data: 企业历史数据
            company_id: 企业ID
            
        Returns:
            预测结果字典
        """
        if self.trainer is None or self.processor is None:
            raise ValueError("请先加载模型和数据处理器")
        
        logger.info(f"开始预测企业 {company_id} 的风险")
        
        # 数据预处理
        try:
            # 添加必要的标识列
            company_data = company_data.copy()
            company_data['company_id'] = company_id
            if 'risk_label' not in company_data.columns:
                company_data['risk_label'] = 0  # 临时标签
            
            # 处理数据
            X, _, feature_names = self.processor.process_data(company_data)
            
            if len(X) == 0:
                return {
                    'company_id': company_id,
                    'error': '数据不足，无法生成预测序列',
                    'risk_score': None,
                    'risk_level': 'unknown',
                    'confidence': 0.0
                }
            
            # 预测
            risk_scores = self.trainer.predict(X)
            
            # 取最新时期的预测结果
            latest_risk_score = float(risk_scores[-1])
            
            # 计算风险等级
            risk_level = self._calculate_risk_level(latest_risk_score)
            
            # 计算置信度
            confidence = self._calculate_confidence(risk_scores)
            
            # 构建结果
            result = {
                'company_id': company_id,
                'prediction_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'risk_score': latest_risk_score,
                'risk_level': risk_level,
                'confidence': confidence,
                'historical_trend': risk_scores.tolist() if len(risk_scores) > 1 else [latest_risk_score]
            }
            
            # 添加特征重要性分析
            if self.output_format.get('feature_importance', False):
                feature_importance = self._calculate_feature_importance(X[-1:], latest_risk_score)
                result['feature_importance'] = feature_importance
            
            logger.info(f"企业 {company_id} 风险预测完成: 风险分数={latest_risk_score:.3f}, 风险等级={risk_level}")
            
            return result
            
        except Exception as e:
            logger.error(f"预测企业 {company_id} 时发生错误: {str(e)}")
            return {
                'company_id': company_id,
                'error': str(e),
                'risk_score': None,
                'risk_level': 'unknown',
                'confidence': 0.0
            }
    
    def predict_batch_companies(self, 
                               companies_data: Dict[str, pd.DataFrame]) -> List[Dict]:
        """
        批量预测多个企业的风险
        
        Args:
            companies_data: 企业数据字典 {company_id: dataframe}
            
        Returns:
            预测结果列表
        """
        logger.info(f"开始批量预测 {len(companies_data)} 家企业的风险")
        
        results = []
        
        for company_id, company_data in companies_data.items():
            result = self.predict_single_company(company_data, company_id)
            results.append(result)
        
        logger.info(f"批量预测完成，共处理 {len(results)} 家企业")
        
        return results
    
    def predict_future_risk(self, 
                           company_data: pd.DataFrame,
                           company_id: str,
                           periods: int = 3) -> Dict:
        """
        预测企业未来几个时期的风险趋势
        
        Args:
            company_data: 企业历史数据
            company_id: 企业ID
            periods: 预测期数
            
        Returns:
            未来风险预测结果
        """
        logger.info(f"开始预测企业 {company_id} 未来 {periods} 期的风险趋势")
        
        # 当前风险预测
        current_result = self.predict_single_company(company_data, company_id)
        
        if 'error' in current_result:
            return current_result
        
        # 简化的未来趋势预测（基于历史趋势和当前风险）
        historical_trend = current_result['historical_trend']
        current_risk = current_result['risk_score']
        
        # 计算历史趋势
        if len(historical_trend) > 1:
            trend_slope = np.mean(np.diff(historical_trend))
        else:
            trend_slope = 0
        
        # 预测未来风险
        future_risks = []
        for i in range(1, periods + 1):
            # 简单的线性趋势预测，加入随机性
            future_risk = current_risk + trend_slope * i
            # 添加一些随机波动
            future_risk += np.random.normal(0, 0.05)
            # 限制在合理范围内
            future_risk = np.clip(future_risk, 0, 1)
            future_risks.append(float(future_risk))
        
        result = {
            'company_id': company_id,
            'prediction_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'current_risk': current_risk,
            'current_risk_level': current_result['risk_level'],
            'future_periods': periods,
            'future_risks': future_risks,
            'future_risk_levels': [self._calculate_risk_level(risk) for risk in future_risks],
            'trend_direction': 'increasing' if trend_slope > 0.02 else 'decreasing' if trend_slope < -0.02 else 'stable',
            'confidence': current_result['confidence']
        }
        
        return result
    
    def _calculate_risk_level(self, risk_score: float) -> str:
        """根据风险分数计算风险等级"""
        if risk_score < self.risk_thresholds['low']:
            return 'low'
        elif risk_score < self.risk_thresholds['medium']:
            return 'medium'
        elif risk_score < self.risk_thresholds['high']:
            return 'high'
        else:
            return 'critical'
    
    def _calculate_confidence(self, risk_scores: np.ndarray) -> float:
        """计算预测置信度"""
        if len(risk_scores) < 2:
            return 0.7  # 默认置信度
        
        # 基于预测稳定性计算置信度
        volatility = np.std(risk_scores)
        
        # 波动性越小，置信度越高
        confidence = 1.0 - min(volatility * 2, 0.5)
        
        return float(np.clip(confidence, 0.3, 0.95))
    
    def _calculate_feature_importance(self, 
                                    X_sample: np.ndarray,
                                    risk_score: float) -> List[Dict]:
        """
        计算特征重要性（简化版本）
        
        Args:
            X_sample: 单个样本特征
            risk_score: 对应的风险分数
            
        Returns:
            特征重要性列表
        """
        if len(self.feature_names) == 0:
            return []
        
        # 获取最后一个时间步的特征值
        last_features = X_sample[0, -1, :]  # (feature_dim,)
        
        # 简单的特征重要性计算（基于特征值与风险分数的相关性）
        feature_importance = []
        
        for i, feature_name in enumerate(self.feature_names):
            if i < len(last_features):
                # 计算特征贡献度（简化方法）
                feature_value = float(last_features[i])
                
                # 基于特征值和风险分数计算重要性
                importance = abs(feature_value) * risk_score
                
                feature_importance.append({
                    'feature_name': feature_name,
                    'value': feature_value,
                    'importance': importance,
                    'contribution': importance / (sum(abs(last_features)) + 1e-8)
                })
        
        # 按重要性排序
        feature_importance.sort(key=lambda x: x['importance'], reverse=True)
        
        # 返回前N个重要特征
        top_n = self.config['explainability'].get('top_features', 10)
        
        return feature_importance[:top_n]
    
    def generate_risk_report(self, prediction_result: Dict) -> str:
        """
        生成风险分析报告
        
        Args:
            prediction_result: 预测结果
            
        Returns:
            文字报告
        """
        company_id = prediction_result.get('company_id', '未知企业')
        risk_score = prediction_result.get('risk_score', 0)
        risk_level = prediction_result.get('risk_level', 'unknown')
        confidence = prediction_result.get('confidence', 0)
        
        # 基础报告
        report = f"""
企业风险分析报告
================

企业ID: {company_id}
分析时间: {prediction_result.get('prediction_date', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}

风险评估结果:
- 风险分数: {risk_score:.3f} (0-1范围)
- 风险等级: {risk_level.upper()}
- 预测置信度: {confidence:.1%}

风险等级说明:
- LOW (低风险): 风险分数 < {self.risk_thresholds['low']}
- MEDIUM (中风险): {self.risk_thresholds['low']} ≤ 风险分数 < {self.risk_thresholds['medium']}
- HIGH (高风险): {self.risk_thresholds['medium']} ≤ 风险分数 < {self.risk_thresholds['high']}
- CRITICAL (极高风险): 风险分数 ≥ {self.risk_thresholds['high']}
"""
        
        # 风险趋势分析
        if 'historical_trend' in prediction_result:
            trend = prediction_result['historical_trend']
            if len(trend) > 1:
                recent_change = trend[-1] - trend[-2]
                if recent_change > 0.05:
                    trend_desc = "风险呈现上升趋势，需要密切关注"
                elif recent_change < -0.05:
                    trend_desc = "风险呈现下降趋势，情况有所改善"
                else:
                    trend_desc = "风险水平相对稳定"
                
                report += f"\n风险趋势分析:\n- {trend_desc}\n"
        
        # 特征重要性分析
        if 'feature_importance' in prediction_result:
            report += "\n关键风险因子分析:\n"
            for i, feature in enumerate(prediction_result['feature_importance'][:5]):
                report += f"- {feature['feature_name']}: 重要性={feature['importance']:.3f}, 贡献度={feature['contribution']:.1%}\n"
        
        # 风险建议
        report += f"\n风险管理建议:\n"
        
        if risk_level == 'low':
            report += "- 当前风险较低，建议保持现有管理策略\n- 定期监控关键指标变化\n"
        elif risk_level == 'medium':
            report += "- 风险水平适中，建议加强风险监控\n- 识别并改善关键风险指标\n- 制定风险应对预案\n"
        elif risk_level == 'high':
            report += "- 风险水平较高，需要立即采取风险缓解措施\n- 加强现金流管理\n- 优化供应链稳定性\n- 增强财务透明度\n"
        else:  # critical
            report += "- ⚠️ 风险水平极高，需要紧急风险管控！\n- 立即启动风险应急预案\n- 寻求专业风险管理咨询\n- 考虑业务结构调整\n"
        
        return report
    
    def get_risk_summary_statistics(self, results: List[Dict]) -> Dict:
        """
        获取风险预测结果的汇总统计
        
        Args:
            results: 预测结果列表
            
        Returns:
            汇总统计信息
        """
        valid_results = [r for r in results if 'error' not in r and r.get('risk_score') is not None]
        
        if not valid_results:
            return {'error': '没有有效的预测结果'}
        
        risk_scores = [r['risk_score'] for r in valid_results]
        risk_levels = [r['risk_level'] for r in valid_results]
        
        # 计算统计指标
        summary = {
            'total_companies': len(results),
            'valid_predictions': len(valid_results),
            'invalid_predictions': len(results) - len(valid_results),
            'risk_score_stats': {
                'mean': float(np.mean(risk_scores)),
                'median': float(np.median(risk_scores)),
                'std': float(np.std(risk_scores)),
                'min': float(np.min(risk_scores)),
                'max': float(np.max(risk_scores))
            },
            'risk_level_distribution': {
                level: risk_levels.count(level) for level in ['low', 'medium', 'high', 'critical']
            },
            'high_risk_companies': [
                r['company_id'] for r in valid_results 
                if r['risk_level'] in ['high', 'critical']
            ]
        }
        
        return summary

if __name__ == "__main__":
    # 测试风险预测器
    from data.data_collector import EnterpriseDataCollector
    
    # 生成测试数据
    collector = EnterpriseDataCollector()
    df = collector.generate_sample_data(num_companies=5, time_periods=24)
    
    # 创建预测器
    predictor = EnterpriseRiskPredictor()
    
    # 模拟已训练的模型和处理器
    processor = EnterpriseDataProcessor()
    X, y, feature_names = processor.process_data(df)
    
    # 简单测试（需要实际的训练模型）
    print("风险预测器测试完成")
