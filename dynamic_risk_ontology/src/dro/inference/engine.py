"""
推演引擎 (Celery 任务调度器)
监听 inference_queue 消息，调度风险模型并写回推演结果
"""
import os
import json
import pika
from celery import Celery
from loguru import logger

from ontology.connector import get_neo4j_connector
from .models.guarantee_risk import GuaranteeRiskModel
from .models.equity_risk import EquityRiskModel

# Celery app
celery_app = Celery(
    "inference_engine",
    broker=os.getenv("CELERY_BROKER_URL", "amqp://guest:guest@localhost:5672/"),
    backend=os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/1"),
)


# 模型注册表（硬编码示例，可改为读取 JSON 文件）
MODEL_REGISTRY = {
    "担保": [GuaranteeRiskModel],
    "股权穿透": [EquityRiskModel],
}


@celery_app.task(name="inference.process_event")
def process_event_task(event_id: str, approved_by: str):
    """
    推演任务：处理已批准的事件
    1. 查询事件及其关联实体
    2. 遍历关系，调度注册的模型
    3. 写回推演结果
    """
    logger.info(f"🔍 处理推演: Event ID = {event_id}")
    conn = get_neo4j_connector()

    # 获取事件详情
    event_data = conn.get_node("Event", event_id)
    if not event_data or event_data.get("status") != "approved":
        logger.warning(f"⚠️ 事件未批准或不存在: {event_id}")
        return

    # 获取事件影响的源实体（ACTED_ON）
    query = """
    MATCH (e:Event {id: $event_id})-[:ACTED_ON]->(source:Entity {status: 'approved'})
    RETURN source
    """
    results = conn.execute_query(query, {"event_id": event_id})
    if not results:
        logger.warning(f"⚠️ 事件未关联任何实体: {event_id}")
        return

    source_entity = results[0]["source"]
    source_id = source_entity["id"]

    # 获取源实体的所有关系
    relationships = conn.get_entity_relationships(source_id)
    logger.info(f"📊 找到 {len(relationships)} 条关系")

    # 遍历关系，调度模型
    for rel_data in relationships:
        r = rel_data["r"]
        target_entity = rel_data["target"]
        rel_type = r.get("relationship_type")

        if rel_type not in MODEL_REGISTRY:
            logger.warning(f"⚠️ 未注册模型: {rel_type}")
            continue

        # 调用所有注册的模型
        for ModelClass in MODEL_REGISTRY[rel_type]:
            model = ModelClass()
            try:
                result = model.calculate(r, source_entity, target_entity)
                logger.info(f"✅ 模型计算完成: {model.version} -> {result}")

                # 写回推演结果
                conn.create_inference_result(
                    event_id=event_id,
                    entity_id=target_entity["id"],
                    logic_version=model.version,
                    risk_score=result["risk_score"],
                    inferred_amount=result.get("inferred_amount"),
                    explanation=result.get("explanation"),
                )
            except Exception as e:
                logger.error(f"❌ 模型计算失败: {model.version}, {e}")

    logger.info(f"🎉 推演完成: {event_id}")


def start_inference_worker():
    """
    启动推演引擎 worker，监听 inference_queue
    """
    logger.info("🚀 推演引擎启动")

    rabbit_url = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
    params = pika.URLParameters(rabbit_url)
    connection = pika.BlockingConnection(params)
    channel = connection.channel()
    channel.queue_declare(queue="inference_queue", durable=True)

    def callback(ch, method, properties, body):
        try:
            message = json.loads(body)
            event_id = message["eventId"]
            approved_by = message.get("approvedBy", "system")

            # 调用 Celery 任务
            process_event_task.delay(event_id, approved_by)

            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            logger.error(f"❌ 处理消息失败: {e}")
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

    channel.basic_consume(queue="inference_queue", on_message_callback=callback)
    logger.info("👂 监听 inference_queue...")
    channel.start_consuming()


if __name__ == "__main__":
    start_inference_worker()
