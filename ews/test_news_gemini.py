#!/usr/bin/env python3
"""
使用 Gemini 解析新闻事件
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from orchestrator.router import classify_event
from agent_core.agent_executor import run_analysis
from orchestrator.models import RawEvent
import json


def main():
    # 新闻内容
    news_content = "稳态科技失去对子公司控制权"
    
    print("=" * 70)
    print("🔍 EWS 新闻事件分析系统 - Powered by Gemini")
    print("=" * 70)
    print(f"\n📰 新闻内容: {news_content}\n")
    
    # Step 1: 创建原始事件
    raw_event = RawEvent(
        source="财经新闻",
        timestamp="2025-11-03T10:00:00Z",
        content="稳态科技今日发布公告，宣布失去对其重要子公司的控制权。该子公司主要从事核心业务板块运营。",
        metadata={
            "title": "稳态科技失去对子公司控制权",
            "event_id": "news_001",
            "event_type": "news"
        }
    )
    
    print("📋 Step 1: 事件路由分类")
    print("-" * 70)
    
    # Step 2: 事件分类
    routed_event = classify_event(raw_event)
    print(f"✅ 事件分类完成")
    print(f"   - 客户ID: {routed_event.customer_id}")
    print(f"   - 剧本ID: {routed_event.playbook_id}")
    print(f"   - 事件摘要: {routed_event.trigger_event_summary}")
    if routed_event.confidence_score:
        print(f"   - 置信度: {routed_event.confidence_score:.2f}")
    
    print(f"\n🤖 Step 2: Gemini 智能分析")
    print("-" * 70)
    print("正在调用 Gemini 1.5 Pro 进行风险分析...\n")
    
    # Step 3: 执行智能体分析
    risk_report = run_analysis(routed_event, max_iterations=5)
    
    print("\n" + "=" * 70)
    print("📊 风险分析报告")
    print("=" * 70)
    
    # 显示报告内容
    print(f"\n🎯 风险等级: {risk_report.risk_level}")
    print(f"\n📝 分析摘要:\n{risk_report.analysis_summary}")
    print(f"\n🔍 详细推理:\n{risk_report.detailed_reasoning}")
    
    if risk_report.key_facts_found:
        print(f"\n📌 关键事实:")
        for fact in risk_report.key_facts_found:
            print(f"   - {fact}")
    
    if risk_report.suggested_actions:
        print(f"\n� 建议措施:")
        for i, action in enumerate(risk_report.suggested_actions, 1):
            print(f"   {i}. {action}")
    
    if risk_report.tools_used:
        print(f"\n� 使用工具:")
        for tool in risk_report.tools_used:
            print(f"   - {tool}")
    
    # 保存完整报告
    output_file = "output/news_analysis_report.json"
    os.makedirs("output", exist_ok=True)
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(risk_report.model_dump(), f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 完整报告已保存: {output_file}")
    print("=" * 70)
    
    return risk_report


if __name__ == "__main__":
    try:
        report = main()
        print("\n✅ 分析完成！")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
