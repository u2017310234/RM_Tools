"""
FR 3: Agent Executor

This module implements the ReAct (Reasoning and Acting) loop that:
1. Loads the appropriate playbook (SOP)
2. Loads available tools
3. Executes the thinking-acting cycle
4. Generates the final risk report
"""
import json
import time
import importlib
from typing import List, Dict, Any, Optional, Tuple

# Use absolute imports when possible, relative as fallback
try:
    from orchestrator.models import RoutedEvent
    from output.schemas import RiskReport, RiskLevel, create_error_report
    from toolbox.tool_definitions import TOOLS, get_tool_by_name
    from config import Config
except ImportError:
    from ..orchestrator.models import RoutedEvent
    from ..output.schemas import RiskReport, RiskLevel, create_error_report
    from ..toolbox.tool_definitions import TOOLS, get_tool_by_name
    from ..config import Config


def load_playbook_sop(playbook_id: str) -> str:
    """
    Load the SOP prompt for a given playbook
    
    Args:
        playbook_id: ID of the playbook (e.g., 'playbook_4_legal')
    
    Returns:
        SOP prompt string
    """
    try:
        # Try absolute import first
        try:
            module_path = f"agent_core.playbooks.{playbook_id}"
            module = importlib.import_module(module_path)
        except ImportError:
            # Fallback to package-relative import
            module_path = f"ews.agent_core.playbooks.{playbook_id}"
            module = importlib.import_module(module_path)
        return module.SOP_PROMPT
    except (ImportError, AttributeError) as e:
        raise ValueError(f"Failed to load playbook {playbook_id}: {str(e)}")


def format_tools_for_llm() -> str:
    """
    Format tool definitions for LLM consumption
    
    Returns:
        String describing all available tools
    """
    tool_descriptions = []
    for tool in TOOLS:
        schema_fields = tool["input_schema"].model_json_schema()
        tool_descriptions.append(
            f"Tool: {tool['name']}\n"
            f"Description: {tool['description']}\n"
            f"Input Schema: {json.dumps(schema_fields['properties'], ensure_ascii=False, indent=2)}\n"
        )
    return "\n".join(tool_descriptions)


def parse_llm_response(response: str) -> Tuple[str, Optional[Dict[str, Any]]]:
    """
    Parse LLM response to determine if it's a tool call or final answer
    
    Args:
        response: LLM's text response
    
    Returns:
        Tuple of (action_type, action_data)
        - action_type: 'tool_call' or 'final_answer'
        - action_data: Tool call dict or final answer dict
    """
    # This is a simplified parser
    # In production, this would use structured output or function calling
    
    response_lower = response.lower()
    
    # Check for final answer indicators
    if "final_answer" in response_lower or "最终报告" in response_lower:
        return "final_answer", {"content": response}
    
    # Check for tool call indicators
    if "tool_call:" in response_lower or "调用工具:" in response_lower:
        # Simple parsing - in production, use structured output
        # Expected format: "tool_call: tool_name(arg1='value1', arg2='value2')"
        return "tool_call", {"raw": response}
    
    # Default: continue reasoning
    return "reasoning", {"content": response}


