"""
LSTM风险预测模型
实现基于LSTM的企业风险预测深度学习模型
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader, TensorDataset
import numpy as np
import json
from typing import Dict, List, Tuple, Optional
import logging
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import matplotlib.pyplot as plt

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LSTMRiskModel(nn.Module):
    """LSTM风险预测模型"""
    
    def __init__(self, 
                 input_size: int,
                 hidden_size: int = 128,
                 num_layers: int = 2,
                 dropout: float = 0.2,
                 output_mode: str = "classification",
                 num_classes: int = 2):
        """
        初始化LSTM模型
        
        Args:
            input_size: 输入特征维度
            hidden_size: LSTM隐层维度
            num_layers: LSTM层数
            dropout: Dropout率
            output_mode: 输出模式 ("classification" or "regression")
            num_classes: 分类数量（分类模式）
        """
        super(LSTMRiskModel, self).__init__()
        
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.output_mode = output_mode
        self.num_classes = num_classes
        
        # LSTM层
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            batch_first=True,
            bidirectional=False
        )
        
        # Dropout层
        self.dropout = nn.Dropout(dropout)
        
        # 输出层
        if output_mode == "classification":
            self.output = nn.Linear(hidden_size, num_classes)
            self.activation = nn.Sigmoid() if num_classes == 2 else nn.Softmax(dim=1)
        else:  # regression
            self.output = nn.Linear(hidden_size, 1)
            self.activation = nn.Sigmoid()  # 输出0-1范围的风险分数
        
        # 注意力机制（可选）
        self.attention = nn.MultiheadAttention(hidden_size, num_heads=8, dropout=dropout)
        self.use_attention = False
        
    def forward(self, x: torch.Tensor, use_attention: bool = False) -> torch.Tensor:
        """
        前向传播
        
        Args:
            x: 输入序列 (batch_size, seq_len, input_size)
            use_attention: 是否使用注意力机制
            
        Returns:
            输出预测 (batch_size, output_size)
        """
        batch_size = x.size(0)
        
        # LSTM前向传播
        lstm_out, (hidden, cell) = self.lstm(x)
        
        # 选择输出方式
        if use_attention and self.use_attention:
            # 使用注意力机制
            lstm_out = lstm_out.transpose(0, 1)  # (seq_len, batch_size, hidden_size)
            attended_out, attention_weights = self.attention(lstm_out, lstm_out, lstm_out)
            output = attended_out[-1]  # 取最后一个时间步
        else:
            # 使用最后一个时间步的输出
            output = lstm_out[:, -1, :]  # (batch_size, hidden_size)
        
        # Dropout
        output = self.dropout(output)
        
        # 输出层
        output = self.output(output)
        
        # 激活函数
        if self.output_mode == "classification" and self.num_classes == 2:
            output = self.activation(output)[:, 1]  # 取正类概率
        else:
            output = self.activation(output)
        
        return output
    
    def get_attention_weights(self, x: torch.Tensor) -> torch.Tensor:
        """获取注意力权重（用于可解释性）"""
        if not self.use_attention:
            return None
        
        batch_size = x.size(0)
        lstm_out, _ = self.lstm(x)
        lstm_out = lstm_out.transpose(0, 1)
        
        _, attention_weights = self.attention(lstm_out, lstm_out, lstm_out)
        return attention_weights

class RiskModelTrainer:
    """风险模型训练器"""
    
    def __init__(self, config_path: str = "config/model_config.json"):
        """初始化训练器"""
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        self.model_config = self.config['model']
        self.training_config = self.config['training']
        
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"使用设备: {self.device}")
        
        self.model = None
        self.optimizer = None
        self.criterion = None
        self.train_losses = []
        self.val_losses = []
        self.train_metrics = []
        self.val_metrics = []
    
    def build_model(self, input_size: int) -> nn.Module:
        """构建模型"""
        
        # 创建模型
        self.model = LSTMRiskModel(
            input_size=input_size,
            hidden_size=self.model_config['architecture']['hidden_size'],
            num_layers=self.model_config['architecture']['num_layers'],
            dropout=self.model_config['architecture']['dropout'],
            output_mode=self.model_config['output']['mode'],
            num_classes=self.model_config['output']['num_classes']
        ).to(self.device)
        
        # 创建优化器
        if self.training_config['optimizer'] == 'adam':
            self.optimizer = optim.Adam(
                self.model.parameters(),
                lr=self.training_config['learning_rate'],
                weight_decay=self.model_config['regularization']['l2_weight']
            )
        elif self.training_config['optimizer'] == 'rmsprop':
            self.optimizer = optim.RMSprop(
                self.model.parameters(),
                lr=self.training_config['learning_rate'],
                weight_decay=self.model_config['regularization']['l2_weight']
            )
        
        # 创建损失函数
        if self.training_config['loss_function'] == 'binary_crossentropy':
            self.criterion = nn.BCELoss()
        elif self.training_config['loss_function'] == 'mse':
            self.criterion = nn.MSELoss()
        elif self.training_config['loss_function'] == 'crossentropy':
            self.criterion = nn.CrossEntropyLoss()
        
        logger.info(f"模型构建完成，参数数量: {sum(p.numel() for p in self.model.parameters())}")
        
        return self.model
    
    def train(self, 
              X_train: np.ndarray, 
              y_train: np.ndarray,
              X_val: Optional[np.ndarray] = None,
              y_val: Optional[np.ndarray] = None) -> Dict:
        """
        训练模型
        
        Args:
            X_train: 训练特征
            y_train: 训练标签
            X_val: 验证特征
            y_val: 验证标签
            
        Returns:
            训练历史字典
        """
        logger.info("开始模型训练")
        
        # 转换为张量
        X_train_tensor = torch.FloatTensor(X_train).to(self.device)
        y_train_tensor = torch.FloatTensor(y_train).to(self.device)
        
        if X_val is not None and y_val is not None:
            X_val_tensor = torch.FloatTensor(X_val).to(self.device)
            y_val_tensor = torch.FloatTensor(y_val).to(self.device)
        
        # 创建数据加载器
        train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
        train_loader = DataLoader(
            train_dataset, 
            batch_size=self.training_config['batch_size'], 
            shuffle=True
        )
        
        # 训练循环
        best_val_loss = float('inf')
        patience_counter = 0
        
        for epoch in range(self.training_config['epochs']):
            # 训练阶段
            train_loss, train_metrics = self._train_epoch(train_loader)
            self.train_losses.append(train_loss)
            self.train_metrics.append(train_metrics)
            
            # 验证阶段
            if X_val is not None:
                val_loss, val_metrics = self._validate(X_val_tensor, y_val_tensor)
                self.val_losses.append(val_loss)
                self.val_metrics.append(val_metrics)
                
                # Early stopping
                if val_loss < best_val_loss:
                    best_val_loss = val_loss
                    patience_counter = 0
                    # 保存最佳模型
                    torch.save(self.model.state_dict(), 'models/best_model.pth')
                else:
                    patience_counter += 1
                
                if patience_counter >= self.training_config['early_stopping']['patience']:
                    logger.info(f"Early stopping at epoch {epoch+1}")
                    break
                
                if (epoch + 1) % 10 == 0:
                    logger.info(f"Epoch {epoch+1}/{self.training_config['epochs']}")
                    logger.info(f"Train Loss: {train_loss:.4f}, Val Loss: {val_loss:.4f}")
                    logger.info(f"Train Metrics: {train_metrics}")
                    logger.info(f"Val Metrics: {val_metrics}")
            else:
                if (epoch + 1) % 10 == 0:
                    logger.info(f"Epoch {epoch+1}/{self.training_config['epochs']}")
                    logger.info(f"Train Loss: {train_loss:.4f}")
                    logger.info(f"Train Metrics: {train_metrics}")
        
        # 训练历史
        history = {
            'train_losses': self.train_losses,
            'val_losses': self.val_losses,
            'train_metrics': self.train_metrics,
            'val_metrics': self.val_metrics
        }
        
        logger.info("模型训练完成")
        return history
    
    def _train_epoch(self, train_loader: DataLoader) -> Tuple[float, Dict]:
        """训练一个epoch"""
        self.model.train()
        total_loss = 0
        all_predictions = []
        all_targets = []
        
        for batch_x, batch_y in train_loader:
            self.optimizer.zero_grad()
            
            # 前向传播
            outputs = self.model(batch_x)
            loss = self.criterion(outputs, batch_y)
            
            # 梯度裁剪
            if self.model_config['regularization']['gradient_clipping'] > 0:
                torch.nn.utils.clip_grad_norm_(
                    self.model.parameters(),
                    self.model_config['regularization']['gradient_clipping']
                )
            
            # 反向传播
            loss.backward()
            self.optimizer.step()
            
            total_loss += loss.item()
            
            # 收集预测结果
            if self.model_config['output']['mode'] == 'classification':
                predictions = (outputs > 0.5).float()
            else:
                predictions = outputs
            
            all_predictions.extend(predictions.cpu().detach().numpy())
            all_targets.extend(batch_y.cpu().detach().numpy())
        
        avg_loss = total_loss / len(train_loader)
        metrics = self._calculate_metrics(all_targets, all_predictions)
        
        return avg_loss, metrics
    
    def _validate(self, X_val: torch.Tensor, y_val: torch.Tensor) -> Tuple[float, Dict]:
        """验证模型"""
        self.model.eval()
        
        with torch.no_grad():
            outputs = self.model(X_val)
            loss = self.criterion(outputs, y_val)
            
            if self.model_config['output']['mode'] == 'classification':
                predictions = (outputs > 0.5).float()
            else:
                predictions = outputs
            
            predictions = predictions.cpu().numpy()
            targets = y_val.cpu().numpy()
            
            metrics = self._calculate_metrics(targets, predictions)
        
        return loss.item(), metrics
    
    def _calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict:
        """计算评估指标"""
        metrics = {}
        
        if self.model_config['output']['mode'] == 'classification':
            y_true_int = y_true.astype(int)
            y_pred_int = y_pred.astype(int)
            
            metrics['accuracy'] = accuracy_score(y_true_int, y_pred_int)
            metrics['precision'] = precision_score(y_true_int, y_pred_int, average='weighted', zero_division=0)
            metrics['recall'] = recall_score(y_true_int, y_pred_int, average='weighted', zero_division=0)
            metrics['f1'] = f1_score(y_true_int, y_pred_int, average='weighted', zero_division=0)
            
            try:
                metrics['auc'] = roc_auc_score(y_true_int, y_pred)
            except:
                metrics['auc'] = 0.0
        else:
            # 回归指标
            mse = np.mean((y_true - y_pred) ** 2)
            rmse = np.sqrt(mse)
            mae = np.mean(np.abs(y_true - y_pred))
            
            metrics['mse'] = mse
            metrics['rmse'] = rmse
            metrics['mae'] = mae
        
        return metrics
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测"""
        self.model.eval()
        
        X_tensor = torch.FloatTensor(X).to(self.device)
        
        with torch.no_grad():
            predictions = self.model(X_tensor)
        
        return predictions.cpu().numpy()
    
    def save_model(self, filepath: str):
        """保存模型"""
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'model_config': self.model_config,
            'training_config': self.training_config,
            'input_size': self.model.input_size
        }, filepath)
        logger.info(f"模型已保存到 {filepath}")
    
    def load_model(self, filepath: str):
        """加载模型"""
        checkpoint = torch.load(filepath, map_location=self.device)
        
        # 重建模型
        self.model = LSTMRiskModel(
            input_size=checkpoint['input_size'],
            hidden_size=checkpoint['model_config']['architecture']['hidden_size'],
            num_layers=checkpoint['model_config']['architecture']['num_layers'],
            dropout=checkpoint['model_config']['architecture']['dropout'],
            output_mode=checkpoint['model_config']['output']['mode'],
            num_classes=checkpoint['model_config']['output']['num_classes']
        ).to(self.device)
        
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model_config = checkpoint['model_config']
        self.training_config = checkpoint['training_config']
        
        logger.info(f"模型已从 {filepath} 加载")
    
    def plot_training_history(self, save_path: str = "visualization/training_history.png"):
        """绘制训练历史"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # 损失曲线
        axes[0, 0].plot(self.train_losses, label='Train Loss')
        if self.val_losses:
            axes[0, 0].plot(self.val_losses, label='Val Loss')
        axes[0, 0].set_title('Model Loss')
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Loss')
        axes[0, 0].legend()
        
        # 准确率曲线
        if self.train_metrics and 'accuracy' in self.train_metrics[0]:
            train_acc = [m['accuracy'] for m in self.train_metrics]
            axes[0, 1].plot(train_acc, label='Train Accuracy')
            
            if self.val_metrics:
                val_acc = [m['accuracy'] for m in self.val_metrics]
                axes[0, 1].plot(val_acc, label='Val Accuracy')
        
        axes[0, 1].set_title('Model Accuracy')
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('Accuracy')
        axes[0, 1].legend()
        
        # F1分数曲线
        if self.train_metrics and 'f1' in self.train_metrics[0]:
            train_f1 = [m['f1'] for m in self.train_metrics]
            axes[1, 0].plot(train_f1, label='Train F1')
            
            if self.val_metrics:
                val_f1 = [m['f1'] for m in self.val_metrics]
                axes[1, 0].plot(val_f1, label='Val F1')
        
        axes[1, 0].set_title('Model F1 Score')
        axes[1, 0].set_xlabel('Epoch')
        axes[1, 0].set_ylabel('F1 Score')
        axes[1, 0].legend()
        
        # AUC曲线
        if self.train_metrics and 'auc' in self.train_metrics[0]:
            train_auc = [m['auc'] for m in self.train_metrics]
            axes[1, 1].plot(train_auc, label='Train AUC')
            
            if self.val_metrics:
                val_auc = [m['auc'] for m in self.val_metrics]
                axes[1, 1].plot(val_auc, label='Val AUC')
        
        axes[1, 1].set_title('Model AUC')
        axes[1, 1].set_xlabel('Epoch')
        axes[1, 1].set_ylabel('AUC')
        axes[1, 1].legend()
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"训练历史图表已保存到 {save_path}")

if __name__ == "__main__":
    # 测试模型
    input_size = 50
    sequence_length = 12
    batch_size = 32
    
    # 创建随机数据
    X = np.random.randn(1000, sequence_length, input_size)
    y = np.random.randint(0, 2, 1000)
    
    # 创建训练器
    trainer = RiskModelTrainer()
    
    # 构建模型
    model = trainer.build_model(input_size)
    
    # 训练模型
    history = trainer.train(X[:800], y[:800], X[800:], y[800:])
    
    # 预测
    predictions = trainer.predict(X[800:])
    
    print(f"预测形状: {predictions.shape}")
    print(f"训练完成")
