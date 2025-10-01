"""
企业风险预测API接口
提供RESTful API服务，支持风险预测、数据管理、报告生成等功能
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import pandas as pd
import numpy as np
import json
import logging
from datetime import datetime
import os
import sys
from pathlib import Path
import traceback
from typing import Dict, List, Optional
import tempfile
import zipfile

# 添加项目路径
current_dir = Path(__file__).parent.parent
sys.path.append(str(current_dir))

from data.data_collector import EnterpriseDataCollector
from data.data_processor import EnterpriseDataProcessor
from models.lstm_model import RiskModelTrainer
from prediction.risk_predictor import EnterpriseRiskPredictor
from llm_integration.report_generator import LLMReportGenerator
from utils.data_manager import EnterpriseDataManager

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建Flask应用
app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 全局变量
predictor = None
data_manager = None
report_generator = None

def initialize_services():
    """初始化服务"""
    global predictor, data_manager, report_generator
    
    try:
        predictor = EnterpriseRiskPredictor()
        data_manager = EnterpriseDataManager()
        report_generator = LLMReportGenerator()
        
        # 检查是否有预训练模型
        model_path = current_dir / "models" / "saved" / "lstm_risk_model.pth"
        processor_path = current_dir / "models" / "saved" / "preprocessor.pkl"
        
        if model_path.exists() and processor_path.exists():
            predictor.load_model(str(model_path))
            predictor.load_processor(str(processor_path))
            logger.info("预训练模型加载成功")
        else:
            logger.warning("未找到预训练模型，需要先训练模型")
        
        logger.info("API服务初始化完成")
        
    except Exception as e:
        logger.error(f"服务初始化失败: {str(e)}")

@app.route('/', methods=['GET'])
def home():
    """API首页"""
    return jsonify({
        "service": "Enterprise Risk Prediction API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "predict": "/api/predict",
            "batch_predict": "/api/batch_predict",
            "upload_data": "/api/upload",
            "export_data": "/api/export",
            "generate_report": "/api/report",
            "train_model": "/api/train",
            "get_summary": "/api/summary"
        }
    })

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "model_loaded": predictor is not None and hasattr(predictor, 'trainer'),
        "services": {
            "predictor": predictor is not None,
            "data_manager": data_manager is not None,
            "report_generator": report_generator is not None
        }
    })

@app.route('/api/predict', methods=['POST'])
def predict_single():
    """单企业风险预测"""
    try:
        if predictor is None:
            return jsonify({"error": "预测服务未初始化"}), 500
        
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "请提供企业数据"}), 400
        
        # 验证必需字段
        required_fields = ['company_id', 'financial_data']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"缺少必需字段: {field}"}), 400
        
        # 将财务数据转换为DataFrame
        financial_data = pd.DataFrame(data['financial_data'])
        company_id = data['company_id']
        
        # 执行预测
        result = predictor.predict_single_company(financial_data, company_id)
        
        return jsonify({
            "success": True,
            "data": result
        })
        
    except Exception as e:
        logger.error(f"单企业预测失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500

@app.route('/api/batch_predict', methods=['POST'])
def predict_batch():
    """批量企业风险预测"""
    try:
        if predictor is None:
            return jsonify({"error": "预测服务未初始化"}), 500
        
        data = request.get_json()
        
        if not data or 'companies' not in data:
            return jsonify({"error": "请提供企业数据列表"}), 400
        
        companies_data = {}
        
        # 处理每个企业的数据
        for company_info in data['companies']:
            if 'company_id' not in company_info or 'financial_data' not in company_info:
                continue
            
            company_id = company_info['company_id']
            financial_data = pd.DataFrame(company_info['financial_data'])
            companies_data[company_id] = financial_data
        
        if not companies_data:
            return jsonify({"error": "未找到有效的企业数据"}), 400
        
        # 执行批量预测
        results = predictor.predict_batch_companies(companies_data)
        
        # 生成汇总统计
        summary = predictor.get_risk_summary_statistics(results)
        
        return jsonify({
            "success": True,
            "data": {
                "predictions": results,
                "summary": summary
            }
        })
        
    except Exception as e:
        logger.error(f"批量预测失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/upload', methods=['POST'])
def upload_data():
    """上传数据文件"""
    try:
        if data_manager is None:
            return jsonify({"error": "数据管理服务未初始化"}), 500
        
        if 'file' not in request.files:
            return jsonify({"error": "未找到上传文件"}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({"error": "未选择文件"}), 400
        
        # 保存上传的文件
        temp_dir = Path(tempfile.gettempdir())
        temp_file = temp_dir / file.filename
        file.save(str(temp_file))
        
        # 导入数据
        df = data_manager.import_data(temp_file)
        
        # 清理临时文件
        temp_file.unlink()
        
        return jsonify({
            "success": True,
            "message": "数据上传成功",
            "data_shape": df.shape,
            "columns": list(df.columns)
        })
        
    except Exception as e:
        logger.error(f"数据上传失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/export', methods=['GET'])
def export_data():
    """导出数据"""
    try:
        if data_manager is None:
            return jsonify({"error": "数据管理服务未初始化"}), 500
        
        data_type = request.args.get('type', 'financial')
        format_type = request.args.get('format', 'csv')
        
        # 从数据库加载数据
        df = data_manager.load_from_database(f"{data_type}_data")
        
        if df.empty:
            return jsonify({"error": "未找到数据"}), 404
        
        # 导出数据
        export_path = data_manager.export_data(df, f"{data_type}_export", format_type)
        
        return send_file(export_path, as_attachment=True)
        
    except Exception as e:
        logger.error(f"数据导出失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/report', methods=['POST'])
def generate_report():
    """生成风险分析报告"""
    try:
        if report_generator is None:
            return jsonify({"error": "报告生成服务未初始化"}), 500
        
        data = request.get_json()
        
        if not data or 'prediction_result' not in data:
            return jsonify({"error": "请提供预测结果"}), 400
        
        prediction_result = data['prediction_result']
        report_type = data.get('report_type', 'single')
        
        if report_type == 'single':
            # 生成单企业报告
            report = report_generator.generate_single_company_report(prediction_result)
        elif report_type == 'warning':
            # 生成预警报告
            high_risk_companies = data.get('high_risk_companies', [])
            report = report_generator.generate_early_warning_alert(high_risk_companies)
        else:
            return jsonify({"error": "不支持的报告类型"}), 400
        
        return jsonify({
            "success": True,
            "report": report,
            "generated_at": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"报告生成失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/train', methods=['POST'])
def train_model():
    """训练模型"""
    try:
        data = request.get_json()
        
        # 获取训练参数
        num_companies = data.get('num_companies', 50)
        time_periods = data.get('time_periods', 24)
        epochs = data.get('epochs', 10)
        
        # 生成训练数据
        collector = EnterpriseDataCollector()
        train_data = collector.generate_sample_data(num_companies, time_periods)
        
        # 处理数据
        processor = EnterpriseDataProcessor()
        X, y, feature_names = processor.process_data(train_data)
        
        # 训练模型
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
        
        # 重新初始化预测器
        global predictor
        predictor = EnterpriseRiskPredictor()
        predictor.load_model("models/saved/lstm_risk_model.pth")
        predictor.load_processor("models/saved/preprocessor.pkl")
        
        return jsonify({
            "success": True,
            "message": "模型训练完成",
            "training_history": {
                "final_train_loss": history['train_losses'][-1],
                "final_val_loss": history['val_losses'][-1],
                "epochs": len(history['train_losses'])
            }
        })
        
    except Exception as e:
        logger.error(f"模型训练失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/summary', methods=['GET'])
def get_summary():
    """获取系统摘要信息"""
    try:
        summary = {
            "system_status": "running",
            "timestamp": datetime.now().isoformat(),
            "services": {
                "predictor": predictor is not None,
                "data_manager": data_manager is not None,
                "report_generator": report_generator is not None
            }
        }
        
        # 获取数据摘要
        if data_manager:
            data_summary = data_manager.get_data_summary()
            summary["data"] = data_summary
        
        # 获取模型状态
        model_path = current_dir / "models" / "saved" / "lstm_risk_model.pth"
        summary["model"] = {
            "exists": model_path.exists(),
            "loaded": predictor is not None and hasattr(predictor, 'trainer'),
            "path": str(model_path)
        }
        
        return jsonify({
            "success": True,
            "data": summary
        })
        
    except Exception as e:
        logger.error(f"获取摘要失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/template', methods=['GET'])
def get_data_template():
    """获取数据模板"""
    try:
        if data_manager is None:
            return jsonify({"error": "数据管理服务未初始化"}), 500
        
        template_type = request.args.get('type', 'basic')
        format_type = request.args.get('format', 'xlsx')
        
        # 导出模板
        template_path = data_manager.export_template(template_type, format_type)
        
        return send_file(template_path, as_attachment=True)
        
    except Exception as e:
        logger.error(f"模板下载失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({
        "error": "API端点不存在",
        "message": "请检查URL路径是否正确"
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    return jsonify({
        "error": "服务器内部错误",
        "message": "请联系系统管理员"
    }), 500

def create_api_documentation():
    """创建API文档"""
    doc_content = """
