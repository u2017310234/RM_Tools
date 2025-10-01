#!/usr/bin/env python3
"""
测试新闻收集功能
"""
import asyncio
import sys
import os
from pathlib import Path

# 添加项目路径
sys.path.append(str(Path(__file__).parent))

from data_collection.enhanced_news_collector import EnhancedNewsCollector

async def test_news_collection():
    """测试新闻收集"""
    print("🧪 测试新闻收集功能...")
    
    # 设置环境变量
    os.environ["GEMINI_API_KEY"] = "AIzaSyA26m4SxJO-xiK5vO-rHd3kL47BSm3Wa2Q"
    
    try:
        collector = EnhancedNewsCollector("config/mcp_config.json")
        async with collector:
            # 测试简单新闻收集
            print("📰 收集新闻...")
            news_data = await collector.collect_all_news()
            
            print(f"✅ 收集完成，共收集到 {len(news_data)} 篇文章")
            
            if news_data:
                for i, article in enumerate(news_data[:3]):  # 显示前3篇
                    print(f"\n📄 文章 {i+1}:")
                    print(f"   标题: {article.get('title', 'N/A')[:100]}")
                    print(f"   来源: {article.get('source', 'N/A')}")
                    print(f"   链接: {article.get('url', 'N/A')}")
                    print(f"   内容长度: {len(article.get('content', ''))}")
                    
                    # 检查Gemini分析结果
                    if 'analysis' in article:
                        analysis = article['analysis']
                        print(f"   🧠 制裁相关性: {analysis.sanctions_relevance_score:.2f}")
                        print(f"   🎯 风险等级: {analysis.risk_level}")
                        print(f"   📊 关键主题: {analysis.key_topics[:3]}")
            else:
                print("⚠️  未收集到任何新闻文章")
                
                # 测试单个新闻源
                print("\n🔍 测试单个新闻源...")
                test_urls = [
                    "https://www.reuters.com/world/",
                    "https://www.treasury.gov/press-releases/",
                    "https://www.ft.com/world"
                ]
                
                for url in test_urls:
                    print(f"   测试: {url}")
                    try:
                        async with collector.firecrawl_client as client:
                            result = await client.crawl_url(url)
                            if result.success:
                                print(f"   ✅ 成功: {len(result.content)} 字符")
                            else:
                                print(f"   ❌ 失败: {result.error_message}")
                    except Exception as e:
                        print(f"   ❌ 错误: {e}")
                        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_news_collection())