#!/usr/bin/env python3
"""
验证 API 配置和环境变量设置
"""
import os
import sys
import json
import asyncio
from pathlib import Path

# 添加项目路径
sys.path.append(str(Path(__file__).parent))

async def test_configuration():
    """测试配置"""
    print("🔧 验证增强制裁合规监控系统配置...")
    print("=" * 60)
    
    # 1. 检查环境变量
    print("1️⃣ 检查环境变量:")
    gemini_key = os.getenv("GEMINI_API_KEY")
    firecrawl_key = os.getenv("FIRECRAWL_API_KEY")
    
    if gemini_key:
        print(f"   ✅ GEMINI_API_KEY: {gemini_key[:10]}...{gemini_key[-4:] if len(gemini_key) > 14 else gemini_key}")
    else:
        print("   ❌ GEMINI_API_KEY: 未设置")
        
    if firecrawl_key:
        print(f"   ✅ FIRECRAWL_API_KEY: {firecrawl_key[:10]}...{firecrawl_key[-4:] if len(firecrawl_key) > 14 else firecrawl_key}")
    else:
        print("   ⚠️  FIRECRAWL_API_KEY: 未设置 (将使用降级爬虫)")
    
    print()
    
    # 2. 检查配置文件
    print("2️⃣ 检查配置文件:")
    config_file = Path("config/mcp_config.json")
    if config_file.exists():
        print(f"   ✅ {config_file}: 存在")
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            print("   ✅ JSON 格式: 有效")
        except Exception as e:
            print(f"   ❌ JSON 格式错误: {e}")
            return False
    else:
        print(f"   ❌ {config_file}: 不存在")
        return False
    
    print()
    
    # 3. 测试 Gemini 连接
    print("3️⃣ 测试 Gemini API 连接:")
    try:
        from analysis.gemini_analyzer import GeminiAnalyzer
        
        analyzer = GeminiAnalyzer("config/mcp_config.json")
        if analyzer.model:
            print("   ✅ Gemini API: 初始化成功")
            
            # 简单测试
            print("   🧪 进行简单语义分析测试...")
            test_result = await analyzer.analyze_sanctions_content(
                "OFAC announces new sanctions on Russian entities",
                "test_source",
                "http://test.com"
            )
            
            if test_result.sanctions_relevance_score > 0:
                print(f"   ✅ 语义分析测试: 成功 (相关性评分: {test_result.sanctions_relevance_score:.2f})")
                print(f"   📊 风险等级: {test_result.risk_level}")
                print(f"   🎯 关键主题: {test_result.key_topics[:3]}")
            else:
                print("   ⚠️  语义分析测试: 结果异常")
                
        else:
            print("   ❌ Gemini API: 初始化失败")
            
    except Exception as e:
        print(f"   ❌ Gemini 测试失败: {e}")
    
    print()
    
    # 4. 测试 Firecrawl 连接
    print("4️⃣ 测试 Firecrawl 连接:")
    try:
        from data_collection.firecrawl_collector import FirecrawlMCPClient
        
        async with FirecrawlMCPClient("config/mcp_config.json") as client:
            if client.api_key:
                print("   ✅ Firecrawl API: 密钥配置完成")
                
                # 简单测试（使用一个轻量页面）
                print("   🧪 进行简单爬取测试...")
                test_result = await client.crawl_url("https://httpbin.org/html")
                
                if test_result.success:
                    print(f"   ✅ 爬取测试: 成功")
                    print(f"   📄 标题: {test_result.title[:50] if test_result.title else '未获取'}")
                    print(f"   📝 内容长度: {len(test_result.content)} 字符")
                else:
                    print(f"   ⚠️  爬取测试: 失败 - {test_result.error_message}")
                    
            else:
                print("   ⚠️  Firecrawl API: 未配置，将使用降级模式")
                
    except Exception as e:
        print(f"   ❌ Firecrawl 测试失败: {e}")
    
    print()
    
    # 5. 检查必要依赖
    print("5️⃣ 检查必要依赖:")
    package_imports = {
        "google.generativeai": "google.generativeai",
        "aiohttp": "aiohttp", 
        "beautifulsoup4": "bs4",
        "feedparser": "feedparser"
    }
    
    for package_name, import_name in package_imports.items():
        try:
            __import__(import_name)
            print(f"   ✅ {package_name}: 已安装")
        except ImportError:
            print(f"   ❌ {package_name}: 未安装")
    
    print()
    print("🎉 配置验证完成!")
    
    return True

async def main():
    """主函数"""
    try:
        success = await test_configuration()
        if success:
            print("\n🚀 系统配置正常，可以运行增强制裁合规监控系统!")
            print("\n📋 运行命令:")
            print("   python3 enhanced_main.py                    # 完整监控")
            print("   python3 enhanced_main.py --target-ofac      # OFAC专门收集")
        else:
            print("\n❌ 配置存在问题，请检查上述错误信息")
            sys.exit(1)
    except Exception as e:
        print(f"\n💥 验证过程出错: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())