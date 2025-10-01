"""
企业风险数据处理器
负责数据清洗、特征工程、标准化和时序样本生成
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from sklearn.impute import SimpleImputer
from typing import Dict, List, Tuple, Optional
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnterpriseDataProcessor:
    """企业数据处理器"""
    
    def __init__(self, config_path: str = "config/model_config.json"):
        """初始化数据处理器"""
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        self.preprocessing_config = self.config['data']['preprocessing']
        self.sequence_length = self.config['data']['sequence_length']
        self.prediction_horizon = self.config['data']['prediction_horizon']
        
        self.scaler = None
        self.feature_columns = None
        self.imputer = None
        
    def process_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """
        完整的数据处理流程
        
        Args:
            df: 原始数据DataFrame
            
        Returns:
            X: 特征序列 (n_samples, sequence_length, n_features)
            y: 标签 (n_samples,)
            feature_names: 特征名称列表
        """
        logger.info("开始数据处理流程")
        
        # 1. 数据清洗
        df_clean = self._clean_data(df)
        
        # 2. 特征工程
        df_features = self._feature_engineering(df_clean)
        
        # 3. 缺失值处理
        df_imputed = self._handle_missing_values(df_features)
        
        # 4. 异常值处理
        df_outliers = self._handle_outliers(df_imputed)
        
        # 5. 特征标准化
        df_normalized = self._normalize_features(df_outliers)
        
        # 6. 生成时序样本
        X, y, feature_names = self._create_sequences(df_normalized)
        
        logger.info(f"数据处理完成，序列形状: {X.shape}, 标签形状: {y.shape}")
        
        return X, y, feature_names
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """数据清洗"""
        logger.info("执行数据清洗")
        
        df_clean = df.copy()
        
        # 确保日期列为datetime类型
        if 'date' in df_clean.columns:
            df_clean['date'] = pd.to_datetime(df_clean['date'])
        
        # 按公司和时间排序
        df_clean = df_clean.sort_values(['company_id', 'date'])
        
        # 删除重复记录
        initial_rows = len(df_clean)
        df_clean = df_clean.drop_duplicates(['company_id', 'date'])
        removed_duplicates = initial_rows - len(df_clean)
        
        if removed_duplicates > 0:
            logger.info(f"删除 {removed_duplicates} 条重复记录")
        
        # 检查必要列
        required_columns = ['company_id', 'date', 'risk_label']
        missing_columns = [col for col in required_columns if col not in df_clean.columns]
        if missing_columns:
            raise ValueError(f"缺少必要列: {missing_columns}")
        
        return df_clean
    
    def _feature_engineering(self, df: pd.DataFrame) -> pd.DataFrame:
        """特征工程"""
        logger.info("执行特征工程")
        
        df_features = df.copy()
        
        # 按公司分组进行特征工程
        for company_id in df_features['company_id'].unique():
            company_mask = df_features['company_id'] == company_id
            company_data = df_features[company_mask].copy()
            
            # 计算移动平均特征
            for window in [3, 6, 12]:
                for col in ['revenue', 'profit', 'cash_flow']:
                    if col in company_data.columns:
                        company_data[f'{col}_ma_{window}'] = company_data[col].rolling(
                            window=window, min_periods=1
                        ).mean()
                        
                        # 计算增长率
                        company_data[f'{col}_growth_{window}'] = (
                            company_data[col] / company_data[col].shift(window) - 1
                        )
            
            # 计算同比增长率
            for col in ['revenue', 'profit']:
                if col in company_data.columns:
                    company_data[f'{col}_yoy'] = (
                        company_data[col] / company_data[col].shift(12) - 1
                    )
            
            # 计算波动率
            for col in ['revenue', 'profit', 'cash_flow']:
                if col in company_data.columns:
                    company_data[f'{col}_volatility'] = company_data[col].rolling(
                        window=6, min_periods=1
                    ).std()
            
            # 计算财务比率趋势
            if 'debt_ratio' in company_data.columns:
                company_data['debt_ratio_trend'] = company_data['debt_ratio'].diff()
            
            if 'current_ratio' in company_data.columns:
                company_data['current_ratio_trend'] = company_data['current_ratio'].diff()
            
            # 更新原数据框
            df_features.loc[company_mask] = company_data
        
        # 填充初始的NaN值
        df_features = df_features.fillna(method='bfill').fillna(0)
        
        return df_features
    
    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """处理缺失值"""
        logger.info("处理缺失值")
        
        df_imputed = df.copy()
        
        # 获取数值列（排除非特征列）
        exclude_columns = ['company_id', 'date', 'period', 'risk_label']
        numeric_columns = df_imputed.select_dtypes(include=[np.number]).columns
        feature_columns = [col for col in numeric_columns if col not in exclude_columns]
        
        # 检查缺失值
        missing_counts = df_imputed[feature_columns].isnull().sum()
        if missing_counts.sum() > 0:
            logger.info(f"发现缺失值: {missing_counts[missing_counts > 0].to_dict()}")
            
            strategy = self.preprocessing_config.get('missing_value_strategy', 'forward_fill')
            
            if strategy == 'forward_fill':
                df_imputed[feature_columns] = df_imputed.groupby('company_id')[feature_columns].fillna(method='ffill')
                df_imputed[feature_columns] = df_imputed[feature_columns].fillna(method='bfill')
            
            elif strategy == 'mean':
                if self.imputer is None:
                    self.imputer = SimpleImputer(strategy='mean')
                    df_imputed[feature_columns] = self.imputer.fit_transform(df_imputed[feature_columns])
                else:
                    df_imputed[feature_columns] = self.imputer.transform(df_imputed[feature_columns])
            
            elif strategy == 'median':
                if self.imputer is None:
                    self.imputer = SimpleImputer(strategy='median')
                    df_imputed[feature_columns] = self.imputer.fit_transform(df_imputed[feature_columns])
                else:
                    df_imputed[feature_columns] = self.imputer.transform(df_imputed[feature_columns])
        
        return df_imputed
    
    def _handle_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """处理异常值"""
        logger.info("处理异常值")
        
        df_outliers = df.copy()
        
        # 获取特征列
        exclude_columns = ['company_id', 'date', 'period', 'risk_label']
        numeric_columns = df_outliers.select_dtypes(include=[np.number]).columns
        feature_columns = [col for col in numeric_columns if col not in exclude_columns]
        
        outlier_handling = self.preprocessing_config.get('outlier_handling', 'clip')
        outlier_threshold = self.preprocessing_config.get('outlier_threshold', [0.01, 0.99])
        
        if outlier_handling == 'clip':
            for col in feature_columns:
                lower_bound = df_outliers[col].quantile(outlier_threshold[0])
                upper_bound = df_outliers[col].quantile(outlier_threshold[1])
                
                df_outliers[col] = df_outliers[col].clip(lower_bound, upper_bound)
        
        elif outlier_handling == 'remove':
            # 使用IQR方法识别异常值
            for col in feature_columns:
                Q1 = df_outliers[col].quantile(0.25)
                Q3 = df_outliers[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outlier_mask = (df_outliers[col] < lower_bound) | (df_outliers[col] > upper_bound)
                df_outliers = df_outliers[~outlier_mask]
        
        return df_outliers
    
    def _normalize_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """特征标准化"""
        logger.info("执行特征标准化")
        
        df_normalized = df.copy()
        
        # 获取特征列
        exclude_columns = ['company_id', 'date', 'period', 'risk_label']
        numeric_columns = df_normalized.select_dtypes(include=[np.number]).columns
        feature_columns = [col for col in numeric_columns if col not in exclude_columns]
        
        self.feature_columns = feature_columns
        
        normalization_method = self.preprocessing_config.get('normalization', 'minmax')
        
        if self.scaler is None:
            if normalization_method == 'minmax':
                self.scaler = MinMaxScaler()
            elif normalization_method == 'standard':
                self.scaler = StandardScaler()
            else:
                raise ValueError(f"不支持的标准化方法: {normalization_method}")
            
            df_normalized[feature_columns] = self.scaler.fit_transform(df_normalized[feature_columns])
        else:
            df_normalized[feature_columns] = self.scaler.transform(df_normalized[feature_columns])
        
        return df_normalized
    
    def _create_sequences(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """创建时序样本"""
        logger.info("创建时序样本")
        
        X_list = []
        y_list = []
        
        # 按公司分组创建序列
        for company_id in df['company_id'].unique():
            company_data = df[df['company_id'] == company_id].sort_values('date')
            
            if len(company_data) < self.sequence_length + self.prediction_horizon:
                continue
            
            # 获取特征和标签
            features = company_data[self.feature_columns].values
            labels = company_data['risk_label'].values
            
            # 创建滑动窗口序列
            for i in range(len(features) - self.sequence_length - self.prediction_horizon + 1):
                # 特征序列
                X_sequence = features[i:i + self.sequence_length]
                # 标签（预测未来第prediction_horizon个时期的风险）
                y_label = labels[i + self.sequence_length + self.prediction_horizon - 1]
                
                X_list.append(X_sequence)
                y_list.append(y_label)
        
        X = np.array(X_list)
        y = np.array(y_list)
        
        logger.info(f"生成 {len(X)} 个序列样本")
        
        return X, y, self.feature_columns
    
    def inverse_transform_features(self, features: np.ndarray) -> np.ndarray:
        """反标准化特征"""
        if self.scaler is None:
            return features
        
        return self.scaler.inverse_transform(features)
    
    def get_feature_importance_names(self) -> List[str]:
        """获取特征重要性名称"""
        return self.feature_columns if self.feature_columns else []
    
    def save_preprocessor(self, filepath: str):
        """保存预处理器"""
        import joblib
        
        preprocessor_data = {
            'scaler': self.scaler,
            'feature_columns': self.feature_columns,
            'imputer': self.imputer,
            'config': self.config
        }
        
        joblib.dump(preprocessor_data, filepath)
        logger.info(f"预处理器已保存到 {filepath}")
    
    def load_preprocessor(self, filepath: str):
        """加载预处理器"""
        import joblib
        
        preprocessor_data = joblib.load(filepath)
        
        self.scaler = preprocessor_data['scaler']
        self.feature_columns = preprocessor_data['feature_columns']
        self.imputer = preprocessor_data['imputer']
        self.config = preprocessor_data['config']
        
        logger.info(f"预处理器已从 {filepath} 加载")

if __name__ == "__main__":
    # 测试数据处理器
    from data_collector import EnterpriseDataCollector
    
    # 生成测试数据
    collector = EnterpriseDataCollector()
    df = collector.generate_sample_data(num_companies=10, time_periods=24)
    
    # 处理数据
    processor = EnterpriseDataProcessor()
    X, y, feature_names = processor.process_data(df)
    
    # 显示结果
    print(f"\n特征序列形状: {X.shape}")
    print(f"标签形状: {y.shape}")
    print(f"特征数量: {len(feature_names)}")
    print(f"标签分布: {np.bincount(y)}")
    print(f"\n前10个特征名称: {feature_names[:10]}")
