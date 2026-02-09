from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import date
from ontology.connector import get_neo4j_connector
import uuid

router = APIRouter()


class CreateTaskRequest(BaseModel):
    title: str
    description: Optional[str] = None
    about_event_id: str
    assignee_id: str
    due_date: Optional[date] = None


@router.post("/task")
def create_task(req: CreateTaskRequest):
    conn = get_neo4j_connector()
    task_id = f"Task_{uuid.uuid4().hex[:8]}"
    properties = {
        "id": task_id,
        "title": req.title,
        "description": req.description or "",
        "task_status": "open",
        "status": "approved",
        "created_by": "api",
        "due_date": req.due_date.isoformat() if req.due_date else None,
    }
    conn.create_node("Task", properties)
    conn.create_relationship("Task", task_id, "IS_ABOUT", "Event", req.about_event_id)
    conn.create_relationship("Task", task_id, "ASSIGNED_TO", "User", req.assignee_id)
    return {"task_id": task_id}


@router.get("/user/{user_id}/tasks")
def get_user_tasks(user_id: str):
    conn = get_neo4j_connector()
    query = """
    MATCH (u:User {id: $user_id})<-[:ASSIGNED_TO]-(t:Task {task_status: 'open'})
    OPTIONAL MATCH (t)-[:IS_ABOUT]->(e:Event)
    RETURN t, e
    ORDER BY t.created_date DESC
    """
    tasks = conn.execute_query(query, {"user_id": user_id})
    return tasks


@router.put("/task/{task_id}/status")
def update_task_status(task_id: str, status: str):
    conn = get_neo4j_connector()
    ok = conn.update_node("Task", task_id, {"task_status": status})
    if not ok:
        raise HTTPException(status_code=404, detail="task not found")
    return {"task_id": task_id, "status": status}
