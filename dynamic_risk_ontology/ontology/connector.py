"""
Neo4j 连接器和查询封装
"""
from typing import List, Dict, Any, Optional
from neo4j import GraphDatabase, Driver
from loguru import logger
from common.config import settings


class Neo4jConnector:
    """Neo4j 数据库连接器"""
    
    def __init__(self):
        self.driver: Optional[Driver] = None
        self._connect()
    
    def _connect(self):
        """建立连接"""
        try:
            self.driver = GraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
            )
            # 验证连接
            self.driver.verify_connectivity()
            logger.info(f"✅ 成功连接到 Neo4j: {settings.NEO4J_URI}")
        except Exception as e:
            logger.error(f"❌ 连接 Neo4j 失败: {e}")
            raise
    
    def close(self):
        """关闭连接"""
        if self.driver:
            self.driver.close()
            logger.info("Neo4j 连接已关闭")
    
    def execute_query(self, query: str, parameters: Dict[str, Any] = None) -> List[Dict]:
        """
        执行 Cypher 查询
        
        Args:
            query: Cypher 查询语句
            parameters: 查询参数
            
        Returns:
            查询结果列表
        """
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]
    
    def execute_write(self, query: str, parameters: Dict[str, Any] = None) -> Dict:
        """
        执行写入操作
        
        Args:
            query: Cypher 写入语句
            parameters: 参数
            
        Returns:
            执行结果
        """
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            summary = result.consume()
            return {
                "nodes_created": summary.counters.nodes_created,
                "relationships_created": summary.counters.relationships_created,
                "properties_set": summary.counters.properties_set
            }
    
    # === 节点操作 ===
    
    def create_node(self, label: str, properties: Dict[str, Any]) -> str:
        """
        创建节点
        
        Args:
            label: 节点标签
            properties: 节点属性
            
        Returns:
            节点ID
        """
        query = f"""
        CREATE (n:{label} $properties)
        RETURN n.id as id
        """
        result = self.execute_query(query, {"properties": properties})
        return result[0]["id"] if result else None
    
    def get_node(self, label: str, node_id: str) -> Optional[Dict]:
        """
        获取节点
        
        Args:
            label: 节点标签
            node_id: 节点ID
            
        Returns:
            节点数据
        """
        query = f"""
        MATCH (n:{label} {{id: $node_id}})
        RETURN n
        """
        result = self.execute_query(query, {"node_id": node_id})
        return dict(result[0]["n"]) if result else None
    
    def update_node(self, label: str, node_id: str, properties: Dict[str, Any]) -> bool:
        """
        更新节点属性
        
        Args:
            label: 节点标签
            node_id: 节点ID
            properties: 要更新的属性
            
        Returns:
            是否成功
        """
        query = f"""
        MATCH (n:{label} {{id: $node_id}})
        SET n += $properties
        RETURN n
        """
        result = self.execute_query(query, {"node_id": node_id, "properties": properties})
        return len(result) > 0
    
    def delete_node(self, label: str, node_id: str) -> bool:
        """
        删除节点（级联删除关系）
        
        Args:
            label: 节点标签
            node_id: 节点ID
            
        Returns:
            是否成功
        """
        query = f"""
        MATCH (n:{label} {{id: $node_id}})
        DETACH DELETE n
        """
        summary = self.execute_write(query, {"node_id": node_id})
        return summary.get("nodes_deleted", 0) > 0
    
    # === 关系操作 ===
    
    def create_relationship(
        self,
        from_label: str,
        from_id: str,
        rel_type: str,
        to_label: str,
        to_id: str,
        properties: Dict[str, Any] = None
    ) -> bool:
        """
        创建关系
        
        Args:
            from_label: 起始节点标签
            from_id: 起始节点ID
            rel_type: 关系类型
            to_label: 结束节点标签
            to_id: 结束节点ID
            properties: 关系属性
            
        Returns:
            是否成功
        """
        query = f"""
        MATCH (a:{from_label} {{id: $from_id}}), (b:{to_label} {{id: $to_id}})
        CREATE (a)-[r:{rel_type} $properties]->(b)
        RETURN r
        """
        result = self.execute_query(query, {
            "from_id": from_id,
            "to_id": to_id,
            "properties": properties or {}
        })
        return len(result) > 0
    
    # === 查询操作 ===
    
    def get_pending_events(self, limit: int = 100) -> List[Dict]:
        """
        获取待审核事件
        
        Args:
            limit: 返回数量限制
            
        Returns:
            待审核事件列表
        """
        query = """
        MATCH (e:Event {status: 'pending'})
        OPTIONAL MATCH (e)-[:ACTED_ON]->(entity:Entity)
        OPTIONAL MATCH (e)-[:ISSUED_BY]->(issuer:Issuer)
        OPTIONAL MATCH (e)-[:REFERENCES_DOC]->(doc:Document)
        RETURN e, 
               collect(DISTINCT entity) as affected_entities,
               issuer,
               collect(DISTINCT doc) as documents
        ORDER BY e.timestamp DESC
        LIMIT $limit
        """
        return self.execute_query(query, {"limit": limit})
    
    def get_entity_with_risks(self, entity_id: str) -> Dict:
        """
        获取实体及其风险
        
        Args:
            entity_id: 实体ID
            
        Returns:
            实体及风险数据
        """
        query = """
        MATCH (e:Entity {id: $entity_id, status: 'approved'})
        OPTIONAL MATCH (event:Event {status: 'approved'})-[impact:INFERRED_IMPACT_ON]->(e)
        RETURN e as entity,
               collect({
                   event: event,
                   risk_score: impact.risk_score,
                   inferred_amount: impact.inferred_amount,
                   logic_version: impact.logic_version,
                   timestamp: impact.timestamp
               }) as risks
        """
        result = self.execute_query(query, {"entity_id": entity_id})
        if not result:
            return None
        
        data = result[0]
        return {
            "entity": dict(data["entity"]),
            "risks": [r for r in data["risks"] if r["event"] is not None]
        }
    
    def approve_event(self, event_id: str, approved_by: str) -> bool:
        """
        批准事件（包括关联的节点和边）
        
        Args:
            event_id: 事件ID
            approved_by: 批准人
            
        Returns:
            是否成功
        """
        query = """
        MATCH (e:Event {id: $event_id})
        OPTIONAL MATCH (e)-[r1:ACTED_ON]->(entity:Entity)
        OPTIONAL MATCH (e)-[r2:ISSUED_BY]->(issuer:Issuer)
        OPTIONAL MATCH (e)-[r3:REFERENCES_DOC]->(doc:Document)
        
        SET e.status = 'approved',
            e.approved_by = $approved_by,
            e.updated_at = datetime()
        
        SET r1.status = 'approved', r1.approved_by = $approved_by
        SET r2.status = 'approved', r2.approved_by = $approved_by
        SET r3.status = 'approved', r3.approved_by = $approved_by
        
        // 如果实体/文档是pending状态，也一并批准
        FOREACH (n IN [entity, issuer, doc] |
            SET n.status = CASE WHEN n.status = 'pending' THEN 'approved' ELSE n.status END,
                n.approved_by = CASE WHEN n.status = 'pending' THEN $approved_by ELSE n.approved_by END
        )
        
        RETURN e
        """
        result = self.execute_query(query, {
            "event_id": event_id,
            "approved_by": approved_by
        })
        return len(result) > 0
    
    def get_entity_relationships(self, entity_id: str) -> List[Dict]:
        """
        获取实体的所有关系
        
        Args:
            entity_id: 实体ID
            
        Returns:
            关系列表
        """
        query = """
        MATCH (source:Entity {id: $entity_id, status: 'approved'})
              -[r:HAS_RELATIONSHIP {status: 'approved'}]->
              (target:Entity {status: 'approved'})
        RETURN source, r, target
        """
        return self.execute_query(query, {"entity_id": entity_id})
    
    def create_inference_result(
        self,
        event_id: str,
        entity_id: str,
        logic_version: str,
        risk_score: float,
        inferred_amount: Optional[float] = None,
        explanation: Optional[str] = None
    ) -> bool:
        """
        创建推演结果
        
        Args:
            event_id: 事件ID
            entity_id: 实体ID
            logic_version: 模型版本
            risk_score: 风险评分
            inferred_amount: 推演金额
            explanation: 解释
            
        Returns:
            是否成功
        """
        query = """
        MATCH (event:Event {id: $event_id}), (entity:Entity {id: $entity_id})
        CREATE (event)-[r:INFERRED_IMPACT_ON {
            logic_version: $logic_version,
            risk_score: $risk_score,
            inferred_amount: $inferred_amount,
            explanation: $explanation,
            timestamp: datetime(),
            inference_status: 'unseen',
            status: 'approved',
            created_by: 'inference_engine'
        }]->(entity)
        RETURN r
        """
        result = self.execute_query(query, {
            "event_id": event_id,
            "entity_id": entity_id,
            "logic_version": logic_version,
            "risk_score": risk_score,
            "inferred_amount": inferred_amount,
            "explanation": explanation
        })
        return len(result) > 0


# 全局单例
_connector: Optional[Neo4jConnector] = None


def get_neo4j_connector() -> Neo4jConnector:
    """获取 Neo4j 连接器单例"""
    global _connector
    if _connector is None:
        _connector = Neo4jConnector()
    return _connector
