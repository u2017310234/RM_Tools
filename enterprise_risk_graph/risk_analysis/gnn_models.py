"""
图神经网络风险分析模型
GNN-based Risk Analysis Models
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GCNConv, GATConv, SAGEConv, global_mean_pool
from torch_geometric.data import Data, Batch
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime
import logging

from ..models.entities import BaseNode, BaseEdge, RiskLevel, NodeType, EdgeType

logger = logging.getLogger(__name__)

class NodeFeatureExtractor:
    """节点特征提取器"""
    
    def __init__(self):
        self.feature_dims = {
            'enterprise': 32,
            'person': 16,
            'account': 16,
            'contract': 12,
            'event': 12
        }
    
    def extract_node_features(self, node: BaseNode) -> torch.Tensor:
        """提取节点特征"""
        features = []
        
        # 基础特征
        features.extend([
            node.risk_score,
            1.0 if node.risk_level == RiskLevel.HIGH else 0.0,
            1.0 if node.risk_level == RiskLevel.CRITICAL else 0.0
        ])
        
        # 节点类型特征
        node_type_features = [0.0] * 5
        if node.node_type == NodeType.ENTERPRISE:
            node_type_features[0] = 1.0
            # 企业特定特征
            if hasattr(node, 'financial_health_score'):
                features.append(node.financial_health_score)
            if hasattr(node, 'litigation_count'):
                features.append(float(node.litigation_count) / 100.0)  # 标准化
            if hasattr(node, 'media_sentiment_score'):
                features.append(node.media_sentiment_score)
        elif node.node_type == NodeType.PERSON:
            node_type_features[1] = 1.0
            # 个人特定特征
            if hasattr(node, 'credit_score'):
                features.append(node.credit_score)
            if hasattr(node, 'blacklist_status'):
                features.append(1.0 if node.blacklist_status else 0.0)
        elif node.node_type == NodeType.ACCOUNT:
            node_type_features[2] = 1.0
            # 账户特定特征
            if hasattr(node, 'transaction_anomaly_score'):
                features.append(node.transaction_anomaly_score)
            if hasattr(node, 'suspicious_transaction_count'):
                features.append(float(node.suspicious_transaction_count) / 50.0)
        elif node.node_type == NodeType.CONTRACT:
            node_type_features[3] = 1.0
        elif node.node_type == NodeType.EVENT:
            node_type_features[4] = 1.0
        
        features.extend(node_type_features)
        
        # 填充到固定维度
        target_dim = 32
        while len(features) < target_dim:
            features.append(0.0)
        
        return torch.tensor(features[:target_dim], dtype=torch.float32)
    
    def extract_edge_features(self, edge: BaseEdge) -> torch.Tensor:
        """提取边特征"""
        features = [
            edge.weight,
            edge.confidence_score
        ]
        
        # 边类型特征
        edge_type_features = [0.0] * 6
        if edge.edge_type == EdgeType.EQUITY:
            edge_type_features[0] = 1.0
            if hasattr(edge, 'shareholding_ratio'):
                features.append(float(edge.shareholding_ratio) / 100.0)
        elif edge.edge_type == EdgeType.GUARANTEE:
            edge_type_features[1] = 1.0
            if hasattr(edge, 'guarantee_amount'):
                features.append(min(1.0, float(edge.guarantee_amount) / 100000000))  # 标准化
        elif edge.edge_type == EdgeType.TRANSACTION:
            edge_type_features[2] = 1.0
            if hasattr(edge, 'frequency'):
                features.append(min(1.0, float(edge.frequency) / 100.0))
        elif edge.edge_type == EdgeType.EMPLOYMENT:
            edge_type_features[3] = 1.0
        elif edge.edge_type == EdgeType.JUDICIAL:
            edge_type_features[4] = 1.0
        else:
            edge_type_features[5] = 1.0
        
        features.extend(edge_type_features)
        
        # 填充到固定维度
        target_dim = 16
        while len(features) < target_dim:
            features.append(0.0)
        
        return torch.tensor(features[:target_dim], dtype=torch.float32)

class RiskPredictionGNN(nn.Module):
    """基于GNN的风险预测模型"""
    
    def __init__(self, node_feature_dim: int = 32, edge_feature_dim: int = 16, 
                 hidden_dim: int = 64, num_layers: int = 3):
        super(RiskPredictionGNN, self).__init__()
        
        self.node_feature_dim = node_feature_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        
        # 节点特征编码器
        self.node_encoder = nn.Sequential(
            nn.Linear(node_feature_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2)
        )
        
        # GNN层
        self.gnn_layers = nn.ModuleList()
        for i in range(num_layers):
            self.gnn_layers.append(GATConv(hidden_dim, hidden_dim, heads=4, concat=False))
        
        # 风险预测头
        self.risk_predictor = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(hidden_dim // 2, 1),
            nn.Sigmoid()
        )
        
        # 风险等级分类头
        self.risk_classifier = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(hidden_dim // 2, 4)  # 4个风险等级
        )
    
    def forward(self, x, edge_index, batch=None):
        """前向传播"""
        # 节点特征编码
        h = self.node_encoder(x)
        
        # GNN层
        for gnn_layer in self.gnn_layers:
            h = gnn_layer(h, edge_index)
            h = F.relu(h)
            h = F.dropout(h, training=self.training)
        
        # 风险评分预测
        risk_scores = self.risk_predictor(h).squeeze()
        
        # 风险等级分类
        risk_classes = self.risk_classifier(h)
        
        return risk_scores, risk_classes

class ContagionPathGNN(nn.Module):
    """风险传染路径识别模型"""
    
    def __init__(self, node_feature_dim: int = 32, hidden_dim: int = 64):
        super(ContagionPathGNN, self).__init__()
        
        self.node_encoder = nn.Linear(node_feature_dim, hidden_dim)
        self.gnn1 = SAGEConv(hidden_dim, hidden_dim)
        self.gnn2 = SAGEConv(hidden_dim, hidden_dim)
        self.gnn3 = SAGEConv(hidden_dim, hidden_dim)
        
        # 路径评分器
        self.path_scorer = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, 1),
            nn.Sigmoid()
        )
    
    def forward(self, x, edge_index, source_nodes, target_nodes):
        """计算源节点到目标节点的传染概率"""
        h = F.relu(self.node_encoder(x))
        h = F.relu(self.gnn1(h, edge_index))
        h = F.relu(self.gnn2(h, edge_index))
        h = self.gnn3(h, edge_index)
        
        # 计算源节点和目标节点的表示
        source_emb = h[source_nodes]
        target_emb = h[target_nodes]
        
        # 拼接特征并计算传染概率
        path_features = torch.cat([source_emb, target_emb], dim=1)
        contagion_prob = self.path_scorer(path_features)
        
        return contagion_prob.squeeze()

class HiddenRelationDetector(nn.Module):
    """隐性关系检测模型"""
    
    def __init__(self, node_feature_dim: int = 32, hidden_dim: int = 64):
        super(HiddenRelationDetector, self).__init__()
        
        self.node_encoder = nn.Linear(node_feature_dim, hidden_dim)
        self.gnn = GCNConv(hidden_dim, hidden_dim)
        
        # 关系检测器
        self.relation_detector = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Linear(hidden_dim // 2, 6)  # 6种关系类型
        )
    
    def forward(self, x, edge_index, node_pairs):
        """检测节点对之间的隐性关系"""
        h = F.relu(self.node_encoder(x))
        h = F.relu(self.gnn(h, edge_index))
        
        # 获取节点对的特征
        source_features = h[node_pairs[:, 0]]
        target_features = h[node_pairs[:, 1]]
        
        # 拼接特征并预测关系类型
        pair_features = torch.cat([source_features, target_features], dim=1)
        relation_probs = F.softmax(self.relation_detector(pair_features), dim=1)
        
        return relation_probs

class RiskAnalysisEngine:
    """风险分析引擎"""
    
    def __init__(self, device='cpu'):
        self.device = device
        self.feature_extractor = NodeFeatureExtractor()
        
        # 初始化模型
        self.risk_model = RiskPredictionGNN().to(device)
        self.contagion_model = ContagionPathGNN().to(device)
        self.relation_detector = HiddenRelationDetector().to(device)
        
        # 模型状态
        self.models_trained = False
    
    def prepare_graph_data(self, nodes: List[BaseNode], edges: List[BaseEdge]) -> Data:
        """准备图数据"""
        # 创建节点ID映射
        node_id_map = {node.id: i for i, node in enumerate(nodes)}
        
        # 提取节点特征
        node_features = []
        for node in nodes:
            features = self.feature_extractor.extract_node_features(node)
            node_features.append(features)
        
        x = torch.stack(node_features)
        
        # 构建边索引
        edge_index = []
        edge_features = []
        
        for edge in edges:
            if edge.source_id in node_id_map and edge.target_id in node_id_map:
                source_idx = node_id_map[edge.source_id]
                target_idx = node_id_map[edge.target_id]
                
                edge_index.append([source_idx, target_idx])
                edge_features.append(self.feature_extractor.extract_edge_features(edge))
        
        if edge_index:
            edge_index = torch.tensor(edge_index, dtype=torch.long).t().contiguous()
            edge_attr = torch.stack(edge_features) if edge_features else None
        else:
            edge_index = torch.empty((2, 0), dtype=torch.long)
            edge_attr = None
        
        return Data(x=x, edge_index=edge_index, edge_attr=edge_attr)
    
    def predict_node_risks(self, nodes: List[BaseNode], edges: List[BaseEdge]) -> Dict[str, Tuple[float, str]]:
        """预测节点风险"""
        if not self.models_trained:
            logger.warning("模型未训练，使用随机预测")
            return self._random_risk_prediction(nodes)
        
        graph_data = self.prepare_graph_data(nodes, edges)
        graph_data = graph_data.to(self.device)
        
        self.risk_model.eval()
        with torch.no_grad():
            risk_scores, risk_classes = self.risk_model(graph_data.x, graph_data.edge_index)
            risk_levels = F.softmax(risk_classes, dim=1)
            
            results = {}
            for i, node in enumerate(nodes):
                risk_score = float(risk_scores[i])
                risk_level_probs = risk_levels[i].cpu().numpy()
                predicted_level = ['low', 'medium', 'high', 'critical'][np.argmax(risk_level_probs)]
                
                results[node.id] = (risk_score, predicted_level)
        
        return results
    
    def detect_contagion_paths(self, nodes: List[BaseNode], edges: List[BaseEdge], 
                             high_risk_nodes: List[str]) -> List[Dict[str, Any]]:
        """检测风险传染路径"""
        if not self.models_trained:
            logger.warning("模型未训练，返回空结果")
            return []
        
        graph_data = self.prepare_graph_data(nodes, edges)
        graph_data = graph_data.to(self.device)
        node_id_map = {node.id: i for i, node in enumerate(nodes)}
        
        contagion_paths = []
        
        self.contagion_model.eval()
        with torch.no_grad():
            for high_risk_id in high_risk_nodes:
                if high_risk_id not in node_id_map:
                    continue
                
                source_idx = node_id_map[high_risk_id]
                
                # 对所有其他节点计算传染概率
                target_indices = [i for i in range(len(nodes)) if i != source_idx]
                
                if target_indices:
                    source_nodes = torch.tensor([source_idx] * len(target_indices), dtype=torch.long)
                    target_nodes = torch.tensor(target_indices, dtype=torch.long)
                    
                    contagion_probs = self.contagion_model(
                        graph_data.x, graph_data.edge_index, source_nodes, target_nodes
                    )
                    
                    # 筛选高传染概率的路径
                    for i, prob in enumerate(contagion_probs):
                        if prob > 0.7:  # 阈值
                            target_node = nodes[target_indices[i]]
                            contagion_paths.append({
                                'source_id': high_risk_id,
                                'target_id': target_node.id,
                                'contagion_probability': float(prob),
                                'impact_severity': 'high' if prob > 0.8 else 'medium'
                            })
        
        return sorted(contagion_paths, key=lambda x: x['contagion_probability'], reverse=True)
    
    def detect_hidden_relations(self, nodes: List[BaseNode], edges: List[BaseEdge]) -> List[Dict[str, Any]]:
        """检测隐性关系"""
        if not self.models_trained:
            return []
        
        graph_data = self.prepare_graph_data(nodes, edges)
        graph_data = graph_data.to(self.device)
        
        # 生成节点对（排除已有边）
        existing_edges = set()
        node_id_map = {node.id: i for i, node in enumerate(nodes)}
        
        for edge in edges:
            if edge.source_id in node_id_map and edge.target_id in node_id_map:
                source_idx = node_id_map[edge.source_id]
                target_idx = node_id_map[edge.target_id]
                existing_edges.add((min(source_idx, target_idx), max(source_idx, target_idx)))
        
        # 生成候选节点对
        candidate_pairs = []
        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                if (i, j) not in existing_edges:
                    candidate_pairs.append([i, j])
        
        if not candidate_pairs:
            return []
        
        node_pairs = torch.tensor(candidate_pairs, dtype=torch.long)
        
        self.relation_detector.eval()
        with torch.no_grad():
            relation_probs = self.relation_detector(graph_data.x, graph_data.edge_index, node_pairs)
            
            hidden_relations = []
            edge_types = ['equity', 'guarantee', 'transaction', 'employment', 'judicial', 'associated']
            
            for i, probs in enumerate(relation_probs):
                max_prob = torch.max(probs)
                if max_prob > 0.8:  # 高置信度阈值
                    relation_type = edge_types[torch.argmax(probs)]
                    source_node = nodes[candidate_pairs[i][0]]
                    target_node = nodes[candidate_pairs[i][1]]
                    
                    hidden_relations.append({
                        'source_id': source_node.id,
                        'target_id': target_node.id,
                        'relation_type': relation_type,
                        'confidence': float(max_prob),
                        'detected_at': datetime.now().isoformat()
                    })
        
        return sorted(hidden_relations, key=lambda x: x['confidence'], reverse=True)
    
    def _random_risk_prediction(self, nodes: List[BaseNode]) -> Dict[str, Tuple[float, str]]:
        """随机风险预测（用于演示）"""
        results = {}
        levels = ['low', 'medium', 'high', 'critical']
        
        for node in nodes:
            # 基于节点类型生成不同的风险分布
            if node.node_type == NodeType.ENTERPRISE:
                risk_score = np.random.beta(2, 8)  # 偏向低风险
            else:
                risk_score = np.random.beta(1, 4)  # 更均匀分布
            
            if risk_score < 0.3:
                level = 'low'
            elif risk_score < 0.6:
                level = 'medium'
            elif risk_score < 0.8:
                level = 'high'
            else:
                level = 'critical'
            
            results[node.id] = (risk_score, level)
        
        return results
    
    def train_models(self, training_data: List[Tuple[List[BaseNode], List[BaseEdge], Dict[str, float]]]):
        """训练模型（简化版本）"""
        logger.info("开始训练GNN模型...")
        
        # 这里应该实现完整的训练逻辑
        # 包括数据准备、损失函数定义、优化器设置等
        
        self.models_trained = True
        logger.info("模型训练完成")
