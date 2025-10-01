"""
图谱存储层
Graph Storage Layer for Enterprise Risk Graph System
"""

import json
import sqlite3
import pickle
from typing import Dict, List, Optional, Tuple, Any, Set
from datetime import datetime
from abc import ABC, abstractmethod
import logging

from ..models.entities import (
    BaseNode, BaseEdge, Enterprise, Person, BankAccount, Contract, RiskEvent,
    EquityRelation, GuaranteeRelation, TransactionRelation, EmploymentRelation,
    JudicialRelation, NodeType, EdgeType, GraphQueryResult
)

logger = logging.getLogger(__name__)

class GraphStore(ABC):
    """图存储抽象基类"""
    
    @abstractmethod
    def add_node(self, node: BaseNode) -> bool:
        """添加节点"""
        pass
    
    @abstractmethod
    def add_edge(self, edge: BaseEdge) -> bool:
        """添加边"""
        pass
    
    @abstractmethod
    def get_node(self, node_id: str) -> Optional[BaseNode]:
        """获取节点"""
        pass
    
    @abstractmethod
    def get_neighbors(self, node_id: str, edge_types: Optional[List[EdgeType]] = None) -> List[BaseNode]:
        """获取邻居节点"""
        pass
    
    @abstractmethod
    def find_path(self, source_id: str, target_id: str, max_depth: int = 5) -> List[List[str]]:
        """查找路径"""
        pass
    
    @abstractmethod
    def query_subgraph(self, center_id: str, depth: int = 2) -> GraphQueryResult:
        """查询子图"""
        pass

