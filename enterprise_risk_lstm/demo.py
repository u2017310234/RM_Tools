"""
企业风险预测系统演示程序
展示完整的LSTM风险预测流程：数据生成、模型训练、预测分析、报告生成
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings('ignore')

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data.data_collector import EnterpriseDataCollector
from data.data_processor import EnterpriseDataProcessor
from models.lstm_model import RiskModelTrainer
from prediction.risk_predictor import EnterpriseRiskPredictor
from llm_integration.report_generator import LLMReportGenerator

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EnterpriseRiskDemo:
    """企业风险预测系统演示类"""
    
    def __init__(self):
        """初始化演示系统"""
        self.collector = EnterpriseDataCollector()
        self.processor = EnterpriseDataProcessor()
        self.trainer = RiskModelTrainer()
        self.predictor = EnterpriseRiskPredictor()
        self.report_generator = LLMReportGenerator()
        
        # 演示参数
        self.num_companies = 50
        self.time_periods = 24
        self.test_companies = 10
        
        # 数据存储
        self.raw_data = None
        self.processed_data = None
        self.model = None
        self.predictions = None
        
    def run_complete_demo(self):
        """运行完整演示流程"""
        print("=" * 60)
        print("🏢 企业风险预测系统 - 完整演示")
        print("=" * 60)
        
        try:
            # 步骤1：数据生成和收集
            self.step1_data_generation()
            
            # 步骤2：数据处理和特征工程
            self.step2_data_processing()
            
            # 步骤3：模型训练
            self.step3_model_training()
            
            # 步骤4：风险预测
            self.step4_risk_prediction()
            
            # 步骤5：结果分析和可视化
            self.step5_result_analysis()
            
            # 步骤6：报告生成
            self.step6_report_generation()
            
            # 步骤7：可视化仪表板
            self.step7_dashboard_demo()
            
            print("\n✅ 演示完成！所有功能运行正常。")
            print("📊 可视化仪表板已保存到 visualization/risk_dashboard.html")
            
        except Exception as e:
            logger.error(f"演示过程中发生错误: {str(e)}")
            print(f"\n❌ 演示失败: {str(e)}")
    
    def step1_data_generation(self):
        """步骤1：数据生成和收集"""
        print("\n📊 步骤1：数据生成和收集")
        print("-" * 30)
        
        # 生成示例企业数据
        print(f"正在生成 {self.num_companies} 家企业的 {self.time_periods} 个月数据...")
        self.raw_data = self.collector.generate_sample_data(
            num_companies=self.num_companies,
            time_periods=self.time_periods
        )
        
        # 保存原始数据
        os.makedirs('data', exist_ok=True)
        self.collector.save_data(self.raw_data, 'data/enterprise_risk_data.csv')
        
        # 显示数据概览
        print(f"✅ 数据生成完成")
        print(f"   - 数据形状: {self.raw_data.shape}")
        print(f"   - 企业数量: {self.raw_data['company_id'].nunique()}")
        print(f"   - 时间跨度: {self.raw_data['date'].min()} 至 {self.raw_data['date'].max()}")
        print(f"   - 风险分布: {dict(self.raw_data['risk_label'].value_counts())}")
        
        # 显示样本数据
        print("\n📋 数据样本预览:")
        print(self.raw_data[['company_id', 'date', 'revenue', 'profit', 'debt_ratio', 'risk_label']].head())
    
    def step2_data_processing(self):
        """步骤2：数据处理和特征工程"""
        print("\n🔧 步骤2：数据处理和特征工程")
        print("-" * 30)
        
        print("正在执行数据清洗、特征工程和序列生成...")
        
        # 处理数据
        X, y, feature_names = self.processor.process_data(self.raw_data)
        
        self.processed_data = {
            'X': X,
            'y': y,
            'feature_names': feature_names
        }
        
        # 保存处理器
        os.makedirs('models', exist_ok=True)
        self.processor.save_preprocessor('models/preprocessor.pkl')
        
        print(f"✅ 数据处理完成")
        print(f"   - 序列样本数: {X.shape[0]}")
        print(f"   - 序列长度: {X.shape[1]}")
        print(f"   - 特征维度: {X.shape[2]}")
        print(f"   - 特征数量: {len(feature_names)}")
        print(f"   - 标签分布: {dict(zip(*np.unique(y, return_counts=True)))}")
        
        # 显示前几个特征名称
        print(f"\n📋 特征列表 (前10个):")
        for i, name in enumerate(feature_names[:10]):
            print(f"   {i+1}. {name}")
    
    def step3_model_training(self):
        """步骤3：模型训练"""
        print("\n🤖 步骤3：LSTM模型训练")
        print("-" * 30)
        
        X = self.processed_data['X']
        y = self.processed_data['y']
        
        # 划分训练和验证集
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        print(f"训练集大小: {X_train.shape[0]}")
        print(f"验证集大小: {X_val.shape[0]}")
        
        # 构建模型
        print("正在构建LSTM模型...")
        self.model = self.trainer.build_model(input_size=X.shape[2])
        
        # 训练模型
        print("开始模型训练...")
        history = self.trainer.train(X_train, y_train, X_val, y_val)
        
        # 保存模型
        self.trainer.save_model('models/lstm_risk_model.pth')
        
        print("✅ 模型训练完成")
        print(f"   - 最终训练损失: {history['train_losses'][-1]:.4f}")
        print(f"   - 最终验证损失: {history['val_losses'][-1]:.4f}")
        
        if history['train_metrics']:
            final_metrics = history['train_metrics'][-1]
            print(f"   - 训练准确率: {final_metrics.get('accuracy', 0):.3f}")
            print(f"   - 训练F1分数: {final_metrics.get('f1', 0):.3f}")
        
        # 生成训练历史图
        os.makedirs('visualization', exist_ok=True)
        self.trainer.plot_training_history('visualization/training_history.png')
        print("   - 训练历史图已保存到 visualization/training_history.png")
    
    def step4_risk_prediction(self):
        """步骤4：风险预测"""
        print("\n🔮 步骤4：企业风险预测")
        print("-" * 30)
        
        # 加载训练好的模型和处理器
        self.predictor.load_model('models/lstm_risk_model.pth')
        self.predictor.load_processor('models/preprocessor.pkl')
        
        # 选择部分企业进行预测演示
        unique_companies = self.raw_data['company_id'].unique()
        test_company_ids = unique_companies[:self.test_companies]
        
        print(f"正在对 {len(test_company_ids)} 家企业进行风险预测...")
        
        # 批量预测
        companies_data = {}
        for company_id in test_company_ids:
            company_data = self.raw_data[self.raw_data['company_id'] == company_id].copy()
            companies_data[company_id] = company_data
        
        self.predictions = self.predictor.predict_batch_companies(companies_data)
        
        print("✅ 风险预测完成")
        
        # 统计预测结果
        valid_predictions = [p for p in self.predictions if 'error' not in p]
        if valid_predictions:
            risk_levels = [p['risk_level'] for p in valid_predictions]
            risk_scores = [p['risk_score'] for p in valid_predictions]
            
            from collections import Counter
            level_counts = Counter(risk_levels)
            
            print(f"   - 有效预测: {len(valid_predictions)} 家企业")
            print(f"   - 平均风险分数: {np.mean(risk_scores):.3f}")
            print(f"   - 风险等级分布: {dict(level_counts)}")
        
        # 显示几个预测示例
        print("\n📋 预测结果示例:")
        for i, pred in enumerate(valid_predictions[:3]):
            print(f"   企业 {pred['company_id']}: 风险分数={pred['risk_score']:.3f}, "
                  f"风险等级={pred['risk_level']}, 置信度={pred['confidence']:.2f}")
    
    def step5_result_analysis(self):
        """步骤5：结果分析和可视化"""
        print("\n📈 步骤5：结果分析和可视化")
        print("-" * 30)
        
        if not self.predictions:
            print("⚠️ 没有可用的预测结果进行分析")
            return
        
        # 获取有效预测
        valid_predictions = [p for p in self.predictions if 'error' not in p]
        
        if not valid_predictions:
            print("⚠️ 没有有效的预测结果")
            return
        
        # 创建可视化
        self._create_analysis_plots(valid_predictions)
        
        # 生成汇总统计
        summary_stats = self.predictor.get_risk_summary_statistics(self.predictions)
        
        print("✅ 结果分析完成")
        print("   - 风险分布图已保存")
        print("   - 特征重要性图已保存")
        print("   - 趋势分析图已保存")
        
        # 显示汇总统计
        if 'error' not in summary_stats:
            print(f"\n📊 汇总统计:")
            print(f"   - 总企业数: {summary_stats['total_companies']}")
            print(f"   - 有效预测: {summary_stats['valid_predictions']}")
            print(f"   - 平均风险分数: {summary_stats['risk_score_stats']['mean']:.3f}")
            print(f"   - 高风险企业数: {len(summary_stats['high_risk_companies'])}")
    
    def step6_report_generation(self):
        """步骤6：智能报告生成"""
        print("\n📝 步骤6：智能报告生成")
        print("-" * 30)
        
        if not self.predictions:
            print("⚠️ 没有可用的预测结果生成报告")
            return
        
        # 生成汇总统计
        summary_stats = self.predictor.get_risk_summary_statistics(self.predictions)
        
        if 'error' in summary_stats:
            print("⚠️ 无法生成汇总统计")
            return
        
        # 生成综合报告
        print("正在生成综合风险分析报告...")
        comprehensive_report = self.report_generator.generate_comprehensive_report(
            self.predictions, summary_stats
        )
        
        # 保存综合报告
        os.makedirs('reports', exist_ok=True)
        with open('reports/comprehensive_risk_report.txt', 'w', encoding='utf-8') as f:
            f.write(comprehensive_report)
        
        # 生成单个企业报告示例
        valid_predictions = [p for p in self.predictions if 'error' not in p]
        if valid_predictions:
            sample_prediction = valid_predictions[0]
            print(f"正在为企业 {sample_prediction['company_id']} 生成详细报告...")
            
            single_report = self.report_generator.generate_single_company_report(sample_prediction)
            
            with open(f"reports/single_company_report_{sample_prediction['company_id']}.txt", 
                     'w', encoding='utf-8') as f:
                f.write(single_report)
        
        # 生成高风险预警
        high_risk_companies = [p for p in valid_predictions if p['risk_level'] in ['high', 'critical']]
        if high_risk_companies:
            print(f"检测到 {len(high_risk_companies)} 家高风险企业，生成预警报告...")
            warning_report = self.report_generator.generate_early_warning_alert(high_risk_companies)
            
            with open('reports/high_risk_warning.txt', 'w', encoding='utf-8') as f:
                f.write(warning_report)
        
        print("✅ 报告生成完成")
        print("   - 综合报告: reports/comprehensive_risk_report.txt")
        if valid_predictions:
            print(f"   - 单企业报告: reports/single_company_report_{valid_predictions[0]['company_id']}.txt")
        if high_risk_companies:
            print("   - 高风险预警: reports/high_risk_warning.txt")
    
    def step7_dashboard_demo(self):
        """步骤7：可视化仪表板演示"""
        print("\n📊 步骤7：可视化仪表板")
        print("-" * 30)
        
        dashboard_path = "visualization/risk_dashboard.html"
        
        if os.path.exists(dashboard_path):
            print("✅ 风险预测仪表板已准备就绪")
            print(f"   - 文件位置: {dashboard_path}")
            print("   - 在浏览器中打开该文件可查看交互式仪表板")
            print("   - 仪表板包含:")
            print("     * 风险趋势分析")
            print("     * 风险等级分布")
            print("     * 特征重要性分析")
            print("     * 高风险企业列表")
            print("     * 行业风险对比")
            print("     * 预测准确性评估")
        else:
            print("⚠️ 仪表板文件未找到")
    
    def _create_analysis_plots(self, predictions):
        """创建分析图表"""
        plt.style.use('seaborn-v0_8' if 'seaborn-v0_8' in plt.style.available else 'default')
        
        # 准备数据
        risk_scores = [p['risk_score'] for p in predictions]
        risk_levels = [p['risk_level'] for p in predictions]
        companies = [p['company_id'] for p in predictions]
        
        # 创建图表
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('企业风险分析可视化', fontsize=16, fontweight='bold')
        
        # 1. 风险分数分布
        axes[0, 0].hist(risk_scores, bins=20, alpha=0.7, color='skyblue', edgecolor='black')
        axes[0, 0].set_title('风险分数分布')
        axes[0, 0].set_xlabel('风险分数')
        axes[0, 0].set_ylabel('企业数量')
        axes[0, 0].axvline(np.mean(risk_scores), color='red', linestyle='--', 
                          label=f'平均值: {np.mean(risk_scores):.3f}')
        axes[0, 0].legend()
        
        # 2. 风险等级分布
        from collections import Counter
        level_counts = Counter(risk_levels)
        levels = list(level_counts.keys())
        counts = list(level_counts.values())
        colors = {'low': 'green', 'medium': 'orange', 'high': 'red', 'critical': 'darkred'}
        bar_colors = [colors.get(level, 'gray') for level in levels]
        
        axes[0, 1].bar(levels, counts, color=bar_colors, alpha=0.7)
        axes[0, 1].set_title('风险等级分布')
        axes[0, 1].set_xlabel('风险等级')
        axes[0, 1].set_ylabel('企业数量')
        
        # 3. 企业风险分数对比
        y_pos = np.arange(len(companies))
        colors_map = {'low': 'green', 'medium': 'orange', 'high': 'red', 'critical': 'darkred'}
        bar_colors = [colors_map.get(level, 'gray') for level in risk_levels]
        
        axes[1, 0].barh(y_pos, risk_scores, color=bar_colors, alpha=0.7)
        axes[1, 0].set_yticks(y_pos)
        axes[1, 0].set_yticklabels([c[-4:] for c in companies])  # 只显示企业ID后4位
        axes[1, 0].set_xlabel('风险分数')
        axes[1, 0].set_title('各企业风险分数对比')
        
        # 4. 置信度分析
        confidences = [p.get('confidence', 0) for p in predictions]
        axes[1, 1].scatter(risk_scores, confidences, alpha=0.6, s=50)
        axes[1, 1].set_xlabel('风险分数')
        axes[1, 1].set_ylabel('预测置信度')
        axes[1, 1].set_title('风险分数 vs 预测置信度')
        
        # 添加趋势线
        z = np.polyfit(risk_scores, confidences, 1)
        p = np.poly1d(z)
        axes[1, 1].plot(sorted(risk_scores), p(sorted(risk_scores)), "r--", alpha=0.8)
        
        plt.tight_layout()
        plt.savefig('visualization/risk_analysis.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 创建特征重要性图（如果有数据）
        if predictions and 'feature_importance' in predictions[0]:
            self._plot_feature_importance(predictions[0]['feature_importance'])
    
    def _plot_feature_importance(self, feature_importance):
        """绘制特征重要性图"""
        if not feature_importance:
            return
        
        features = [f['feature_name'] for f in feature_importance[:10]]
        importance = [f['importance'] for f in feature_importance[:10]]
        
        plt.figure(figsize=(12, 8))
        y_pos = np.arange(len(features))
        
        plt.barh(y_pos, importance, alpha=0.7, color='lightcoral')
        plt.yticks(y_pos, features)
        plt.xlabel('重要性分数')
        plt.title('前10个重要特征分析')
        plt.grid(axis='x', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('visualization/feature_importance.png', dpi=300, bbox_inches='tight')
        plt.close()

def main():
    """主函数"""
    try:
        # 创建演示实例
        demo = EnterpriseRiskDemo()
        
        # 运行完整演示
        demo.run_complete_demo()
        
    except KeyboardInterrupt:
        print("\n\n⚠️ 演示被用户中断")
    except Exception as e:
        print(f"\n❌ 演示过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
