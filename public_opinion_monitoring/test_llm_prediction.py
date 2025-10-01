"""
LLM趋势预测功能测试
Test LLM Trend Prediction Functionality
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List

# 导入预测模块
from prediction.llm_trend_predictor import (
    LLMTrendPredictor, 
    TrendPrediction, 
    HistoricalData,
    TrendPredictionManager
)
from risk_assessment.risk_evaluator import EnhancedRiskEvaluator

class LLMPredictionTester:
    """LLM预测功能测试器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        logging.basicConfig(level=logging.INFO)
        
    def create_mock_historical_data(self, entity: str, days: int = 14) -> HistoricalData:
        """创建模拟历史数据"""
        import random
        import numpy as np
        
        # 生成日期序列
        dates = []
        risk_scores = []
        sentiment_scores = []
        article_counts = []
        
        base_date = datetime.now() - timedelta(days=days)
        base_risk = 0.5
        
        for i in range(days):
            current_date = base_date + timedelta(days=i)
            dates.append(current_date.strftime("%Y-%m-%d"))
            
            # 模拟有趋势的风险评分
            trend_factor = 0.02 * i  # 轻微上升趋势
            noise = (random.random() - 0.5) * 0.1  # 随机噪音
            risk_score = max(0.1, min(0.9, base_risk + trend_factor + noise))
            risk_scores.append(risk_score)
            
            # 模拟情感评分（与风险评分负相关）
            sentiment_score = -0.5 + (0.5 - risk_score) + (random.random() - 0.5) * 0.2
            sentiment_scores.append(sentiment_score)
            
            # 模拟文章数量
            article_count = random.randint(10, 50)
            article_counts.append(article_count)
        
        # 模拟关键事件
        key_events = [
            {
                "title": f"{entity}发布季度财报",
                "severity": 0.6,
                "timestamp": (datetime.now() - timedelta(days=7)).isoformat(),
                "type": "财务事件"
            },
            {
                "title": f"{entity}管理层变动",
                "severity": 0.4,
                "timestamp": (datetime.now() - timedelta(days=3)).isoformat(),
                "type": "运营事件"
            }
        ]
        
        return HistoricalData(
            dates=dates,
            risk_scores=risk_scores,
            sentiment_scores=sentiment_scores,
            article_counts=article_counts,
            key_events=key_events,
            entities_mentioned=[entity, "投资者", "市场"]
        )
    
    async def test_basic_prediction(self):
        """测试基础预测功能"""
        print("\n=== 测试基础LLM趋势预测 ===")
        
        # 配置预测器（使用模拟模式）
        config = {
            "model": "gpt-4",
            "openai_api_key": "test-key",  # 测试模式
            "prediction_days": 7,
            "cache_ttl_minutes": 30,
            "base_url": None
        }
        
        try:
            predictor = LLMTrendPredictor(config)
            
            # 创建测试数据
            test_entity = "腾讯控股"
            historical_data = self.create_mock_historical_data(test_entity, 14)
            
            print(f"为 {test_entity} 生成历史数据:")
            print(f"  - 日期范围: {historical_data.dates[0]} 到 {historical_data.dates[-1]}")
            print(f"  - 风险评分范围: {min(historical_data.risk_scores):.2f} - {max(historical_data.risk_scores):.2f}")
            print(f"  - 最新风险评分: {historical_data.risk_scores[-1]:.2f}")
            print(f"  - 关键事件数量: {len(historical_data.key_events)}")
            
            # 执行预测（由于没有真实的API Key，这里会使用降级预测）
            prediction = await predictor.predict_trend(test_entity, historical_data, 7)
            
            print(f"\n预测结果:")
            print(f"  - 实体: {prediction.entity}")
            print(f"  - 预测趋势: {prediction.risk_trend}")
            print(f"  - 置信度: {prediction.confidence_score:.2f}")
            print(f"  - 预测时间范围: {prediction.prediction_horizon} 天")
            print(f"  - 未来风险评分: {[round(s, 2) for s in prediction.predicted_risk_scores]}")
            print(f"  - 关键影响因素:")
            for factor in prediction.key_factors:
                print(f"    • {factor}")
            print(f"  - 预测理由: {prediction.reasoning}")
            print(f"  - 建议: {prediction.recommendation}")
            
            return True
            
        except Exception as e:
            print(f"基础预测测试失败: {e}")
            return False
    
    async def test_batch_prediction(self):
        """测试批量预测功能"""
        print("\n=== 测试批量LLM趋势预测 ===")
        
        config = {
            "model": "gpt-4",
            "openai_api_key": "test-key",
            "prediction_days": 7
        }
        
        try:
            predictor = LLMTrendPredictor(config)
            
            # 准备多个实体的数据
            entities = ["腾讯控股", "阿里巴巴", "比亚迪"]
            entities_data = {}
            
            for entity in entities:
                entities_data[entity] = self.create_mock_historical_data(entity, 10)
            
            print(f"准备批量预测 {len(entities)} 个实体...")
            
            # 执行批量预测
            predictions = await predictor.predict_multiple_entities(entities_data, 7)
            
            print(f"批量预测完成，结果:")
            for entity, prediction in predictions.items():
                print(f"  {entity}:")
                print(f"    趋势: {prediction.risk_trend}")
                print(f"    置信度: {prediction.confidence_score:.2f}")
                print(f"    平均预测风险: {sum(prediction.predicted_risk_scores)/len(prediction.predicted_risk_scores):.2f}")
            
            # 生成综合报告
            report = predictor.generate_trend_report(predictions)
            
            print(f"\n综合分析报告:")
            print(f"  总实体数量: {report['summary']['total_entities']}")
            print(f"  高置信度预测: {report['summary']['high_confidence_predictions']}")
            print(f"  风险上升实体: {report['summary']['rising_trend_count']}")
            print(f"  风险下降实体: {report['summary']['declining_trend_count']}")
            print(f"  风险稳定实体: {report['summary']['stable_trend_count']}")
            print(f"  整体评估: {report['overall_assessment']}")
            
            if report['recommendations']:
                print(f"  建议:")
                for rec in report['recommendations']:
                    print(f"    • {rec}")
            
            return True
            
        except Exception as e:
            print(f"批量预测测试失败: {e}")
            return False
    
    async def test_enhanced_risk_evaluator(self):
        """测试增强型风险评估器"""
        print("\n=== 测试增强型风险评估器集成 ===")
        
        try:
            # 使用测试配置创建评估器
            evaluator = EnhancedRiskEvaluator("config/llm_config.json")
            
            print(f"LLM功能是否可用: {evaluator.llm_predictor is not None}")
            print(f"配置状态: {evaluator.config.get('enable_llm_prediction', False)}")
            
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
            
            print(f"综合评估结果:")
            print(f"  实体: {result['entity']}")
            print(f"  传统评估风险等级: {result['traditional_assessment']['risk_level']}")
            print(f"  传统评估风险分数: {result['traditional_assessment']['overall_risk_score']:.2f}")
            
            if result['llm_prediction']:
                print(f"  AI预测趋势: {result['llm_prediction']['risk_trend']}")
                print(f"  AI预测置信度: {result['llm_prediction']['confidence_score']:.2f}")
            else:
                print(f"  AI预测: 未启用或数据不足")
            
            print(f"  综合洞察:")
            for insight in result['combined_insights']:
                print(f"    • {insight}")
            
            print(f"  增强建议:")
            for rec in result['recommendations']:
                print(f"    • {rec}")
            
            return True
            
        except Exception as e:
            print(f"增强型评估器测试失败: {e}")
            return False
    
    def test_configuration(self):
        """测试配置文件"""
        print("\n=== 测试配置文件 ===")
        
        try:
            with open("config/llm_config.json", 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            print("配置文件加载成功:")
            print(f"  LLM功能启用: {config.get('enable_llm_prediction', False)}")
            print(f"  模型: {config.get('llm_config', {}).get('model', 'N/A')}")
            print(f"  预测天数: {config.get('llm_config', {}).get('prediction_days', 'N/A')}")
            print(f"  缓存时间: {config.get('llm_config', {}).get('cache_ttl_minutes', 'N/A')} 分钟")
            print(f"  定时预测实体: {config.get('prediction_schedule', {}).get('entities', [])}")
            
            # 验证配置完整性
            required_keys = ['enable_llm_prediction', 'llm_config', 'prediction_schedule']
            missing_keys = [key for key in required_keys if key not in config]
            
            if missing_keys:
                print(f"  警告: 缺少配置项: {missing_keys}")
                return False
            else:
                print("  ✓ 配置文件完整")
                return True
                
        except Exception as e:
            print(f"配置文件测试失败: {e}")
            return False
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("开始LLM趋势预测功能测试...")
        
        test_results = []
        
        # 配置测试
        test_results.append(("配置文件测试", self.test_configuration()))
        
        # 基础预测测试
        test_results.append(("基础预测测试", await self.test_basic_prediction()))
        
        # 批量预测测试
        test_results.append(("批量预测测试", await self.test_batch_prediction()))
        
        # 集成测试
        test_results.append(("增强评估器测试", await self.test_enhanced_risk_evaluator()))
        
        # 总结结果
        print("\n" + "="*50)
        print("测试结果总结:")
        print("="*50)
        
        passed = 0
        total = len(test_results)
        
        for test_name, result in test_results:
            status = "✓ 通过" if result else "✗ 失败"
            print(f"{test_name}: {status}")
            if result:
                passed += 1
        
        print(f"\n总计: {passed}/{total} 测试通过")
        
        if passed == total:
            print("🎉 所有测试通过！LLM趋势预测功能集成成功！")
        else:
            print("⚠️  部分测试失败，请检查配置和依赖")
        
        return passed == total

# 主函数
async def main():
    """主测试函数"""
    tester = LLMPredictionTester()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())
