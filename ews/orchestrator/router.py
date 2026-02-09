"""
FR 1: Signal Classifier and Router

This module implements the event classification logic that routes
incoming events to the appropriate playbook.
"""
import json
import re
from typing import Optional
from .models import RawEvent, RoutedEvent


# Playbook definitions
PLAYBOOKS = {
    "playbook_1_market": {
        "name": "市场信号（价格/销量变化）",
        "keywords": ["价格下跌", "销量下滑", "市场份额", "降价", "销售", "需求", "订单减少", "去库存"]
    },
    "playbook_2_operations": {
        "name": "运营困难（停工/停产）",
        "keywords": ["停工", "停产", "关闭", "裁员", "减产", "产能", "工厂", "生产线"]
    },
    "playbook_3_supply_chain": {
        "name": "供应链风险（断供）",
        "keywords": ["断供", "供应商", "原材料", "供应链", "物流", "缺货", "采购"]
    },
    "playbook_4_legal": {
        "name": "重大法律/监管事件",
        "keywords": ["立案", "调查", "诉讼", "违规", "罚款", "监管", "处罚", "涉案", "冻结", "执行", "失信"]
    },
    "playbook_5_governance": {
        "name": "公司治理变化（高管离职/股权变动）",
        "keywords": ["高管", "离职", "辞职", "股权", "控制权", "董事", "总经理", "CEO", "变更", "转让"]
    },
    "playbook_6_financials": {
        "name": "财务报表恶化",
        "keywords": ["亏损", "财报", "资产负债", "现金流", "债务", "逾期", "违约", "财务困难", "审计意见"]
    },
    "playbook_7_confidence": {
        "name": "信心指标（评级下调/舆情恶化）",
        "keywords": ["评级", "下调", "展望", "负面", "舆情", "危机", "信任", "声誉", "质疑", "抱怨"]
    }
}


def _extract_customer_id(raw_event: RawEvent) -> str:
    """Extract customer ID from raw event metadata or content"""
    # Try to get from metadata first
    if "customer_id" in raw_event.metadata:
        return raw_event.metadata["customer_id"]
    
    # Try to parse from content (simple pattern matching)
    # In production, this would use NER or a more sophisticated method
    content = raw_event.content
    
    # Look for patterns like CUST_XXX or 客户编号：XXX
    patterns = [
        r'CUST_\w+',
        r'客户编号[：:]\s*(\w+)',
        r'企业编号[：:]\s*(\w+)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, content)
        if match:
            return match.group(0) if "CUST_" in match.group(0) else match.group(1)
    
    # Default fallback
    return "UNKNOWN_CUSTOMER"


def _classify_by_keywords(content: str) -> tuple[str, float]:
    """
    Simple keyword-based classification
    Returns: (playbook_id, confidence_score)
    
    In production, this would be replaced by an LLM call.
    """
    content_lower = content.lower()
    scores = {}
    
    for playbook_id, playbook_info in PLAYBOOKS.items():
        keywords = playbook_info["keywords"]
        match_count = sum(1 for keyword in keywords if keyword in content_lower)
        
        if match_count > 0:
            # Simple scoring: number of matches / total keywords
            scores[playbook_id] = match_count / len(keywords)
    
    if not scores:
        # Default to confidence playbook if no clear match
        return "playbook_7_confidence", 0.3
    
    # Return playbook with highest score
    best_playbook = max(scores.items(), key=lambda x: x[1])
    return best_playbook[0], min(best_playbook[1], 1.0)


def _classify_with_llm(content: str) -> tuple[str, float]:
    """
    LLM-based classification (placeholder)
    
    In production, this would call an actual LLM API with a classification prompt.
    For now, we return a mock classification.
    """
    # TODO: Implement actual LLM call
    # Example prompt:
    # """
    # 你是一个风险事件分类器。请将以下事件分类到7个剧本之一：
    # 1. playbook_1_market - 市场信号
    # 2. playbook_2_operations - 运营困难
    # 3. playbook_3_supply_chain - 供应链风险
    # 4. playbook_4_legal - 法律/监管事件
    # 5. playbook_5_governance - 公司治理变化
    # 6. playbook_6_financials - 财务报表恶化
    # 7. playbook_7_confidence - 信心指标
    # 
    # 事件内容：{content}
    # 
    # 请返回JSON格式：{"playbook_id": "xxx", "confidence": 0.9, "reason": "..."}
    # """
    
    # For now, fallback to keyword-based classification
    return _classify_by_keywords(content)


def classify_event(
    raw_event: RawEvent,
    use_llm: bool = False
) -> RoutedEvent:
    """
    FR 1.1: Signal Classifier
    
    Classify the input event and route it to the appropriate playbook.
    
    Args:
        raw_event: The raw input event
        use_llm: If True, use LLM for classification (default: keyword-based)
    
    Returns:
        RoutedEvent: The classified event ready for agent execution
    """
    # Extract customer ID
    customer_id = _extract_customer_id(raw_event)
    
    # Classify the event
    if use_llm:
        playbook_id, confidence = _classify_with_llm(raw_event.content)
    else:
        playbook_id, confidence = _classify_by_keywords(raw_event.content)
    
    # Create summary (in production, this would be LLM-generated)
    trigger_event_summary = raw_event.content[:100] + "..." if len(raw_event.content) > 100 else raw_event.content
    
    # Create routed event
    routed_event = RoutedEvent(
        customer_id=customer_id,
        trigger_event_summary=trigger_event_summary,
        playbook_id=playbook_id,
        raw_content=raw_event.content,
        confidence_score=confidence,
        timestamp=raw_event.timestamp
    )
    
    return routed_event


def get_playbook_info(playbook_id: str) -> Optional[dict]:
    """Get information about a specific playbook"""
    return PLAYBOOKS.get(playbook_id)


def list_playbooks() -> dict:
    """List all available playbooks"""
    return PLAYBOOKS
