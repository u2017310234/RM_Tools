"""
企业风险预测系统安装脚本
自动安装依赖、配置环境、验证功能
"""

import os
import sys
import subprocess
import json
import logging
from pathlib import Path

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EnterpriseRiskSetup:
    """企业风险预测系统安装器"""
    
    def __init__(self):
        self.root_dir = Path(__file__).parent
        self.python_version = f"{sys.version_info.major}.{sys.version_info.minor}"
        
    def check_python_version(self):
        """检查Python版本"""
        print("🐍 检查Python版本...")
        
        if sys.version_info < (3, 8):
            print("❌ 错误：需要Python 3.8或更高版本")
            print(f"   当前版本：{self.python_version}")
            return False
        
        print(f"✅ Python版本检查通过：{self.python_version}")
        return True
    
    def install_dependencies(self):
        """安装依赖包"""
        print("\n📦 安装依赖包...")
        
        requirements_file = self.root_dir / "requirements.txt"
        
        if not requirements_file.exists():
            print("❌ requirements.txt文件不存在")
            return False
        
        try:
            # 升级pip
            subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], 
                         check=True, capture_output=True)
            
            # 安装依赖
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)], 
                         check=True, capture_output=True)
            
            print("✅ 依赖包安装完成")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ 依赖包安装失败：{e}")
            return False
    
    def create_directories(self):
        """创建必要的目录结构"""
        print("\n📁 创建目录结构...")
        
        directories = [
            "data/raw",
            "data/processed", 
            "data/exports",
            "models/saved",
            "models/checkpoints",
            "logs",
            "reports",
            "visualization/outputs",
            "cache"
        ]
        
        for dir_path in directories:
            full_path = self.root_dir / dir_path
            full_path.mkdir(parents=True, exist_ok=True)
            
        print("✅ 目录结构创建完成")
        return True
    
    def setup_configuration(self):
        """设置默认配置"""
        print("\n⚙️ 设置默认配置...")
        
        # 创建环境配置文件
        env_config = {
            "environment": "development",
            "debug": True,
            "log_level": "INFO",
            "data_path": "data",
            "model_path": "models",
            "cache_enabled": True,
            "auto_backup": True
        }
        
        env_file = self.root_dir / "config" / "environment.json"
        with open(env_file, 'w', encoding='utf-8') as f:
            json.dump(env_config, f, indent=2, ensure_ascii=False)
        
        # 创建日志配置
        log_config = {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "standard": {
                    "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
                }
            },
            "handlers": {
                "file": {
                    "level": "INFO",
                    "formatter": "standard",
                    "class": "logging.FileHandler",
                    "filename": "logs/enterprise_risk.log",
                    "mode": "a"
                },
                "console": {
                    "level": "INFO",
                    "formatter": "standard",
                    "class": "logging.StreamHandler"
                }
            },
            "loggers": {
                "": {
                    "handlers": ["file", "console"],
                    "level": "INFO",
                    "propagate": False
                }
            }
        }
        
        log_file = self.root_dir / "config" / "logging.json"
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(log_config, f, indent=2)
        
        print("✅ 配置文件创建完成")
        return True
    
    def verify_installation(self):
        """验证安装是否成功"""
        print("\n🔍 验证安装...")
        
        try:
            # 导入主要模块
            sys.path.append(str(self.root_dir))
            
            from data.data_collector import EnterpriseDataCollector
            from data.data_processor import EnterpriseDataProcessor
            from models.lstm_model import RiskModelTrainer
            from prediction.risk_predictor import EnterpriseRiskPredictor
            
            # 基本功能测试
            collector = EnterpriseDataCollector()
            test_data = collector.generate_sample_data(num_companies=5, time_periods=12)
            
            if test_data is not None and len(test_data) > 0:
                print("✅ 数据生成模块正常")
            else:
                print("❌ 数据生成模块异常")
                return False
            
            processor = EnterpriseDataProcessor()
            X, y, features = processor.process_data(test_data)
            
            if X is not None and len(X) > 0:
                print("✅ 数据处理模块正常")
            else:
                print("❌ 数据处理模块异常")
                return False
            
            print("✅ 所有模块验证通过")
            return True
            
        except ImportError as e:
            print(f"❌ 模块导入失败：{e}")
            return False
        except Exception as e:
            print(f"❌ 验证过程出错：{e}")
            return False
    
    def create_startup_scripts(self):
        """创建启动脚本"""
        print("\n🚀 创建启动脚本...")
        
        # Windows批处理脚本
        bat_content = """@echo off
echo 启动企业风险预测系统...
cd /d "%~dp0"
python demo.py
pause
"""
        
        with open(self.root_dir / "start.bat", 'w', encoding='utf-8') as f:
            f.write(bat_content)
        
        # Linux/Mac shell脚本
        sh_content = """#!/bin/bash
echo "启动企业风险预测系统..."
cd "$(dirname "$0")"
python demo.py
"""
        
        sh_file = self.root_dir / "start.sh"
        with open(sh_file, 'w', encoding='utf-8') as f:
            f.write(sh_content)
        
        # 给shell脚本执行权限
        try:
            os.chmod(sh_file, 0o755)
        except:
            pass
        
        print("✅ 启动脚本创建完成")
        return True
    
    def run_setup(self):
        """运行完整安装流程"""
        print("=" * 60)
        print("🏢 企业风险预测系统 - 自动安装程序")
        print("=" * 60)
        
        success = True
        
        # 检查Python版本
        success = success and self.check_python_version()
        
        # 安装依赖
        success = success and self.install_dependencies()
        
        # 创建目录
        success = success and self.create_directories()
        
        # 设置配置
        success = success and self.setup_configuration()
        
        # 创建启动脚本
        success = success and self.create_startup_scripts()
        
        # 验证安装
        success = success and self.verify_installation()
        
        if success:
            print("\n" + "=" * 60)
            print("🎉 安装完成！")
            print("=" * 60)
            print("快速开始：")
            print("  Windows: 双击 start.bat")
            print("  Linux/Mac: ./start.sh")
            print("  或直接运行: python demo.py")
            print("")
            print("查看可视化结果：")
            print("  浏览器打开: visualization/risk_dashboard.html")
            print("=" * 60)
        else:
            print("\n" + "=" * 60)
            print("❌ 安装失败！请检查错误信息并重试。")
            print("=" * 60)
        
        return success

def main():
    """主函数"""
    try:
        setup = EnterpriseRiskSetup()
        setup.run_setup()
    except KeyboardInterrupt:
        print("\n\n⚠️ 安装被用户中断")
    except Exception as e:
        print(f"\n❌ 安装过程发生错误：{str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