def execute_tool_call(tool_name: str, tool_args: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute a tool with given arguments
    
    Args:
        tool_name: Name of the tool to execute
        tool_args: Arguments for the tool
    
    Returns:
        Tool execution result
    """
    try:
        tool = get_tool_by_name(tool_name)
        function = tool["function"]
        result = function(**tool_args)
        return {
            "success": True,
            "tool_name": tool_name,
            "result": result
        }
    except Exception as e:
        return {
            "success": False,
            "tool_name": tool_name,
            "error": str(e)
        }


def call_llm(messages: List[Dict[str, str]], model_config: Dict[str, Any]) -> str:
    """
    Call LLM API using the unified LLM client
    
    Args:
        messages: List of message dicts with 'role' and 'content'
        model_config: LLM configuration
    
    Returns:
        LLM response text
    """
    try:
        # Try to use real LLM client
        import sys
        from pathlib import Path
        
        # Add parent directory to path if needed
        parent_dir = Path(__file__).parent.parent
        if str(parent_dir) not in sys.path:
            sys.path.insert(0, str(parent_dir))
        
        from llm_integration import get_llm_client
        
        # Get LLM client based on provider
        provider = model_config.get("provider", "openai")
        client = get_llm_client(provider=provider)
        
        # Call LLM
        response = client.call(messages, temperature=0.7, max_tokens=2000)
        return response
        
    except Exception as e:
        # Fallback to mock response if LLM not available
        print(f"Warning: LLM call failed ({str(e)}), using mock response")
        return """
        基于当前信息，我需要收集更多数据。
        
        tool_call: search_external_news(query="XX公司 立案调查 财务造假")
        """


def extract_final_analysis(conversation_history: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Extract structured analysis from conversation history
    
    This is a placeholder - in production, would use LLM to structure the final output
    
    Args:
        conversation_history: Full conversation history
    
    Returns:
        Dict with structured analysis fields
    """
    # TODO: Use LLM to extract structured information
    # For now, return mock analysis
    
    return {
        "risk_level": RiskLevel.HIGH,
        "analysis_summary": "监管立案调查可能导致高额罚款和融资困难，客户现金流承压严重。",
        "detailed_reasoning": "根据SOP步骤执行的分析过程...",
        "key_facts_found": [
            "公司被监管机构立案调查（财务造假）",
            "历史类似案例平均罚款5000万元",
            "客户当前账上现金5000万元"
        ],
        "suggested_actions": [
            "立即联系客户确认调查详情",
            "评估交叉违约条款触发可能性",
            "准备应急预案"
        ]
    }


def run_analysis(
    routed_event: RoutedEvent,
    max_iterations: int = None,
    timeout_seconds: int = None
) -> RiskReport:
    """
    FR 3.1: Execute SOP-driven analysis using ReAct loop
    
    Args:
        routed_event: The routed event from orchestrator
        max_iterations: Maximum number of ReAct iterations (default from config)
        timeout_seconds: Timeout in seconds (default from config)
    
    Returns:
        RiskReport: Structured risk analysis report
    """
    start_time = time.time()
    max_iterations = max_iterations or Config.MAX_ITERATIONS
    timeout_seconds = timeout_seconds or Config.TIMEOUT_SECONDS
    
    try:
        # 1. Load playbook SOP
        sop_prompt = load_playbook_sop(routed_event.playbook_id)
        
        # 2. Load tools
        tools_description = format_tools_for_llm()
        
        # 3. Initialize conversation
        conversation_history = []
        tools_used = []
        
        # System message with SOP and tools
        system_message = f"""
{sop_prompt}

你可以使用以下工具：

{tools_description}

当你需要调用工具时，使用格式：tool_call: tool_name(arg1='value1', arg2='value2')
当你完成分析时，使用格式：final_answer: [你的完整分析报告]
"""
        
        # Initial user message with event context
        user_message = f"""
请分析以下风险事件：

客户ID: {routed_event.customer_id}
事件摘要: {routed_event.trigger_event_summary}
事件详情: {routed_event.raw_content}

请严格按照SOP步骤进行分析，调用必要的工具收集信息，最后生成完整的风险报告。
"""
        
        conversation_history.append({
            "role": "system",
            "content": system_message
        })
        conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        # 4. ReAct Loop
        iteration = 0
        while iteration < max_iterations:
            # Check timeout
            if time.time() - start_time > timeout_seconds:
                raise TimeoutError(f"Analysis timeout after {timeout_seconds} seconds")
            
            iteration += 1
            
            # Call LLM
            llm_config = Config.get_llm_config()
            llm_response = call_llm(conversation_history, llm_config)
            
            # Add LLM response to history
            conversation_history.append({
                "role": "assistant",
                "content": llm_response
            })
            
            # Parse response
            action_type, action_data = parse_llm_response(llm_response)
            
            if action_type == "final_answer":
                # Analysis complete
                break
            
            elif action_type == "tool_call":
                # Execute tool (simplified - in production, parse args properly)
                # For now, just log that tool would be called
                tool_result = {
                    "mock": True,
                    "message": "Tool execution stubbed - see tool_definitions.py for mock implementations"
                }
                
                # Add tool result to conversation
                conversation_history.append({
                    "role": "user",
                    "content": f"Tool execution result: {json.dumps(tool_result, ensure_ascii=False, indent=2)}"
                })
                
                # Track tools used (simplified)
                if "search" in llm_response.lower():
                    tools_used.append("search_external_news")
            
            else:
                # Continue reasoning
                continue
        
        # 5. Extract final analysis
        analysis = extract_final_analysis(conversation_history)
        
        # 6. Create RiskReport
        execution_time = time.time() - start_time
        
        report = RiskReport(
            customer_id=routed_event.customer_id,
            trigger_event_summary=routed_event.trigger_event_summary,
            playbook_used=routed_event.playbook_id,
            risk_level=analysis["risk_level"],
            analysis_summary=analysis["analysis_summary"],
            detailed_reasoning=analysis["detailed_reasoning"],
            key_facts_found=analysis["key_facts_found"],
            suggested_actions=analysis["suggested_actions"],
            tools_used=tools_used,
            execution_time_seconds=round(execution_time, 2),
            confidence_score=routed_event.confidence_score
        )
        
        return report
    
    except Exception as e:
        # Create error report
        return create_error_report(
            customer_id=routed_event.customer_id,
            trigger_event_summary=routed_event.trigger_event_summary,
            playbook_used=routed_event.playbook_id,
            error_message=str(e)
        )


def run_analysis_async(routed_event: RoutedEvent) -> RiskReport:
    """
    Async version of run_analysis (placeholder)
    
    In production, this would use asyncio for concurrent tool calls
    """
    # TODO: Implement async version
    return run_analysis(routed_event)
