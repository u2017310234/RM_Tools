"""
Unit tests for EWS components
"""
import pytest
from ews.orchestrator.router import classify_event
from ews.orchestrator.models import RawEvent
from ews.agent_core.agent_executor import load_playbook_sop
from ews.toolbox.tool_definitions import get_tool_by_name, list_tools
from ews.output.schemas import RiskReport, RiskLevel


class TestOrchestrator:
    """Test orchestrator/router functionality"""
    
    def test_classify_legal_event(self):
        """Test classification of legal event"""
        raw_event = RawEvent(
            source="external_news",
            timestamp="2025-11-03T18:00:00Z",
            content="XX公司因涉嫌财务造假被监管机构立案调查",
            metadata={"customer_id": "CUST_001"}
        )
        
        routed_event = classify_event(raw_event)
        
        assert routed_event.customer_id == "CUST_001"
        assert routed_event.playbook_id == "playbook_4_legal"
        assert routed_event.confidence_score is not None
        assert routed_event.confidence_score > 0
    
    def test_classify_market_event(self):
        """Test classification of market event"""
        raw_event = RawEvent(
            source="internal_monitor",
            timestamp="2025-11-03T19:00:00Z",
            content="销量下降15%，价格下跌10%",
            metadata={"customer_id": "CUST_002"}
        )
        
        routed_event = classify_event(raw_event)
        
        assert routed_event.playbook_id == "playbook_1_market"
    
    def test_classify_supply_chain_event(self):
        """Test classification of supply chain event"""
        raw_event = RawEvent(
            source="external_news",
            timestamp="2025-11-03T20:00:00Z",
            content="主要供应商断供，原材料短缺",
            metadata={"customer_id": "CUST_003"}
        )
        
        routed_event = classify_event(raw_event)
        
        assert routed_event.playbook_id == "playbook_3_supply_chain"


class TestToolbox:
    """Test toolbox functionality"""
    
    def test_list_tools(self):
        """Test listing all tools"""
        tools = list_tools()
        assert len(tools) == 10
        
        tool_names = [t["name"] for t in tools]
        assert "search_internal_credit_db" in tool_names
        assert "search_legal_db" in tool_names
    
    def test_get_tool(self):
        """Test getting specific tool"""
        tool = get_tool_by_name("search_legal_db")
        assert tool is not None
        assert tool["name"] == "search_legal_db"
        assert "function" in tool
        assert "description" in tool
    
    def test_tool_execution(self):
        """Test tool execution with mock data"""
        tool = get_tool_by_name("search_internal_credit_db")
        function = tool["function"]
        
        result = function(customer_id="CUST_001", query="担保合同")
        
        assert result is not None
        assert "content" in result
        assert "source" in result
        assert result["source"] == "internal_credit_db"


class TestPlaybooks:
    """Test playbook loading"""
    
    def test_load_playbook_1(self):
        """Test loading playbook 1"""
        sop = load_playbook_sop("playbook_1_market")
        assert sop is not None
        assert len(sop) > 0
        assert "市场信号" in sop or "SOP" in sop
    
    def test_load_playbook_4(self):
        """Test loading playbook 4"""
        sop = load_playbook_sop("playbook_4_legal")
        assert sop is not None
        assert "法律" in sop or "监管" in sop
    
    def test_load_all_playbooks(self):
        """Test loading all 7 playbooks"""
        for i in range(1, 8):
            playbook_names = [
                "market", "operations", "supply_chain", "legal",
                "governance", "financials", "confidence"
            ]
            playbook_id = f"playbook_{i}_{playbook_names[i-1]}"
            
            sop = load_playbook_sop(playbook_id)
            assert sop is not None
            assert len(sop) > 0


class TestOutput:
    """Test output schema"""
    
    def test_create_risk_report(self):
        """Test creating risk report"""
        report = RiskReport(
            customer_id="CUST_001",
            trigger_event_summary="测试事件",
            playbook_used="playbook_4_legal",
            risk_level=RiskLevel.HIGH,
            analysis_summary="测试摘要",
            detailed_reasoning="测试推理",
            key_facts_found=["事实1", "事实2"],
            suggested_actions=["行动1", "行动2"]
        )
        
        assert report.customer_id == "CUST_001"
        assert report.risk_level == RiskLevel.HIGH
        assert report.report_id is not None
        assert report.timestamp is not None
    
    def test_risk_report_json_export(self):
        """Test exporting risk report to JSON"""
        report = RiskReport(
            customer_id="CUST_001",
            trigger_event_summary="测试事件",
            playbook_used="playbook_4_legal",
            risk_level=RiskLevel.MEDIUM,
            analysis_summary="测试",
            detailed_reasoning="测试",
            key_facts_found=[],
            suggested_actions=[]
        )
        
        json_str = report.model_dump_json(indent=2)
        assert json_str is not None
        assert "CUST_001" in json_str
        assert "Medium" in json_str


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
