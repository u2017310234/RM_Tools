"""
数据管理器
提供数据导入、导出、清洗、验证等功能
"""

import os
import pandas as pd
import numpy as np
import json
import sqlite3
import logging
from typing import Dict, List, Optional, Tuple, Union
from datetime import datetime, timedelta
import pickle
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnterpriseDataManager:
    """企业数据管理器"""
    
    def __init__(self, data_path: str = "data"):
        """
        初始化数据管理器
        
        Args:
            data_path: 数据目录路径
        """
        self.data_path = Path(data_path)
        self.raw_path = self.data_path / "raw"
        self.processed_path = self.data_path / "processed"
        self.exports_path = self.data_path / "exports"
        
        # 创建目录
        for path in [self.raw_path, self.processed_path, self.exports_path]:
            path.mkdir(parents=True, exist_ok=True)
        
        # 数据库路径
        self.db_path = self.data_path / "enterprise_risk.db"
        
        # 支持的文件格式
        self.supported_formats = {
            'csv': self._read_csv,
            'xlsx': self._read_excel,
            'json': self._read_json,
            'parquet': self._read_parquet
        }
        
        # 必需的数据字段
        self.required_fields = [
            'company_id',
            'date',
            'revenue',
            'profit',
            'debt_ratio'
        ]
        
        # 可选字段
        self.optional_fields = [
            'cash_flow',
            'current_ratio',
            'quick_ratio',
            'debt_to_equity',
            'return_on_assets',
            'return_on_equity',
            'gross_margin',
            'operating_margin',
            'net_margin',
            'asset_turnover',
            'inventory_turnover',
            'receivables_turnover',
            'working_capital',
            'total_assets',
            'total_liabilities',
            'shareholders_equity',
            'market_cap',
            'stock_price',
            'pe_ratio',
            'pb_ratio',
            'dividend_yield',
            'employee_count',
            'revenue_growth',
            'profit_growth',
            'industry_code',
            'region',
            'risk_label'
        ]
    
    def import_data(self, 
                   file_path: Union[str, Path],
                   data_type: str = "financial",
                   validate: bool = True,
                   clean: bool = True) -> pd.DataFrame:
        """
        导入数据
        
        Args:
            file_path: 文件路径
            data_type: 数据类型 (financial, transaction, supply_chain)
            validate: 是否验证数据
            clean: 是否清洗数据
            
        Returns:
            导入的数据DataFrame
        """
        logger.info(f"开始导入数据：{file_path}")
        
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"文件不存在：{file_path}")
        
        # 根据文件扩展名选择读取方法
        ext = file_path.suffix.lower().lstrip('.')
        
        if ext not in self.supported_formats:
            raise ValueError(f"不支持的文件格式：{ext}")
        
        # 读取数据
        df = self.supported_formats[ext](file_path)
        
        logger.info(f"原始数据形状：{df.shape}")
        
        # 数据验证
        if validate:
            df = self.validate_data(df, data_type)
        
        # 数据清洗
        if clean:
            df = self.clean_data(df)
        
        # 保存到数据库
        self.save_to_database(df, f"{data_type}_data")
        
        logger.info(f"数据导入完成，最终形状：{df.shape}")
        
        return df
    
    def export_data(self,
                   data: pd.DataFrame,
                   filename: str,
                   format: str = "csv",
                   include_metadata: bool = True) -> str:
        """
        导出数据
        
        Args:
            data: 要导出的数据
            filename: 文件名
            format: 导出格式
            include_metadata: 是否包含元数据
            
        Returns:
            导出文件路径
        """
        logger.info(f"开始导出数据：{filename}")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        export_filename = f"{filename}_{timestamp}.{format}"
        export_path = self.exports_path / export_filename
        
        # 根据格式导出
        if format == "csv":
            data.to_csv(export_path, index=False, encoding='utf-8-sig')
        elif format == "xlsx":
            data.to_excel(export_path, index=False)
        elif format == "json":
            data.to_json(export_path, orient='records', force_ascii=False, indent=2)
        elif format == "parquet":
            data.to_parquet(export_path, index=False)
        else:
            raise ValueError(f"不支持的导出格式：{format}")
        
        # 创建元数据文件
        if include_metadata:
            metadata = {
                "export_time": datetime.now().isoformat(),
                "data_shape": data.shape,
                "columns": list(data.columns),
                "data_types": data.dtypes.astype(str).to_dict(),
                "summary_stats": data.describe().to_dict()
            }
            
            metadata_path = export_path.with_suffix('.metadata.json')
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        logger.info(f"数据导出完成：{export_path}")
        
        return str(export_path)
    
    def validate_data(self, df: pd.DataFrame, data_type: str = "financial") -> pd.DataFrame:
        """
        验证数据完整性和有效性
        
        Args:
            df: 输入数据
            data_type: 数据类型
            
        Returns:
            验证后的数据
        """
        logger.info("开始数据验证...")
        
        # 检查必需字段
        missing_fields = [field for field in self.required_fields if field not in df.columns]
        
        if missing_fields:
            raise ValueError(f"缺少必需字段：{missing_fields}")
        
        # 检查数据类型
        validation_errors = []
        
        # 检查企业ID
        if df['company_id'].isnull().any():
            validation_errors.append("存在空的企业ID")
        
        # 检查日期格式
        try:
            df['date'] = pd.to_datetime(df['date'])
        except:
            validation_errors.append("日期格式无效")
        
        # 检查数值字段
        numeric_fields = ['revenue', 'profit', 'debt_ratio']
        for field in numeric_fields:
            if field in df.columns:
                if not pd.api.types.is_numeric_dtype(df[field]):
                    try:
                        df[field] = pd.to_numeric(df[field], errors='coerce')
                    except:
                        validation_errors.append(f"{field}字段不是数值类型")
        
        # 检查数据范围
        if 'debt_ratio' in df.columns:
            invalid_debt = (df['debt_ratio'] < 0) | (df['debt_ratio'] > 10)
            if invalid_debt.any():
                validation_errors.append(f"存在异常的债务比率：{invalid_debt.sum()}条记录")
        
        # 输出验证结果
        if validation_errors:
            logger.warning(f"数据验证发现问题：{validation_errors}")
        else:
            logger.info("数据验证通过")
        
        return df
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        清洗数据
        
        Args:
            df: 输入数据
            
        Returns:
            清洗后的数据
        """
        logger.info("开始数据清洗...")
        
        original_shape = df.shape
        
        # 删除完全重复的行
        df = df.drop_duplicates()
        
        # 处理缺失值
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        
        # 数值列用前向填充
        for col in numeric_columns:
            if df[col].isnull().any():
                df[col] = df.groupby('company_id')[col].transform(
                    lambda x: x.fillna(method='ffill').fillna(method='bfill')
                )
        
        # 删除仍有关键缺失值的行
        critical_columns = ['company_id', 'date', 'revenue']
        df = df.dropna(subset=critical_columns)
        
        # 处理异常值
        df = self._handle_outliers(df)
        
        # 数据类型转换
        if 'company_id' in df.columns:
            df['company_id'] = df['company_id'].astype(str)
        
        # 排序
        if 'date' in df.columns:
            df = df.sort_values(['company_id', 'date'])
        
        logger.info(f"数据清洗完成：{original_shape} -> {df.shape}")
        
        return df
    
    def _handle_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """处理异常值"""
        
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_columns:
            if col in ['debt_ratio', 'current_ratio', 'quick_ratio']:
                # 比率类指标的异常值处理
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                # 截断异常值
                df[col] = df[col].clip(lower=lower_bound, upper=upper_bound)
            
            elif col in ['revenue', 'profit']:
                # 收入和利润的异常值处理（按企业分组）
                df[col] = df.groupby('company_id')[col].transform(
                    lambda x: self._winsorize_series(x, limits=(0.05, 0.05))
                )
        
        return df
    
    def _winsorize_series(self, series: pd.Series, limits: Tuple[float, float]) -> pd.Series:
        """对序列进行Winsorize处理"""
        lower_percentile = series.quantile(limits[0])
        upper_percentile = series.quantile(1 - limits[1])
        
        return series.clip(lower=lower_percentile, upper=upper_percentile)
    
    def save_to_database(self, df: pd.DataFrame, table_name: str):
        """保存数据到SQLite数据库"""
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                df.to_sql(table_name, conn, if_exists='replace', index=False)
            
            logger.info(f"数据已保存到数据库表：{table_name}")
            
        except Exception as e:
            logger.error(f"保存到数据库失败：{e}")
    
    def load_from_database(self, table_name: str, query: Optional[str] = None) -> pd.DataFrame:
        """从数据库加载数据"""
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                if query:
                    df = pd.read_sql_query(query, conn)
                else:
                    df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
            
            logger.info(f"从数据库加载数据：{df.shape}")
            return df
            
        except Exception as e:
            logger.error(f"从数据库加载失败：{e}")
            return pd.DataFrame()
    
    def create_data_template(self, template_type: str = "basic") -> pd.DataFrame:
        """
        创建数据模板
        
        Args:
            template_type: 模板类型 (basic, full, sample)
            
        Returns:
            数据模板DataFrame
        """
        
        if template_type == "basic":
            columns = self.required_fields
        elif template_type == "full":
            columns = self.required_fields + self.optional_fields
        else:  # sample
            from data.data_collector import EnterpriseDataCollector
            collector = EnterpriseDataCollector()
            return collector.generate_sample_data(num_companies=5, time_periods=12)
        
        # 创建空模板
        template = pd.DataFrame(columns=columns)
        
        # 添加示例行
        example_row = {
            'company_id': 'EXAMPLE_001',
            'date': '2024-01-01',
            'revenue': 1000000,
            'profit': 100000,
            'debt_ratio': 0.3
        }
        
        # 添加可选字段的示例值
        if template_type == "full":
            example_row.update({
                'cash_flow': 150000,
                'current_ratio': 1.5,
                'quick_ratio': 1.2,
                'return_on_assets': 0.05,
                'industry_code': 'TECH',
                'region': 'NORTH',
                'risk_label': 0
            })
        
        template = pd.concat([template, pd.DataFrame([example_row])], ignore_index=True)
        
        return template
    
    def export_template(self, template_type: str = "basic", format: str = "xlsx") -> str:
        """导出数据模板"""
        
        template = self.create_data_template(template_type)
        filename = f"data_template_{template_type}"
        
        return self.export_data(template, filename, format, include_metadata=False)
    
    def get_data_summary(self) -> Dict:
        """获取数据库中所有数据的摘要"""
        
        summary = {
            "database_path": str(self.db_path),
            "database_exists": self.db_path.exists(),
            "tables": [],
            "total_records": 0,
            "last_updated": None
        }
        
        if not self.db_path.exists():
            return summary
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                # 获取所有表名
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = cursor.fetchall()
                
                for table_name, in tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                    count = cursor.fetchone()[0]
                    
                    summary["tables"].append({
                        "name": table_name,
                        "records": count
                    })
                    summary["total_records"] += count
                
                # 获取最后更新时间
                if summary["tables"]:
                    summary["last_updated"] = datetime.now().isoformat()
                
        except Exception as e:
            logger.error(f"获取数据摘要失败：{e}")
        
        return summary
    
    # 文件读取方法
    def _read_csv(self, file_path: Path) -> pd.DataFrame:
        """读取CSV文件"""
        return pd.read_csv(file_path, encoding='utf-8')
    
    def _read_excel(self, file_path: Path) -> pd.DataFrame:
        """读取Excel文件"""
        return pd.read_excel(file_path)
    
    def _read_json(self, file_path: Path) -> pd.DataFrame:
        """读取JSON文件"""
        return pd.read_json(file_path)
    
    def _read_parquet(self, file_path: Path) -> pd.DataFrame:
        """读取Parquet文件"""
        return pd.read_parquet(file_path)

# 使用示例
if __name__ == "__main__":
    # 创建数据管理器实例
    data_manager = EnterpriseDataManager()
    
    # 创建并导出数据模板
    template_path = data_manager.export_template("full", "xlsx")
    print(f"数据模板已导出：{template_path}")
    
    # 获取数据摘要
    summary = data_manager.get_data_summary()
    print("数据库摘要：", json.dumps(summary, indent=2, ensure_ascii=False))
