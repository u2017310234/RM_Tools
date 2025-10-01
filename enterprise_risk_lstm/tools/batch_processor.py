"""
批处理工具
提供命令行界面，方便用户批量处理数据和执行预测任务
"""

import argparse
import os
import sys
import pandas as pd
import json
from pathlib import Path
from datetime import datetime
import logging

# 添加项目路径
current_dir = Path(__file__).parent.parent
sys.path.append(str(current_dir))

from data.data_collector import EnterpriseDataCollector
from data.data_processor import EnterpriseDataProcessor
from models.lstm_model import RiskModelTrainer
from prediction.risk_predictor import EnterpriseRiskPredictor
from llm_integration.report_generator import LLMReportGenerator
from utils.data_manager import EnterpriseDataManager

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BatchProcessor:
    """批处理工具类"""
    
    def __init__(self):
        """初始化批处理器"""
        self.data_manager = EnterpriseDataManager()
        self.predictor = EnterpriseRiskPredictor()
        self.report_generator = LLMReportGenerator()
        
    def generate_sample_data(self, num_companies: int = 50, time_periods: int = 24, output_file: str = None):
        """生成样本数据"""
        print(f"📊 生成样本数据：{num_companies}家企业，{time_periods}个时期")
        
        collector = EnterpriseDataCollector()
        df = collector.generate_sample_data(num_companies, time_periods)
        
        if output_file:
            output_path = Path(output_file)
            df.to_csv(output_path, index=False, encoding='utf-8-sig')
            print(f"✅ 样本数据已保存到：{output_path}")
        else:
            print(f"✅ 生成数据形状：{df.shape}")
            
        return df
    
    def train_model(self, data_file: str = None, num_companies: int = 50, 
                   time_periods: int = 24, epochs: int = 20):
        """训练模型"""
        print("🤖 开始训练LSTM风险预测模型")
        
        # 准备训练数据
        if data_file and Path(data_file).exists():
            print(f"📁 从文件加载数据：{data_file}")
            df = self.data_manager.import_data(data_file)
        else:
            print(f"📊 生成训练数据：{num_companies}家企业，{time_periods}个时期")
            collector = EnterpriseDataCollector()
            df = collector.generate_sample_data(num_companies, time_periods)
        
        # 数据处理
        print("🔧 处理训练数据...")
        processor = EnterpriseDataProcessor()
        X, y, feature_names = processor.process_data(df)
        
        print(f"   - 序列样本数：{X.shape[0]}")
        print(f"   - 特征维度：{X.shape[2]}")
        
        # 模型训练
        print("🏋️ 开始模型训练...")
        trainer = RiskModelTrainer()
        model = trainer.build_model(input_size=X.shape[2])
        
        from sklearn.model_selection import train_test_split
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        history = trainer.train(X_train, y_train, X_val, y_val, epochs=epochs)
        
        # 保存模型
        os.makedirs("models/saved", exist_ok=True)
        trainer.save_model("models/saved/lstm_risk_model.pth")
        processor.save_preprocessor("models/saved/preprocessor.pkl")
        
        print("✅ 模型训练完成")
        print(f"   - 最终训练损失：{history['train_losses'][-1]:.4f}")
        print(f"   - 最终验证损失：{history['val_losses'][-1]:.4f}")
        
    def predict_batch(self, data_file: str, output_file: str = None):
        """批量预测"""
        print(f"🔮 批量风险预测：{data_file}")
        
        # 检查模型是否存在
        model_path = Path("models/saved/lstm_risk_model.pth")
        processor_path = Path("models/saved/preprocessor.pkl")
        
        if not model_path.exists() or not processor_path.exists():
            print("❌ 未找到训练好的模型，请先运行训练命令")
            return
        
        # 加载模型
        self.predictor.load_model(str(model_path))
        self.predictor.load_processor(str(processor_path))
        
        # 加载数据
        if not Path(data_file).exists():
            print(f"❌ 数据文件不存在：{data_file}")
            return
        
        df = self.data_manager.import_data(data_file)
        
        # 按企业分组预测
        companies = df['company_id'].unique()
        print(f"   - 发现企业数量：{len(companies)}")
        
        companies_data = {}
        for company_id in companies:
            company_data = df[df['company_id'] == company_id].copy()
            companies_data[company_id] = company_data
        
        # 执行预测
        results = self.predictor.predict_batch_companies(companies_data)
        
        # 生成汇总统计
        summary = self.predictor.get_risk_summary_statistics(results)
        
        # 保存结果
        if output_file:
            output_path = Path(output_file)
            
            # 保存详细结果
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump({
                    "predictions": results,
                    "summary": summary,
                    "generated_at": datetime.now().isoformat()
                }, f, indent=2, ensure_ascii=False)
            
            print(f"✅ 预测结果已保存到：{output_path}")
        
        # 显示汇总信息
        if 'error' not in summary:
            print(f"\n📊 预测汇总：")
            print(f"   - 总企业数：{summary['total_companies']}")
            print(f"   - 有效预测：{summary['valid_predictions']}")
            print(f"   - 平均风险分数：{summary['risk_score_stats']['mean']:.3f}")
            print(f"   - 高风险企业：{len(summary['high_risk_companies'])}")
            
            # 显示风险等级分布
            print(f"   - 风险分布：")
            for level, count in summary['risk_level_distribution'].items():
                print(f"     * {level}: {count}家企业")
        
        return results
    
    def generate_reports(self, prediction_file: str, output_dir: str = "reports"):
        """生成分析报告"""
        print(f"📝 生成分析报告：{prediction_file}")
        
        if not Path(prediction_file).exists():
            print(f"❌ 预测结果文件不存在：{prediction_file}")
            return
        
        # 加载预测结果
        with open(prediction_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        predictions = data.get('predictions', [])
        summary = data.get('summary', {})
        
        if not predictions:
            print("❌ 预测结果为空")
            return
        
        # 创建输出目录
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # 生成综合报告
        if 'error' not in summary:
            comprehensive_report = self.report_generator.generate_comprehensive_report(
                predictions, summary
            )
            
            report_file = output_path / "comprehensive_report.txt"
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(comprehensive_report)
            
            print(f"✅ 综合报告：{report_file}")
        
        # 生成单企业报告（前5家）
        valid_predictions = [p for p in predictions if 'error' not in p]
        for i, prediction in enumerate(valid_predictions[:5]):
            company_id = prediction['company_id']
            single_report = self.report_generator.generate_single_company_report(prediction)
            
            report_file = output_path / f"report_{company_id}.txt"
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(single_report)
            
            print(f"✅ 企业报告：{report_file}")
        
        # 生成高风险预警
        high_risk_companies = [p for p in valid_predictions if p['risk_level'] in ['high', 'critical']]
        if high_risk_companies:
            warning_report = self.report_generator.generate_early_warning_alert(high_risk_companies)
            
            warning_file = output_path / "high_risk_warning.txt"
            with open(warning_file, 'w', encoding='utf-8') as f:
                f.write(warning_report)
            
            print(f"✅ 预警报告：{warning_file}")
    
    def export_template(self, template_type: str = "full", format_type: str = "xlsx"):
        """导出数据模板"""
        print(f"📋 导出数据模板：{template_type} ({format_type})")
        
        template_path = self.data_manager.export_template(template_type, format_type)
        print(f"✅ 模板已导出：{template_path}")
        
        return template_path
    
    def get_system_status(self):
        """获取系统状态"""
        print("🔍 系统状态检查")
        
        # 检查模型文件
        model_path = Path("models/saved/lstm_risk_model.pth")
        processor_path = Path("models/saved/preprocessor.pkl")
        
        print(f"   - 模型文件：{'✅' if model_path.exists() else '❌'} {model_path}")
        print(f"   - 处理器文件：{'✅' if processor_path.exists() else '❌'} {processor_path}")
        
        # 检查数据
        data_summary = self.data_manager.get_data_summary()
        print(f"   - 数据库：{'✅' if data_summary['database_exists'] else '❌'}")
        print(f"   - 数据表数量：{len(data_summary['tables'])}")
        print(f"   - 总记录数：{data_summary['total_records']}")
        
        # 检查目录结构
        required_dirs = ['data', 'models', 'reports', 'logs', 'visualization']
        for dir_name in required_dirs:
            dir_path = Path(dir_name)
            print(f"   - {dir_name}目录：{'✅' if dir_path.exists() else '❌'}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="企业风险预测批处理工具")
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 生成样本数据
    parser_sample = subparsers.add_parser('sample', help='生成样本数据')
    parser_sample.add_argument('--companies', type=int, default=50, help='企业数量')
    parser_sample.add_argument('--periods', type=int, default=24, help='时间期数')
    parser_sample.add_argument('--output', type=str, help='输出文件路径')
    
    # 训练模型
    parser_train = subparsers.add_parser('train', help='训练模型')
    parser_train.add_argument('--data', type=str, help='训练数据文件')
    parser_train.add_argument('--companies', type=int, default=50, help='企业数量（生成数据时）')
    parser_train.add_argument('--periods', type=int, default=24, help='时间期数（生成数据时）')
    parser_train.add_argument('--epochs', type=int, default=20, help='训练轮数')
    
    # 批量预测
    parser_predict = subparsers.add_parser('predict', help='批量预测')
    parser_predict.add_argument('--data', type=str, required=True, help='数据文件路径')
    parser_predict.add_argument('--output', type=str, help='输出文件路径')
    
    # 生成报告
    parser_report = subparsers.add_parser('report', help='生成报告')
    parser_report.add_argument('--input', type=str, required=True, help='预测结果文件')
    parser_report.add_argument('--output', type=str, default='reports', help='输出目录')
    
    # 导出模板
    parser_template = subparsers.add_parser('template', help='导出数据模板')
    parser_template.add_argument('--type', type=str, default='full', 
                                choices=['basic', 'full', 'sample'], help='模板类型')
    parser_template.add_argument('--format', type=str, default='xlsx',
                                choices=['csv', 'xlsx', 'json'], help='文件格式')
    
    # 系统状态
    parser_status = subparsers.add_parser('status', help='检查系统状态')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
