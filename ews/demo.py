"""
EWS Event-Driven AI Core - Demo Script

This script demonstrates the complete workflow:
1. Input raw event
2. Route to appropriate playbook
3. Execute analysis with Agent
4. Output risk report
"""
import sys
from pathlib import Path

# Add ews directory to Python path
ews_dir = Path(__file__).parent
if str(ews_dir) not in sys.path:
    sys.path.insert(0, str(ews_dir))

import json
from orchestrator.router import classify_event
from orchestrator.models import RawEvent
from agent_core.agent_executor import run_analysis


def demo_legal_event():
    """Demo: Legal/Regulatory Event (Playbook 4)"""
    print("=" * 80)
    print("Demo 1: Legal/Regulatory Event - 财务造假立案调查")
    print("=" * 80)
    
    # Step 1: Create raw event
    raw_event = RawEvent(
        source="external_news",
        timestamp="2025-11-03T18:00:00Z",
        content="XX公司今日公告，因涉嫌财务造假，被监管机构立案调查。该公司为上市公司，主要从事电子元器件制造。",
        metadata={"customer_id": "CUST_001"}
    )
    
    print("\n[Step 1] Raw Event Input:")
    print(json.dumps(raw_event.model_dump(), ensure_ascii=False, indent=2))
    
    # Step 2: Route event
    print("\n[Step 2] Routing to playbook...")
    routed_event = classify_event(raw_event)
    print(f"✓ Routed to: {routed_event.playbook_id}")
    print(f"✓ Confidence: {routed_event.confidence_score:.2f}")
    
    # Step 3: Execute analysis
    print("\n[Step 3] Executing analysis with Agent...")
    risk_report = run_analysis(routed_event)
    
    # Step 4: Display results
    print("\n[Step 4] Risk Report:")
    print("=" * 80)
    print(f"Report ID: {risk_report.report_id}")
    print(f"Customer: {risk_report.customer_id}")
    print(f"Risk Level: {risk_report.risk_level.value}")
    print(f"\nAnalysis Summary:")
    print(risk_report.analysis_summary)
    print(f"\nDetailed Reasoning:")
    print(risk_report.detailed_reasoning)
    print(f"\nKey Facts Found:")
    for fact in risk_report.key_facts_found:
        print(f"  • {fact}")
    print(f"\nSuggested Actions:")
    for action in risk_report.suggested_actions:
        print(f"  • {action}")
    print(f"\nExecution Time: {risk_report.execution_time_seconds}s")
    print("=" * 80)
    
    return risk_report


def demo_market_event():
    """Demo: Market Signal Event (Playbook 1)"""
    print("\n\n" + "=" * 80)
    print("Demo 2: Market Signal Event - 销量下滑")
    print("=" * 80)
    
    raw_event = RawEvent(
        source="internal_monitor",
        timestamp="2025-11-03T19:00:00Z",
        content="YY公司第三季度销量同比下降15%，市场份额从12%降至10%。主要产品价格保持稳定。",
        metadata={"customer_id": "CUST_002"}
    )
    
    print("\n[Step 1] Raw Event Input:")
    print(json.dumps(raw_event.model_dump(), ensure_ascii=False, indent=2))
    
    print("\n[Step 2] Routing to playbook...")
    routed_event = classify_event(raw_event)
    print(f"✓ Routed to: {routed_event.playbook_id}")
    print(f"✓ Confidence: {routed_event.confidence_score:.2f}")
    
    print("\n[Step 3] Executing analysis...")
    risk_report = run_analysis(routed_event)
    
    print("\n[Step 4] Risk Report Summary:")
    print(f"Risk Level: {risk_report.risk_level.value}")
    print(f"Summary: {risk_report.analysis_summary}")
    print("=" * 80)
    
    return risk_report


def demo_supply_chain_event():
    """Demo: Supply Chain Risk Event (Playbook 3)"""
    print("\n\n" + "=" * 80)
    print("Demo 3: Supply Chain Event - 供应商断供")
    print("=" * 80)
    
    raw_event = RawEvent(
        source="external_news",
        timestamp="2025-11-03T20:00:00Z",
        content="ZZ公司的主要芯片供应商A公司宣布因产能不足暂停对部分客户供货，ZZ公司在受影响名单中。",
        metadata={"customer_id": "CUST_003"}
    )
    
    print("\n[Step 1] Raw Event Input:")
    print(json.dumps(raw_event.model_dump(), ensure_ascii=False, indent=2))
    
    print("\n[Step 2] Routing to playbook...")
    routed_event = classify_event(raw_event)
    print(f"✓ Routed to: {routed_event.playbook_id}")
    
    print("\n[Step 3] Executing analysis...")
    risk_report = run_analysis(routed_event)
    
    print("\n[Step 4] Risk Report Summary:")
    print(f"Risk Level: {risk_report.risk_level.value}")
    print(f"Summary: {risk_report.analysis_summary}")
    print("=" * 80)
    
    return risk_report


def export_report_json(risk_report, filename):
    """Export risk report to JSON file"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(risk_report.model_dump(), f, ensure_ascii=False, indent=2, default=str)
    print(f"\n✓ Report exported to: {filename}")


def main():
    """Run all demos"""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "EWS Event-Driven AI Core Demo" + " " * 29 + "║")
    print("╚" + "=" * 78 + "╝")
    
    # Demo 1: Legal Event
    report1 = demo_legal_event()
    export_report_json(report1, "demo_report_legal.json")

    # Demo 2: Market Event
    report2 = demo_market_event()
    export_report_json(report2, "demo_report_market.json")
    
    # Demo 3: Supply Chain Event
    report3 = demo_supply_chain_event()
    export_report_json(report3, "demo_report_supply_chain.json")
    
    print("\n" + "=" * 80)
    print("Demo completed! Check the exported JSON files for full reports.")
    print("=" * 80)


if __name__ == "__main__":
    main()