class SQLiteGraphStore(GraphStore):
    """基于SQLite的图存储实现"""
    
    def __init__(self, db_path: str = "enterprise_risk_graph.db"):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """初始化数据库"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 创建节点表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS nodes (
                    id TEXT PRIMARY KEY,
                    node_type TEXT NOT NULL,
                    name TEXT NOT NULL,
                    properties TEXT,
                    risk_score REAL DEFAULT 0.0,
                    risk_level TEXT DEFAULT 'low',
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP
                )
            """)
            
            # 创建边表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS edges (
                    id TEXT PRIMARY KEY,
                    source_id TEXT NOT NULL,
                    target_id TEXT NOT NULL,
                    edge_type TEXT NOT NULL,
                    weight REAL NOT NULL,
                    properties TEXT,
                    confidence_score REAL DEFAULT 1.0,
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP,
                    FOREIGN KEY (source_id) REFERENCES nodes (id),
                    FOREIGN KEY (target_id) REFERENCES nodes (id)
                )
            """)
            
            # 创建索引
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_nodes_type ON nodes (node_type)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_edges_source ON edges (source_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_edges_target ON edges (target_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_edges_type ON edges (edge_type)")
            
            conn.commit()
    
    def add_node(self, node: BaseNode) -> bool:
        """添加节点"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO nodes 
                    (id, node_type, name, properties, risk_score, risk_level, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    node.id,
                    node.node_type.value,
                    node.name,
                    json.dumps(node.properties),
                    node.risk_score,
                    node.risk_level.value,
                    node.created_at.isoformat(),
                    node.updated_at.isoformat()
                ))
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"添加节点失败: {e}")
            return False
    
    def add_edge(self, edge: BaseEdge) -> bool:
        """添加边"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                edge_id = f"{edge.source_id}_{edge.target_id}_{edge.edge_type.value}"
                cursor.execute("""
                    INSERT OR REPLACE INTO edges 
                    (id, source_id, target_id, edge_type, weight, properties, confidence_score, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    edge_id,
                    edge.source_id,
                    edge.target_id,
                    edge.edge_type.value,
                    edge.weight,
                    json.dumps(edge.properties),
                    edge.confidence_score,
                    edge.created_at.isoformat(),
                    edge.updated_at.isoformat()
                ))
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"添加边失败: {e}")
            return False
    
    def get_node(self, node_id: str) -> Optional[BaseNode]:
        """获取节点"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM nodes WHERE id = ?", (node_id,))
                row = cursor.fetchone()
                
                if row:
                    return self._row_to_node(row)
                return None
        except Exception as e:
            logger.error(f"获取节点失败: {e}")
            return None
    
    def get_neighbors(self, node_id: str, edge_types: Optional[List[EdgeType]] = None) -> List[BaseNode]:
        """获取邻居节点"""
        neighbors = []
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # 构建查询条件
                where_clause = "WHERE (e.source_id = ? OR e.target_id = ?)"
                params = [node_id, node_id]
                
                if edge_types:
                    edge_type_values = [et.value for et in edge_types]
                    where_clause += f" AND e.edge_type IN ({','.join(['?' for _ in edge_type_values])})"
                    params.extend(edge_type_values)
                
                query = f"""
                    SELECT DISTINCT n.* FROM nodes n
                    JOIN edges e ON (n.id = e.source_id OR n.id = e.target_id)
                    {where_clause} AND n.id != ?
                """
                params.append(node_id)
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                for row in rows:
                    node = self._row_to_node(row)
                    if node:
                        neighbors.append(node)
                        
        except Exception as e:
            logger.error(f"获取邻居节点失败: {e}")
            
        return neighbors
    
    def find_path(self, source_id: str, target_id: str, max_depth: int = 5) -> List[List[str]]:
        """使用BFS查找路径"""
        paths = []
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # 获取所有边的邻接列表
                cursor.execute("SELECT source_id, target_id FROM edges")
                edges = cursor.fetchall()
                
                # 构建邻接图
                graph = {}
                for source, target in edges:
                    if source not in graph:
                        graph[source] = []
                    if target not in graph:
                        graph[target] = []
                    graph[source].append(target)
                    graph[target].append(source)  # 无向图
                
                # BFS寻路
                queue = [(source_id, [source_id])]
                visited = set()
                
                while queue and len(paths) < 10:  # 限制返回路径数量
                    current, path = queue.pop(0)
                    
                    if current == target_id:
                        paths.append(path)
                        continue
                    
                    if len(path) >= max_depth:
                        continue
                    
                    if current in visited:
                        continue
                    
                    visited.add(current)
                    
                    for neighbor in graph.get(current, []):
                        if neighbor not in path:  # 避免环路
                            queue.append((neighbor, path + [neighbor]))
                            
        except Exception as e:
            logger.error(f"查找路径失败: {e}")
            
        return paths
    
    def query_subgraph(self, center_id: str, depth: int = 2) -> GraphQueryResult:
        """查询以指定节点为中心的子图"""
        start_time = datetime.now()
        nodes = []
        edges = []
        visited_nodes = set()
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # BFS遍历获取子图
                queue = [(center_id, 0)]
                
                while queue:
                    node_id, current_depth = queue.pop(0)
                    
                    if node_id in visited_nodes or current_depth > depth:
                        continue
                    
                    visited_nodes.add(node_id)
                    
                    # 获取节点
                    node = self.get_node(node_id)
                    if node:
                        nodes.append(node)
                    
                    # 获取相关边和邻居节点
                    cursor.execute("""
                        SELECT * FROM edges 
                        WHERE source_id = ? OR target_id = ?
                    """, (node_id, node_id))
                    
                    edge_rows = cursor.fetchall()
                    for edge_row in edge_rows:
                        edge = self._row_to_edge(edge_row)
                        if edge and edge not in edges:
                            edges.append(edge)
                        
                        # 添加邻居节点到队列
                        neighbor_id = edge_row[2] if edge_row[1] == node_id else edge_row[1]
                        if neighbor_id not in visited_nodes and current_depth < depth:
                            queue.append((neighbor_id, current_depth + 1))
                
                query_time = (datetime.now() - start_time).total_seconds()
                
                return GraphQueryResult(
                    nodes=nodes,
                    edges=edges,
                    total_nodes=len(nodes),
                    total_edges=len(edges),
                    query_time=query_time
                )
                
        except Exception as e:
            logger.error(f"查询子图失败: {e}")
            return GraphQueryResult([], [], 0, 0, 0.0)
    
    def _row_to_node(self, row) -> Optional[BaseNode]:
        """将数据库行转换为节点对象"""
        try:
            node_type = NodeType(row[1])
            properties = json.loads(row[3]) if row[3] else {}
            
            # 根据节点类型创建相应的节点对象
            if node_type == NodeType.ENTERPRISE:
                return Enterprise(
                    id=row[0],
                    name=row[2],
                    unified_social_credit_code=properties.get("unified_social_credit_code", ""),
                    registered_capital=properties.get("registered_capital"),
                    created_at=datetime.fromisoformat(row[6]),
                    updated_at=datetime.fromisoformat(row[7]),
                    properties=properties,
                    risk_score=row[4],
                    risk_level=row[5]
                )
            elif node_type == NodeType.PERSON:
                return Person(
                    id=row[0],
                    name=row[2],
                    created_at=datetime.fromisoformat(row[6]),
                    updated_at=datetime.fromisoformat(row[7]),
                    properties=properties,
                    risk_score=row[4],
                    risk_level=row[5]
                )
            # 其他节点类型的处理...
            
        except Exception as e:
            logger.error(f"转换节点失败: {e}")
            return None
    
    def _row_to_edge(self, row) -> Optional[BaseEdge]:
        """将数据库行转换为边对象"""
        try:
            edge_type = EdgeType(row[3])
            properties = json.loads(row[5]) if row[5] else {}
            
            # 根据边类型创建相应的边对象
            if edge_type == EdgeType.EQUITY:
                return EquityRelation(
                    source_id=row[1],
                    target_id=row[2],
                    weight=row[4],
                    shareholding_ratio=properties.get("shareholding_ratio", 0),
                    created_at=datetime.fromisoformat(row[7]),
                    updated_at=datetime.fromisoformat(row[8]),
                    properties=properties,
                    confidence_score=row[6]
                )
            # 其他边类型的处理...
            
        except Exception as e:
            logger.error(f"转换边失败: {e}")
            return None

class GraphManager:
    """图管理器 - 提供高级图操作接口"""
    
    def __init__(self, graph_store: GraphStore):
        self.store = graph_store
    
    def build_graph(self, nodes: List[BaseNode], edges: List[BaseEdge]) -> bool:
        """构建图"""
        try:
            # 添加所有节点
            for node in nodes:
                self.store.add_node(node)
            
            # 添加所有边
            for edge in edges:
                self.store.add_edge(edge)
            
            logger.info(f"成功构建图: {len(nodes)} 个节点, {len(edges)} 条边")
            return True
            
        except Exception as e:
            logger.error(f"构建图失败: {e}")
            return False
    
    def get_enterprise_network(self, enterprise_id: str, depth: int = 3) -> GraphQueryResult:
        """获取企业关系网络"""
        return self.store.query_subgraph(enterprise_id, depth)
    
    def find_risk_contagion_paths(self, high_risk_entity_id: str, max_depth: int = 4) -> List[List[str]]:
        """查找风险传染路径"""
        # 获取所有低风险节点
        # 简化实现：这里应该从数据库查询低风险节点
        target_entities = ["target_entity_1", "target_entity_2"]
        
        all_paths = []
        for target in target_entities:
            paths = self.store.find_path(high_risk_entity_id, target, max_depth)
            all_paths.extend(paths)
        
        return all_paths
    
    def get_graph_statistics(self) -> Dict[str, Any]:
        """获取图统计信息"""
        # 这里应该实现图的统计分析
        return {
            "total_nodes": 0,
            "total_edges": 0,
            "node_type_distribution": {},
            "edge_type_distribution": {},
            "avg_node_degree": 0.0
        }
