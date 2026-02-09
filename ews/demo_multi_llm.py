"""
多LLM提供商演示

展示如何在 EWS 中使用不同的 LLM 提供商（OpenAI、Anthropic、Gemini）
"""
import sys
from pathlib import Path

ews_dir = Path(__file__).parent
if str(ews_dir) not in sys.path:
    sys.path.insert(0, str(ews_dir))

from orchestrator.router import classify_event
from orchestrator.models import RawEvent
from agent_core.agent_executor import run_analysis
from config import Config


def demo_with_provider(provider_name: str):
    """使用指定提供商运行演示"""
    print("\n" + "="*70)
    print(f"使用 {provider_name.upper()} 进行风险分析")
    print("="*70)
    
    # 检查 API 密钥
    api_key_map = {
        "openai": Config.OPENAI_API_KEY,
        "anthropic": Config.ANTHROPIC_API_KEY,
        "gemini": Config.GEMINI_API_KEY
    }
    
    if not api_key_map.get(provider_name):
        print(f"\n⚠️  未检测到 {provider_name.upper()} API 密钥")
        print(f"请设置环境变量: {provider_name.upper()}_API_KEY")
        return None
    
    # 设置提供商
    original_provider = Config.DEFAULT_LLM_PROVIDER
    Config.DEFAULT_LLM_PROVIDER = provider_name
    
    try:
        # 创建测试事件
        event = RawEvent(
            source="external_news",
            timestamp="2025-11-03T20:00:00Z",
            content="ZZ科技公司第三季度净利润同比下降40%，主要由于研发支出大幅增加和市场竞争加剧。公司CFO表示将采取成本控制措施。",
            metadata={"customer_id": "CUST_DEMO"}
        )
        
        print("\n[输入事件]")
        print(f"内容: {event.content}")
        
        # 路由
        print("\n[路由阶段]")
        routed = classify_event(event)
        print(f"✓ 路由到剧本: {routed.playbook_id}")
        print(f"✓ 置信度: {routed.confidence_score:.2f}")
        
        # 分析
        print(f"\n[分析阶段] 使用 {provider_name.upper()}...")
        report = run_analysis(routed)
        
        # 显示结果
        print("\n[分析结果]")
        print(f"风险等级: {report.risk_level.value}")
        print(f"分析摘要: {report.analysis_summary}")
        print(f"执行时间: {report.execution_time_seconds}秒")
        
        if report.tools_used:
            print(f"调用工具: {', '.join(report.tools_used)}")
        
        return report
        
    except Exception as e:
        print(f"\n❌ 分析失败: {str(e)}")
        return None
        
    finally:
        # 恢复原始设置
        Config.DEFAULT_LLM_PROVIDER = original_provider


def compare_providers():
    """对比不同提供商的分析结果"""
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*20 + "多LLM提供商对比演示" + " "*27 + "║")
    print("╚" + "="*68 + "╝")
    
    providers = []
    
    # 检查可用的提供商
    if Config.OPENAI_API_KEY:
        providers.append("openai")
    if Config.ANTHROPIC_API_KEY:
        providers.append("anthropic")
    if Config.GEMINI_API_KEY:
        providers.append("gemini")
    
    if not providers:
        print("\n⚠️  未检测到任何 LLM API 密钥")
        print("\n请设置以下环境变量之一:")
        print("  export OPENAI_API_KEY='your-key'")
        print("  export ANTHROPIC_API_KEY='your-key'")
        print("  export GEMINI_API_KEY='your-key'")
        return
    
    print(f"\n✅ 检测到 {len(providers)} 个可用提供商: {', '.join([p.upper() for p in providers])}")
    
    # 运行演示
    results = {}
    for provider in providers:
        report = demo_with_provider(provider)
        if report:
            results[provider] = {
                "risk_level": report.risk_level.value,
                "execution_time": report.execution_time_seconds,
                "summary": report.analysis_summary[:100] + "..."
            }
    
    # 对比结果
    if len(results) > 1:
        print("\n" + "="*70)
        print("提供商对比")
        print("="*70)
        
        print(f"\n{'提供商':<15} {'风险等级':<10} {'执行时间':<12} {'摘要预览'}")
        print("-"*70)
        
        for provider, data in results.items():
            print(f"{provider.upper():<15} {data['risk_level']:<10} {data['execution_time']:<12.2f}s {data['summary'][:40]}...")
    
    print("\n" + "="*70)
    print(f"演示完成！共测试了 {len(results)} 个提供商")
    print("="*70)
    
    # 推荐
    if "gemini" in results:
        print("\n💡 提示: Gemini 提供2M上下文窗口和更低的成本，")
        print("   特别适合需要分析大量文档的场景！")


def demo_provider_switching():
    """演示如何在运行时切换提供商"""
    print("\n" + "="*70)
    print("演示: 动态切换 LLM 提供商")
    print("="*70)
    
    from llm_integration import LLMClient
    
    test_message = [
        {"role": "user", "content": "用一句话解释什么是风险管理。"}
    ]
    
    providers_to_test = []
    if Config.OPENAI_API_KEY:
        providers_to_test.append("openai")
    if Config.ANTHROPIC_API_KEY:
        providers_to_test.append("anthropic")
    if Config.GEMINI_API_KEY:
        providers_to_test.append("gemini")
    
    print(f"\n将测试 {len(providers_to_test)} 个提供商的响应速度和质量...\n")
    
    for provider in providers_to_test:
        try:
            print(f"\n[{provider.upper()}]")
            client = LLMClient(provider=provider)
            
            import time
            start = time.time()
            response = client.call(test_message, temperature=0.7, max_tokens=100)
            elapsed = time.time() - start
            
            print(f"响应时间: {elapsed:.2f}秒")
            print(f"响应内容: {response.strip()[:150]}...")
            
        except Exception as e:
            print(f"错误: {str(e)}")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="EWS 多LLM提供商演示")
    parser.add_argument(
        "--provider",
        choices=["openai", "anthropic", "gemini", "all"],
        default="all",
        help="指定LLM提供商 (默认: all)"
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="运行简单的提供商切换测试"
    )
    
    args = parser.parse_args()
    
    if args.test:
        demo_provider_switching()
    elif args.provider == "all":
        compare_providers()
    else:
        demo_with_provider(args.provider)


if __name__ == "__main__":
    main()