# 企业风险预测API文档

## 基础信息
- 基础URL: http://localhost:5000
- 内容类型: application/json
- 编码: UTF-8

## 端点列表

### 1. 健康检查
- **URL**: `/health`
- **方法**: GET
- **描述**: 检查API服务状态

### 2. 单企业预测
- **URL**: `/api/predict`
- **方法**: POST
- **描述**: 预测单个企业的风险
- **请求体**:
```json
{
    "company_id": "COMP_001",
    "financial_data": [
        {
            "date": "2024-01-01",
            "revenue": 1000000,
            "profit": 100000,
            "debt_ratio": 0.3
        }
    ]
}
```

### 3. 批量预测
- **URL**: `/api/batch_predict`
- **方法**: POST
- **描述**: 批量预测多个企业的风险

### 4. 上传数据
- **URL**: `/api/upload`
- **方法**: POST
- **描述**: 上传企业数据文件

### 5. 导出数据
- **URL**: `/api/export`
- **方法**: GET
- **参数**: 
  - type: 数据类型 (默认: financial)
  - format: 导出格式 (默认: csv)

### 6. 生成报告
- **URL**: `/api/report`
- **方法**: POST
- **描述**: 生成风险分析报告

### 7. 训练模型
- **URL**: `/api/train`
- **方法**: POST
- **描述**: 训练LSTM风险预测模型

