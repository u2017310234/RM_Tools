"""
数据摄入服务（示例骨架）
"""
import os
import json
import uuid
import hashlib
import pika
from loguru import logger

from ontology.connector import get_neo4j_connector
# from langchain.llms import OpenAI  # 佔位：實際接入 LLM
# from langchain.prompts import PromptTemplate

class IngestionService:
    def __init__(self):
        self.neo4j = get_neo4j_connector()

    def ingest_text(self, text: str, source_url: str = None):
        """
        摄入非结构化文本（核心流程）
        1. 调用 LLM 提取 Event, Entity, Document, Issuer 节点及关系
        2. 将节点和边写入本体（status='pending'）
        3. 发送消息到 review_queue
        """
        logger.info(f"📥 摄入文本: {text[:100]}...")

        # === 步骤1: 调用 LLM (占位实现) ===
        extracted = self._llm_extract(text, source_url)

        # === 步骤2: 写入本体（所有 status='pending'） ===
        event_id = self._create_event_node(extracted)

        # === 步骤3: 发送到 review_queue ===
        self._notify_review_queue(event_id)

        logger.info(f"✅ 摄入完成: Event ID = {event_id}")
        return event_id

    def _llm_extract(self, text: str, source_url: str):
        """
        调用 LLM 提取结构化信息（占位）
        实际应使用 LangChain + function calling
        """
        # 占位：假设返回固定结构
        doc_id = f"Doc_{uuid.uuid4().hex[:8]}"
        event_id = f"Event_{uuid.uuid4().hex[:8]}"
        entity_id = f"Entity_{uuid.uuid4().hex[:8]}"
        issuer_id = f"Issuer_001"  # 假设已存在

        return {
            "event": {
                "id": event_id,
                "event_type": "盈利预警",
                "title": "XX公司发布盈利预警",
                "description": text[:200],
                "timestamp": "2025-11-01T10:00:00",
                "source_url": source_url,
            },
            "document": {
                "id": doc_id,
                "doc_type": "HTML",
                "url": source_url,
                "hash": hashlib.md5(text.encode()).hexdigest(),
                "processed_text": text,
            },
            "entity": {
                "id": entity_id,
                "name": "XX公司",
                "entity_type": "关联方",
            },
            "issuer": {
                "id": issuer_id,
                "name": "财经新闻社",
                "issuer_type": "新闻媒体",
            },
        }

    def _create_event_node(self, extracted):
        """写入事件及相关节点（status='pending'）"""
        conn = self.neo4j

        # 创建 Document
        doc = extracted["document"]
        doc["status"] = "pending"
        doc["created_by"] = "llm_ingestor_v1"
        conn.create_node("Document", doc)

        # 创建 Entity（或更新）
        entity = extracted["entity"]
        entity["status"] = "pending"
        entity["created_by"] = "llm_ingestor_v1"
        existing = conn.get_node("Entity", entity["id"])
        if not existing:
            conn.create_node("Entity", entity)

        # 创建 Issuer（或使用已有）
        issuer = extracted["issuer"]
        existing_issuer = conn.get_node("Issuer", issuer["id"])
        if not existing_issuer:
            issuer["status"] = "approved"  # 发布方通常预先批准
            issuer["created_by"] = "system"
            conn.create_node("Issuer", issuer)

        # 创建 Event
        event = extracted["event"]
        event["status"] = "pending"
        event["created_by"] = "llm_ingestor_v1"
        conn.create_node("Event", event)

        # 创建关系
        conn.create_relationship("Event", event["id"], "ACTED_ON", "Entity", entity["id"], {"status": "pending"})
        conn.create_relationship("Event", event["id"], "ISSUED_BY", "Issuer", issuer["id"], {"status": "pending"})
        conn.create_relationship("Event", event["id"], "REFERENCES_DOC", "Document", doc["id"], {"status": "pending"})

        return event["id"]

    def _notify_review_queue(self, event_id: str):
        """发送消息到 review_queue"""
        try:
            rabbit_url = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
            params = pika.URLParameters(rabbit_url)
            connection = pika.BlockingConnection(params)
            channel = connection.channel()
            channel.queue_declare(queue="review_queue", durable=True)
            payload = json.dumps({"eventId": event_id})
            channel.basic_publish(exchange="", routing_key="review_queue", body=payload)
            connection.close()
            logger.info(f"📨 已发送到 review_queue: {event_id}")
        except Exception as e:
            logger.error(f"❌ 发送 review_queue 失败: {e}")


if __name__ == "__main__":
    # 示例运行
    service = IngestionService()
    service.ingest_text(
        text="XX公司发布盈利预警，预计2024年度亏损5000万元。",
        source_url="https://example.com/news/123"
    )
