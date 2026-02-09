"""
Test LLM Integration - Gemini Support

This script tests the Gemini API integration.
"""
import sys
from pathlib import Path

# Add ews directory to path
ews_dir = Path(__file__).parent
if str(ews_dir) not in sys.path:
    sys.path.insert(0, str(ews_dir))

from llm_integration import LLMClient, get_llm_client
from config import Config


def test_gemini_basic():
    """Test basic Gemini API call"""
    print("\n" + "="*60)
    print("Test 1: Basic Gemini API Call")
    print("="*60)
    
    try:
        # Create Gemini client
        client = LLMClient(provider="gemini")
        
        # Test message
        messages = [
            {
                "role": "system",
                "content": "你是一个专业的金融风险分析师。"
            },
            {
                "role": "user",
                "content": "请简要解释什么是信用风险。用中文回答，不超过50字。"
            }
        ]
        
        print("\n发送请求到 Gemini...")
        response = client.call(messages, temperature=0.7, max_tokens=100)
        
        print("\n✅ Gemini响应:")
        print(response)
        
        return True
        
    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        return False


def test_gemini_classification():
    """Test Gemini for event classification"""
    print("\n" + "="*60)
    print("Test 2: Gemini Event Classification")
    print("="*60)
    
    try:
        client = LLMClient(provider="gemini")
        
        messages = [
            {
                "role": "system",
                "content": """你是一个风险事件分类器。请将事件分类到以下类别之一：
1. legal - 法律/监管事件
2. market - 市场信号
3. supply_chain - 供应链风险
4. governance - 公司治理
5. financials - 财务恶化
6. operations - 运营困难
7. confidence - 信心指标

只返回类别名称，不需要解释。"""
            },
            {
                "role": "user",
                "content": "XX公司因涉嫌财务造假被监管机构立案调查。"
            }
        ]
        
        print("\n发送分类请求...")
        response = client.call(messages, temperature=0.3, max_tokens=50)
        
        print(f"\n✅ 分类结果: {response.strip()}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        return False


def test_all_providers():
    """Test all LLM providers"""
    print("\n" + "="*60)
    print("Test 3: All LLM Providers")
    print("="*60)
    
    providers = []
    
    # Check which providers are configured
    if Config.OPENAI_API_KEY:
        providers.append("openai")
    if Config.ANTHROPIC_API_KEY:
        providers.append("anthropic")
    if Config.GEMINI_API_KEY:
        providers.append("gemini")
    
    if not providers:
        print("\n⚠️  没有配置任何API密钥")
        print("请设置以下环境变量之一:")
        print("  - OPENAI_API_KEY")
        print("  - ANTHROPIC_API_KEY")
        print("  - GEMINI_API_KEY")
        return False
    
    print(f"\n已配置的提供商: {', '.join(providers)}")
    
    messages = [
        {
            "role": "user",
            "content": "Hello! Please respond with 'OK' if you can read this."
        }
    ]
    
    results = {}
    for provider in providers:
        try:
            print(f"\n测试 {provider.upper()}...")
            client = LLMClient(provider=provider)
            response = client.call(messages, temperature=0.3, max_tokens=20)
            results[provider] = "✅ " + response.strip()[:50]
        except Exception as e:
            results[provider] = f"❌ {str(e)}"
    
    print("\n" + "-"*60)
    print("测试结果:")
    for provider, result in results.items():
        print(f"  {provider}: {result}")
    
    return all("✅" in r for r in results.values())


def test_gemini_with_config():
    """Test using Gemini through config"""
    print("\n" + "="*60)
    print("Test 4: Gemini via Config")
    print("="*60)
    
    try:
        # Temporarily set Gemini as default
        original_provider = Config.DEFAULT_LLM_PROVIDER
        Config.DEFAULT_LLM_PROVIDER = "gemini"
        
        # Get client using factory function
        client = get_llm_client()
        
        print(f"\n当前提供商: {client.provider}")
        print(f"当前模型: {client.model}")
        
        # Restore original
        Config.DEFAULT_LLM_PROVIDER = original_provider
        
        return True
        
    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        Config.DEFAULT_LLM_PROVIDER = original_provider
        return False


def main():
    """Run all tests"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*15 + "EWS Gemini集成测试" + " "*23 + "║")
    print("╚" + "="*58 + "╝")
    
    # Check if Gemini API key is set
    if not Config.GEMINI_API_KEY:
        print("\n⚠️  未检测到 GEMINI_API_KEY 环境变量")
        print("\n要测试 Gemini 集成，请设置:")
        print("  export GEMINI_API_KEY='your-api-key'")
        print("\n或在 config.py 中设置")
        print("\n运行通用提供商测试...")
        test_all_providers()
        return
    
    print(f"\n✅ 检测到 Gemini API 密钥")
    print(f"   模型: {Config.GEMINI_MODEL}")
    
    # Run tests
    tests = [
        ("基础调用", test_gemini_basic),
        ("事件分类", test_gemini_classification),
        ("配置集成", test_gemini_with_config),
        ("所有提供商", test_all_providers),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ {name} 测试出错: {str(e)}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("测试总结:")
    print("="*60)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {name}: {status}")
    
    success_count = sum(1 for _, r in results if r)
    total_count = len(results)
    
    print(f"\n总计: {success_count}/{total_count} 测试通过")
    
    if success_count == total_count:
        print("\n🎉 所有测试通过！Gemini集成成功！")
    else:
        print("\n⚠️  部分测试失败，请检查API密钥和网络连接。")


if __name__ == "__main__":
    main()