### 8. 系统摘要
- **URL**: `/api/summary`
- **方法**: GET
- **描述**: 获取系统状态和数据摘要

### 9. 数据模板
- **URL**: `/api/template`
- **方法**: GET
- **描述**: 下载数据导入模板

## 错误码
- 200: 成功
- 400: 请求错误
- 404: 资源不存在
- 500: 服务器错误
"""
    
    doc_path = current_dir / "api" / "API_DOCUMENTATION.md"
    with open(doc_path, 'w', encoding='utf-8') as f:
        f.write(doc_content)

def main():
    """主函数"""
    print("=" * 60)
    print("🚀 启动企业风险预测API服务")
    print("=" * 60)
    
    # 初始化服务
    initialize_services()
    
    # 创建API文档
    create_api_documentation()
    
    print("✅ API服务初始化完成")
    print("📖 API文档: api/API_DOCUMENTATION.md")
    print("🌐 服务地址: http://localhost:5000")
    print("❤️ 健康检查: http://localhost:5000/health")
    print("-" * 60)
    
    # 启动Flask应用
    try:
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True,
            use_reloader=False  # 避免重复初始化
        )
    except KeyboardInterrupt:
        print("\n⚠️ API服务已停止")
    except Exception as e:
        print(f"❌ API服务启动失败: {str(e)}")

if __name__ == "__main__":
    main()
