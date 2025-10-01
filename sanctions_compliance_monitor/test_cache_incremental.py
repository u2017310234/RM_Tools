#!/usr/bin/env python3
"""
测试缓存和增量更新功能
验证缓存机制工作正常，无重复爬取
"""
import asyncio
import sys
import os
from pathlib import Path

# 添加项目路径
sys.path.append(str(Path(__file__).parent))

from data_collection.firecrawl_collector import FirecrawlMCPClient
from utils.simple_cache_manager import SimpleCacheManager

async def test_cache_functionality():
    """测试缓存功能"""
    print("🧪 测试缓存和增量更新功能...")
    print("=" * 60)
    
    # 设置环境变量
    os.environ["GEMINI_API_KEY"] = os.getenv("GEMINI_API_KEY", "")
    
    # 测试缓存管理器
    print("1️⃣ 测试缓存管理器:")
    cache_manager = SimpleCacheManager("output/test_cache.json")
    await cache_manager.load_cache()
    
    # 添加测试缓存条目
    test_url = "https://example.com/test"
    test_content = "This is test content for cache functionality testing."
    
    cache_entry = await cache_manager.add_to_cache(
        url=test_url,
        content=test_content,
        title="Test Cache Entry",
        source_type="test"
    )
    print(f"   ✅ Added cache entry: {test_url}")
    
    # 测试缓存查询
    is_cached, entry = cache_manager.is_cached(test_url, max_age_hours=1)
    if is_cached:
        print(f"   ✅ Cache hit: {test_url}")
        print(f"   📄 Title: {entry.title}")
        print(f"   📊 Size: {entry.content_size} bytes")
    else:
        print(f"   ❌ Cache miss for {test_url}")
    
    # 显示缓存统计
    stats = cache_manager.get_cache_stats()
    print(f"   📊 Cache stats: {stats['total_entries']} entries, {stats['total_size_mb']:.2f} MB")
    
    print()
    
    # 测试Firecrawl客户端缓存集成
    print("2️⃣ 测试Firecrawl客户端缓存集成:")
    
    try:
        async with FirecrawlMCPClient("config/mcp_config.json") as client:
            test_urls = [
                "https://www.treasury.gov/press-center/press-releases/",
                "https://www.treasury.gov/press-center/press-releases/"  # 重复URL测试缓存
            ]
            
            print("   🕷️ 第一次爬取（应该从网络获取）:")
            for i, url in enumerate(test_urls[:1]):  # 只测试第一个URL
                result = await client.crawl_url(url, max_cache_age_hours=1)
                if result.success:
                    print(f"   ✅ 爬取成功: {url}")
                    print(f"   📄 标题: {result.title[:50]}..." if result.title else "")
                    print(f"   📊 内容长度: {len(result.content)} 字符")
                else:
                    print(f"   ❌ 爬取失败: {result.error_message}")
                    
            print("\n   🎯 第二次爬取相同URL（应该命中缓存）:")
            for i, url in enumerate(test_urls):
                result = await client.crawl_url(url, max_cache_age_hours=1)
                cached = result.metadata.get("cached", False)
                if cached:
                    print(f"   🎯 缓存命中: {url}")
                else:
                    print(f"   🌐 网络获取: {url}")
                    
            # 显示客户端统计
            client_stats = client.get_stats()
            print(f"\n   📊 客户端统计:")
            print(f"      缓存命中率: {client_stats['cache_hit_rate']:.1f}%")
            print(f"      总爬取次数: {client_stats['crawl_stats']['total_crawls']}")
            print(f"      缓存命中: {client_stats['crawl_stats']['cache_hits']}")
            print(f"      缓存未命中: {client_stats['crawl_stats']['cache_misses']}")
            
    except Exception as e:
        print(f"   ❌ Firecrawl测试失败: {e}")
    
    print()
    
    # 测试内容变化检测
    print("3️⃣ 测试内容变化检测:")
    
    # 模拟内容变化
    new_content = "This is UPDATED test content for cache functionality testing."
    changes = await cache_manager.get_content_changes(test_url, new_content)
    
    print(f"   📊 内容变化检测:")
    print(f"      是否新内容: {changes['is_new']}")
    print(f"      是否有变化: {changes['has_changes']}")
    if 'size_change' in changes:
        print(f"      大小变化: {changes['size_change']} 字节")
    
    print()
    
    # 测试缓存清理
    print("4️⃣ 测试缓存清理:")
    
    # 清理过期缓存（设置很短的过期时间进行测试）
    cleaned_count = await cache_manager.cleanup_expired_cache(max_age_hours=0.001)  # 非常短的过期时间
    print(f"   🧹 清理了 {cleaned_count} 个过期缓存条目")
    
    # 再次显示缓存统计
    final_stats = cache_manager.get_cache_stats()
    print(f"   📊 清理后统计: {final_stats['total_entries']} entries")
    
    print()
    print("🎉 缓存功能测试完成!")
    
    # 清理测试缓存文件
    test_cache_file = Path("output/test_cache.json")
    if test_cache_file.exists():
        test_cache_file.unlink()
        print("🧹 清理测试缓存文件")

