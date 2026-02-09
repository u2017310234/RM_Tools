"""
FR 5: Risk Report Output Schema

This module defines the standardized output format for all risk analysis reports.
"""
import uuid
from datetime import datetime
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    """Risk severity levels"""
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    INFO = "Info"


class RiskReport(BaseModel):
    """
    Standardized risk analysis report output
    
    This is the final output from the AgentExecutor after completing
    the ReAct loop and analyzing the event.
    """
    report_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Unique report identifier"
    )
    
    customer_id: str = Field(
        ...,
        description="Customer/entity ID"
    )
    
    timestamp: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat(),
        description="Report generation timestamp (ISO 8601)"
    )
    
    trigger_event_summary: str = Field(
        ...,
        description="Brief summary of the trigger event"
    )
    
    playbook_used: str = Field(
        ...,
        description="ID of the playbook used for analysis (e.g., 'playbook_4_legal')"
    )
    
    risk_level: RiskLevel = Field(
        ...,
        description="Overall risk level assessment"
    )
    
    analysis_summary: str = Field(
        ...,
        description="AI Agent's final assessment summary (1-2 sentences)"
    )
    
    detailed_reasoning: str = Field(
        ...,
        description="Detailed reasoning process based on SOP chain-of-thought steps"
    )
    
    key_facts_found: List[str] = Field(
        default_factory=list,
        description="List of key facts discovered by AI Agent through tool calls"
    )
    
    suggested_actions: List[str] = Field(
        default_factory=list,
        description="Recommended next steps for risk managers"
    )
    
    # Optional fields for additional context
    tools_used: Optional[List[str]] = Field(
        None,
        description="List of tools called during analysis"
    )
    
    execution_time_seconds: Optional[float] = Field(
        None,
        description="Time taken to complete analysis"
    )
    
    confidence_score: Optional[float] = Field(
        None,
        description="Agent's confidence in the analysis (0-1)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "report_id": "550e8400-e29b-41d4-a716-446655440000",
                "customer_id": "CUST_001",
                "timestamp": "2025-11-03T18:30:00Z",
                "trigger_event_summary": "客户因'财务造假'被'立案调查'",
                "playbook_used": "playbook_4_legal",
                "risk_level": "High",
                "analysis_summary": "监管立案调查可能导致高额罚款和融资困难，客户现金流承压严重。",
                "detailed_reasoning": "根据SOP步骤：1) 确认为立案调查（高严重性）；2) 针对公司实体；3) 无关键人条款影响；4) 历史罚款案例显示可能面临5000万罚款，而客户当前现金仅5000万；5) 检测到抽贷传闻，存在交叉违约条款风险。",
                "key_facts_found": [
                    "公司被监管机构立案调查（财务造假）",
                    "历史类似案例平均罚款5000万元",
                    "客户当前账上现金5000万元",
                    "存在交叉违约条款",
                    "市场传闻部分银行考虑抽贷"
                ],
                "suggested_actions": [
                    "立即联系客户确认调查详情和公司应对措施",
                    "评估交叉违约条款触发可能性",
                    "准备应急预案，考虑是否需要提前收回贷款"
                ],
                "tools_used": [
                    "search_external_news",
                    "search_legal_db",
                    "fetch_internal_financials",
                    "search_internal_credit_db"
                ],
                "execution_time_seconds": 45.2,
                "confidence_score": 0.85
            }
        }


def create_error_report(
    customer_id: str,
    trigger_event_summary: str,
    playbook_used: str,
    error_message: str
) -> RiskReport:
    """
    Create an error report when analysis fails
    
    Args:
        customer_id: Customer ID
        trigger_event_summary: Event summary
        playbook_used: Playbook that was attempted
        error_message: Error description
    
    Returns:
        RiskReport with error information
    """
    return RiskReport(
        customer_id=customer_id,
        trigger_event_summary=trigger_event_summary,
        playbook_used=playbook_used,
        risk_level=RiskLevel.INFO,
        analysis_summary=f"分析失败: {error_message}",
        detailed_reasoning=f"在执行 {playbook_used} 时发生错误: {error_message}",
        key_facts_found=[],
        suggested_actions=["请人工审查该事件", "检查系统日志获取详细错误信息"]
    )
