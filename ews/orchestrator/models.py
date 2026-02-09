"""
Data models for Orchestrator
"""
from datetime import datetime
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class RawEvent(BaseModel):
    """Input: Raw event from external sources"""
    source: str = Field(..., description="Event source, e.g., 'external_news', 'internal_monitor'")
    timestamp: str = Field(..., description="ISO 8601 timestamp")
    content: str = Field(..., description="Raw event content/description")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class RoutedEvent(BaseModel):
    """Output: Event classified and routed to a specific playbook"""
    customer_id: str = Field(..., description="Customer ID")
    trigger_event_summary: str = Field(..., description="Brief summary of trigger event")
    playbook_id: str = Field(..., description="ID of the playbook to execute, e.g., 'playbook_4_legal'")
    raw_content: str = Field(..., description="Original raw content")
    confidence_score: Optional[float] = Field(None, description="Classification confidence (0-1)")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), description="Routing timestamp")
