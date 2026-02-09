from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Any
import json

from ontology.connector import get_neo4j_connector
import pika
import os

router = APIRouter()


@router.get("/pending_events")
def get_pending_events(limit: int = 100):
    """返回所有 status='pending' 的事件及其關聯"""
    conn = get_neo4j_connector()
    events = conn.get_pending_events(limit=limit)
    return events


class ApproveResponse(BaseModel):
    success: bool
    event_id: str


@router.post("/approve_event/{event_id}")
def approve_event(event_id: str, approved_by: str = "system") -> ApproveResponse:
    """批准事件，並向 inference_queue 發送觸發消息"""
    conn = get_neo4j_connector()
    ok = conn.approve_event(event_id=event_id, approved_by=approved_by)
    if not ok:
        raise HTTPException(status_code=500, detail="approve failed")

    # 推送到 inference_queue (RabbitMQ)
    try:
        rabbit_url = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
        params = pika.URLParameters(rabbit_url)
        connection = pika.BlockingConnection(params)
        channel = connection.channel()
        channel.queue_declare(queue="inference_queue", durable=True)
        payload = json.dumps({"eventId": event_id, "approvedBy": approved_by})
        channel.basic_publish(exchange="", routing_key="inference_queue", body=payload)
        connection.close()
    except Exception as e:
        # 记录错误，但批准已经写入 DB
        print(f"警告: 推送 inference_queue 失败: {e}")

    return ApproveResponse(success=True, event_id=event_id)


@router.post("/reject_event/{event_id}")
def reject_event(event_id: str, rejected_by: str = "system"):
    conn = get_neo4j_connector()
    ok = conn.update_node("Event", event_id, {"status": "rejected", "approved_by": rejected_by})
    if not ok:
        raise HTTPException(status_code=500, detail="reject failed")
    return {"success": True, "event_id": event_id}