async def test_incremental_update():
    """测试增量更新功能"""
    print("\n" + "="*60)
    print("🔄 测试增量更新功能...")
    
    from enhanced_main import EnhancedSanctionsComplianceMonitor
    
    monitor = EnhancedSanctionsComplianceMonitor()
    
    try:
        # 检查enhanced_news_collector是否存在
        if not hasattr(monitor, 'enhanced_news_collector'):
            print("⚠️  enhanced_news_collector 未初始化，跳过增量更新测试")
            return
            
        # 第一次完整运行
        print("1️⃣ 第一次完整数据收集:")
        async with monitor.enhanced_news_collector as collector:
            news1 = await collector.collect_all_news()
            stats1 = collector.firecrawl_client.get_stats()
            
        print(f"   📊 收集了 {len(news1)} 篇新闻")
        print(f"   🎯 缓存命中率: {stats1['cache_hit_rate']:.1f}%")
        
        # 第二次运行（应该主要命中缓存）
        print("\n2️⃣ 第二次增量更新:")
        async with monitor.enhanced_news_collector as collector:
            news2 = await collector.collect_all_news()
            stats2 = collector.firecrawl_client.get_stats()
            
        print(f"   📊 收集了 {len(news2)} 篇新闻")
        print(f"   🎯 缓存命中率: {stats2['cache_hit_rate']:.1f}%")
        
        print("\n✅ 增量更新测试完成!")
        
        if stats2['cache_hit_rate'] > stats1['cache_hit_rate']:
            print("🎉 增量更新功能工作正常 - 缓存命中率提升!")
        else:
            print("⚠️  缓存命中率未如预期提升，可能需要调试")
            
    except Exception as e:
        print(f"❌ 增量更新测试失败: {e}")
        print("   尝试简化测试...")
        
        # 简化测试 - 直接测试新闻收集器
        try:
            from data_collection.enhanced_news_collector import EnhancedNewsCollector
            collector = EnhancedNewsCollector("config/mcp_config.json")
            
            print("   🔄 简化增量更新测试:")
            async with collector as col:
                news = await col.collect_all_news()
                stats = col.firecrawl_client.get_stats()
                
                print(f"   📊 收集了 {len(news)} 篇新闻")
                print(f"   🎯 缓存命中率: {stats['cache_hit_rate']:.1f}%")
                print("   ✅ 简化测试完成!")
                
        except Exception as e2:
            print(f"   ❌ 简化测试也失败: {e2}")

async def main():
    """主测试函数"""
    await test_cache_functionality()
    await test_incremental_update()

if __name__ == "__main__":
    asyncio.run(main())