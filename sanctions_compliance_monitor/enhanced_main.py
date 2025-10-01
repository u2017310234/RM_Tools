"""
Enhanced Sanctions Compliance Monitor with Gemini + Firecrawl MCP
基于 Gemini + Firecrawl MCP 的增强制裁合规监控系统
"""
import asyncio
import logging
import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

# 原有模块
from data_collection.sanctions_collector import SanctionsCollector
from alerts.alert_manager import AlertManager
from reports.report_generator import ComplianceReportGenerator, ReportConfig

# 新的增强模块
from data_collection.enhanced_news_collector import EnhancedNewsCollector
from analysis.gemini_analyzer import GeminiAnalyzer
from risk_assessment.intelligent_risk_evaluator import IntelligentRiskEvaluator

class EnhancedSanctionsComplianceMonitor:
    """增强制裁合规监控系统主类"""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.logger = self._setup_logger()
        
        # 初始化增强组件
        self.sanctions_collector = None
        self.enhanced_news_collector = None
        self.gemini_analyzer = None
        self.intelligent_risk_evaluator = None
        self.alert_manager = None
        self.report_generator = None
        
        # 数据存储
        self.sanctions_data = []
        self.enhanced_news_data = []
        self.intelligent_analysis_results = []
        self.risk_assessments = []
        self.alerts_data = []
        
        # 性能统计
        self.performance_stats = {
            "start_time": None,
            "end_time": None,
            "total_processing_time": 0,
            "gemini_api_calls": 0,
            "firecrawl_requests": 0,
            "traditional_fallbacks": 0
        }
        
    def _setup_logger(self) -> logging.Logger:
        """设置日志"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('enhanced_sanctions_monitor.log', encoding='utf-8')
            ]
        )
        
        logger = logging.getLogger(__name__)
        return logger
        
    async def initialize(self):
        """初始化系统组件"""
        self.logger.info("🚀 Initializing Enhanced Sanctions Compliance Monitor with Gemini + Firecrawl MCP...")
        
        try:
            # 初始化传统制裁数据收集器
            self.sanctions_collector = SanctionsCollector(
                str(self.config_dir / "sanctions_sources.json")
            )
            
            # 初始化增强新闻收集器（Firecrawl MCP + Gemini）
            self.enhanced_news_collector = EnhancedNewsCollector(
                str(self.config_dir / "mcp_config.json")
            )
            
            # 初始化 Gemini 分析器
            self.gemini_analyzer = GeminiAnalyzer(
                str(self.config_dir / "mcp_config.json")
            )
            
            # 初始化智能风险评估器
            self.intelligent_risk_evaluator = IntelligentRiskEvaluator(
                str(self.config_dir / "mcp_config.json")
            )
            
            # 初始化告警管理器
            self.alert_manager = AlertManager(
                str(self.config_dir / "alert_rules.json")
            )
            
            # 初始化报告生成器
            self.report_generator = ComplianceReportGenerator()
            
            self.logger.info("✅ All enhanced components initialized successfully")
            
        except Exception as e:
            self.logger.error(f"❌ Failed to initialize components: {e}")
            raise
            
    async def collect_enhanced_data(self) -> Dict[str, int]:
        """收集增强数据"""
        self.logger.info("📊 Starting enhanced data collection...")
        self.performance_stats["start_time"] = datetime.now()
        
        results = {"sanctions": 0, "enhanced_news": 0, "errors": 0}
        
        # 1. 收集传统制裁数据
        try:
            async with self.sanctions_collector as collector:
                sanctions = await collector.collect_all_sanctions()
                self.sanctions_data = collector.sanctions_to_dict(sanctions)
                results["sanctions"] = len(self.sanctions_data)
                self.logger.info(f"📋 Collected {results['sanctions']} sanctions entries")
        except Exception as e:
            self.logger.error(f"❌ Failed to collect sanctions data: {e}")
            results["errors"] += 1
            
        # 2. 收集增强新闻数据（Firecrawl MCP + Gemini）
        try:
            async with self.enhanced_news_collector as collector:
                enhanced_news = await collector.collect_all_news()
                self.enhanced_news_data = enhanced_news
                results["enhanced_news"] = len(self.enhanced_news_data)
                self.logger.info(f"🔍 Collected {results['enhanced_news']} enhanced news articles with Gemini analysis")
                
                # 显示缓存统计
                cache_stats = collector.firecrawl_client.get_stats()
                self.logger.info(f"📊 Cache statistics: {cache_stats['cache_stats']['total_entries']} entries, "
                               f"{cache_stats['cache_hit_rate']:.1f}% hit rate, "
                               f"{cache_stats['cache_stats']['total_size_mb']:.1f}MB")
                
                # 更新性能统计
                self.performance_stats["gemini_api_calls"] += len(enhanced_news)
                self.performance_stats["cache_stats"] = cache_stats
                
        except Exception as e:
            self.logger.error(f"❌ Failed to collect enhanced news: {e}")
            results["errors"] += 1
            
        return results
        
    async def perform_intelligent_analysis(self) -> Dict[str, int]:
        """执行智能分析"""
        self.logger.info("🧠 Starting intelligent analysis with Gemini...")
        
        results = {"risk_assessments": 0, "high_risk_items": 0, "errors": 0}
        
        # 分析增强新闻数据
        for news_item in self.enhanced_news_data:
            try:
                content = news_item.get("content", "")
                source = news_item.get("source", "")
                url = news_item.get("url", "")
                
                if len(content.strip()) < 100:  # 跳过内容太少的文章
                    continue
                    
                # 使用智能风险评估器
                risk_assessment = await self.intelligent_risk_evaluator.evaluate_comprehensive_risk(
                    content, source, url, {
                        "source_credibility": news_item.get("source_credibility", 0.7),
                        "existing_analysis": news_item.get("gemini_analysis", {})
                    }
                )
                
                # 将风险评估结果关联到新闻条目
                news_item["intelligent_risk_assessment"] = {
                    "overall_risk_score": risk_assessment.overall_risk_score,
                    "risk_level": risk_assessment.risk_level.value,
                    "risk_factors": risk_assessment.risk_factors,
                    "risk_indicators": risk_assessment.risk_indicators,
                    "compliance_issues": risk_assessment.compliance_issues,
                    "geographic_risks": risk_assessment.geographic_risks,
                    "recommendations": risk_assessment.recommendations,
                    "alert_priority": risk_assessment.alert_priority,
                    "confidence_score": risk_assessment.confidence_score
                }
                
                self.risk_assessments.append(risk_assessment)
                results["risk_assessments"] += 1
                
                if risk_assessment.risk_level.value in ["high", "critical"]:
                    results["high_risk_items"] += 1
                    self.logger.info(
                        f"🚨 High risk item detected: {risk_assessment.entity_name} "
                        f"(Risk: {risk_assessment.risk_level.value}, Score: {risk_assessment.overall_risk_score:.2f})"
                    )
                    
                # 添加延迟避免API限制
                await asyncio.sleep(0.3)
                
            except Exception as e:
                self.logger.error(f"❌ Failed to analyze item from {news_item.get('source', 'unknown')}: {e}")
                results["errors"] += 1
                
        self.logger.info(f"🎯 Completed intelligent analysis: {results['risk_assessments']} assessments, {results['high_risk_items']} high-risk items")
        return results
        
    async def generate_intelligent_alerts(self) -> Dict[str, int]:
        """生成智能告警"""
        self.logger.info("🚨 Generating intelligent alerts...")
        
        results = {"alerts": 0, "critical_alerts": 0, "notifications_sent": 0, "errors": 0}
        
        try:
            for risk_assessment in self.risk_assessments:
                # 基于智能风险评估生成告警
                if risk_assessment.risk_level.value in ["medium", "high", "critical"]:
                    alert_data = {
                        "id": f"enhanced_alert_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{results['alerts']}",
                        "title": f"智能制裁风险告警: {risk_assessment.entity_name}",
                        "description": f"检测到{risk_assessment.risk_level.value}级别制裁风险",
                        "level": risk_assessment.risk_level.value,
                        "priority": risk_assessment.alert_priority,
                        "source": "intelligent_risk_evaluator",
                        "entity_name": risk_assessment.entity_name,
                        "entity_type": risk_assessment.entity_type,
                        "risk_score": risk_assessment.overall_risk_score,
                        "risk_indicators": risk_assessment.risk_indicators,
                        "compliance_issues": risk_assessment.compliance_issues,
                        "geographic_risks": risk_assessment.geographic_risks,
                        "recommendations": risk_assessment.recommendations,
                        "confidence_score": risk_assessment.confidence_score,
                        "gemini_analysis": {
                            "sanctions_relevance": risk_assessment.gemini_analysis.sanctions_relevance_score,
                            "key_topics": risk_assessment.gemini_analysis.key_topics,
                            "ofac_mentions": risk_assessment.gemini_analysis.ofac_mentions,
                            "entities": risk_assessment.gemini_analysis.entities
                        },
                        "timestamp": risk_assessment.assessment_timestamp,
                        "data_sources": risk_assessment.data_sources
                    }
                    
                    self.alerts_data.append(alert_data)
                    results["alerts"] += 1
                    
                    if risk_assessment.risk_level.value == "critical":
                        results["critical_alerts"] += 1
                        
            # 使用告警管理器发送通知
            for alert in self.alerts_data:
                try:
                    notification_result = await self.alert_manager.send_alert_notification(alert)
                    if notification_result:
                        results["notifications_sent"] += 1
                except Exception as e:
                    self.logger.error(f"❌ Failed to send alert notification: {e}")
                    results["errors"] += 1
                    
            self.logger.info(f"📢 Generated {results['alerts']} alerts, {results['critical_alerts']} critical, {results['notifications_sent']} notifications sent")
            
        except Exception as e:
            self.logger.error(f"❌ Failed to generate alerts: {e}")
            results["errors"] += 1
            
        return results
        
    async def generate_enhanced_report(self, output_format: str = "html") -> str:
        """生成增强报告"""
        self.logger.info(f"📄 Generating enhanced report in {output_format} format...")
        
        try:
            config = ReportConfig(
                title="增强制裁合规监控报告 (Gemini + Firecrawl MCP)",
                subtitle="智能语义分析与风险评估报告",
                author="增强制裁合规监控系统",
                department="合规部 - AI驱动",
                classification="内部使用",
                time_range=f"截至{datetime.now().strftime('%Y年%m月%d日')}",
                output_format=output_format
            )
            
            # 准备增强报告数据
            enhanced_report_data = {
                "sanctions_data": self.sanctions_data,
                "enhanced_news_data": self.enhanced_news_data,
                "risk_assessments": [
                    {
                        "entity_name": ra.entity_name,
                        "entity_type": ra.entity_type,
                        "overall_risk_score": ra.overall_risk_score,
                        "risk_level": ra.risk_level.value,
                        "risk_indicators": ra.risk_indicators,
                        "compliance_issues": ra.compliance_issues,
                        "geographic_risks": ra.geographic_risks,
                        "recommendations": ra.recommendations,
                        "confidence_score": ra.confidence_score,
                        "assessment_timestamp": ra.assessment_timestamp
                    } for ra in self.risk_assessments
                ],
                "intelligent_alerts": self.alerts_data,
                "performance_stats": self.performance_stats
            }
            
            filename, content = self.report_generator.generate_comprehensive_report(
                enhanced_report_data.get("sanctions_data", []),
                enhanced_report_data.get("intelligent_alerts", []),
                enhanced_report_data.get("risk_assessments", []),
                config
            )
            
            # 保存报告文件
            report_path = Path("reports") / filename
            report_path.parent.mkdir(parents=True, exist_ok=True)
            
            if output_format.lower() == "html":
                with open(report_path, 'w', encoding='utf-8') as f:
                    f.write(content.decode('utf-8'))
            else:
                with open(report_path, 'wb') as f:
                    f.write(content)
                    
            self.logger.info(f"✅ Enhanced report saved to {report_path}")
            return str(report_path)
            
        except Exception as e:
            self.logger.error(f"❌ Failed to generate enhanced report: {e}")
            raise
            
    async def save_enhanced_data(self):
        """保存增强数据"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        
        # 保存增强新闻数据
        if self.enhanced_news_data:
            news_file = output_dir / f"enhanced_news_data_{timestamp}.json"
            with open(news_file, 'w', encoding='utf-8') as f:
                json.dump(self.enhanced_news_data, f, ensure_ascii=False, indent=2)
            self.logger.info(f"💾 Enhanced news data saved to {news_file}")
            
        # 保存智能风险评估数据
        if self.risk_assessments:
            risk_file = output_dir / f"intelligent_risk_assessments_{timestamp}.json"
            risk_data = []
            
            for ra in self.risk_assessments:
                risk_item = {
                    "entity_name": ra.entity_name,
                    "entity_type": ra.entity_type,
                    "overall_risk_score": ra.overall_risk_score,
                    "risk_level": ra.risk_level.value,
                    "risk_factors": ra.risk_factors,
                    "risk_indicators": ra.risk_indicators,
                    "compliance_issues": ra.compliance_issues,
                    "geographic_risks": ra.geographic_risks,
                    "temporal_factors": ra.temporal_factors,
                    "recommendations": ra.recommendations,
                    "alert_priority": ra.alert_priority,
                    "confidence_score": ra.confidence_score,
                    "assessment_timestamp": ra.assessment_timestamp,
                    "data_sources": ra.data_sources,
                    "gemini_analysis_summary": {
                        "sanctions_relevance_score": ra.gemini_analysis.sanctions_relevance_score,
                        "risk_level": ra.gemini_analysis.risk_level,
                        "key_topics": ra.gemini_analysis.key_topics,
                        "sentiment": ra.gemini_analysis.sentiment,
                        "ofac_mentions_count": len(ra.gemini_analysis.ofac_mentions),
                        "entities_count": len(ra.gemini_analysis.entities),
                        "language": ra.gemini_analysis.language
                    }
                }
                risk_data.append(risk_item)
            
            with open(risk_file, 'w', encoding='utf-8') as f:
                json.dump(risk_data, f, ensure_ascii=False, indent=2)
            self.logger.info(f"🎯 Intelligent risk assessments saved to {risk_file}")
            
        # 保存智能告警数据
        if self.alerts_data:
            alerts_file = output_dir / f"intelligent_alerts_{timestamp}.json"
            with open(alerts_file, 'w', encoding='utf-8') as f:
                json.dump(self.alerts_data, f, ensure_ascii=False, indent=2)
            self.logger.info(f"🚨 Intelligent alerts saved to {alerts_file}")
            
        # 保存性能统计
        perf_file = output_dir / f"performance_stats_{timestamp}.json"
        with open(perf_file, 'w', encoding='utf-8') as f:
            json.dump(self.performance_stats, f, ensure_ascii=False, indent=2)
        self.logger.info(f"📊 Performance statistics saved to {perf_file}")
        
    async def run_enhanced_monitoring_cycle(self) -> Dict[str, Any]:
        """运行增强监控周期"""
        start_time = datetime.now()
        self.performance_stats["start_time"] = start_time.isoformat()
        
        self.logger.info("🎯 Starting Enhanced Sanctions Compliance Monitoring Cycle...")
        
        try:
            # 初始化系统
            await self.initialize()
            
            # 数据收集
            collection_results = await self.collect_enhanced_data()
            
            # 智能分析
            analysis_results = await self.perform_intelligent_analysis()
            
            # 智能告警生成
            alert_results = await self.generate_intelligent_alerts()
            
            # 生成增强报告
            report_path = await self.generate_enhanced_report()
            
            # 保存增强数据
            await self.save_enhanced_data()
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            self.performance_stats.update({
                "end_time": end_time.isoformat(),
                "total_processing_time": duration
            })
            
            # 汇总结果
            summary = {
                "start_time": start_time.isoformat(),
                "status": "completed",
                "steps": {
                    "initialization": "completed",
                    "enhanced_data_collection": collection_results,
                    "intelligent_analysis": analysis_results,
                    "intelligent_alert_generation": alert_results,
                    "enhanced_report_generation": {
                        "report_path": report_path
                    },
                    "data_saving": "completed"
                },
                "end_time": end_time.isoformat(),
                "duration_seconds": duration,
                "performance_stats": self.performance_stats,
                "enhancement_summary": {
                    "total_sanctions": len(self.sanctions_data),
                    "enhanced_news_articles": len(self.enhanced_news_data),
                    "intelligent_risk_assessments": len(self.risk_assessments),
                    "intelligent_alerts": len(self.alerts_data),
                    "high_risk_items": sum(1 for ra in self.risk_assessments if ra.risk_level.value in ["high", "critical"]),
                    "gemini_api_usage": self.performance_stats["gemini_api_calls"],
                    "average_confidence_score": sum(ra.confidence_score for ra in self.risk_assessments) / max(len(self.risk_assessments), 1)
                }
            }
            
            self.logger.info(f"🎉 Enhanced monitoring cycle completed successfully in {duration:.2f} seconds")
            return summary
            
        except Exception as e:
            self.logger.error(f"❌ Enhanced monitoring cycle failed: {e}")
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            return {
                "start_time": start_time.isoformat(),
                "status": "failed",
                "error": str(e),
                "end_time": end_time.isoformat(),
                "duration_seconds": duration
            }

async def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="Enhanced Sanctions Compliance Monitor with Gemini + Firecrawl MCP")
    parser.add_argument("--config-dir", default="config", help="配置文件目录")
    parser.add_argument("--report-format", default="html", choices=["html", "pdf", "excel"], help="报告格式")
    parser.add_argument("--target-ofac", action="store_true", help="专门收集OFAC新闻")
    parser.add_argument("--incremental", action="store_true", help="增量更新模式（只处理新内容）")
    parser.add_argument("--clean-cache", action="store_true", help="清理过期缓存")
    parser.add_argument("--cache-age", type=int, default=24, help="缓存最大年龄（小时）")
    parser.add_argument("--show-cache-stats", action="store_true", help="显示缓存统计信息")
    
    args = parser.parse_args()
    
    monitor = EnhancedSanctionsComplianceMonitor(args.config_dir)
    
    # 缓存管理功能
    if args.clean_cache:
        print("🧹 Cleaning expired cache entries...")
        monitor = EnhancedSanctionsComplianceMonitor(args.config_dir)
        await monitor.initialize()  # 确保组件已初始化
        async with monitor.enhanced_news_collector as collector:
            cleaned_count = await collector.firecrawl_client.cleanup_cache(args.cache_age * 24)
            print(f"✅ Cleaned {cleaned_count} expired cache entries")
        return
        
    if args.show_cache_stats:
        print("📊 Cache Statistics:")
        monitor = EnhancedSanctionsComplianceMonitor(args.config_dir)
        await monitor.initialize()  # 确保组件已初始化
        async with monitor.enhanced_news_collector as collector:
            stats = collector.firecrawl_client.get_stats()
            cache_stats = stats['cache_stats']
            crawl_stats = stats['crawl_stats']
            
            print(f"   Total cache entries: {cache_stats['total_entries']}")
            print(f"   Total cache size: {cache_stats['total_size_mb']:.1f} MB")
            print(f"   Cache hit rate: {stats['cache_hit_rate']:.1f}%")
            print(f"   Crawl statistics: {crawl_stats}")
            print(f"   Source distribution: {cache_stats['source_types']}")
        return
    
    if args.target_ofac:
        # 专门的OFAC新闻收集模式
        print("🎯 Running targeted OFAC news collection...")
        async with monitor.enhanced_news_collector as collector:
            ofac_news = await collector.collect_targeted_ofac_news()
            print(f"📊 Collected {len(ofac_news)} OFAC-specific articles")
            
            # 保存OFAC专门数据
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            ofac_file = Path("output") / f"targeted_ofac_news_{timestamp}.json"
            ofac_file.parent.mkdir(exist_ok=True)
            
            with open(ofac_file, 'w', encoding='utf-8') as f:
                json.dump(ofac_news, f, ensure_ascii=False, indent=2)
            print(f"💾 OFAC news saved to {ofac_file}")
    else:
        # 完整监控周期
        if args.incremental:
            print("🔄 Running in incremental update mode...")
            
        summary = await monitor.run_enhanced_monitoring_cycle()
        
        print("\n" + "="*80)
        print("🎉 Enhanced Monitoring Cycle Summary (Gemini + Firecrawl MCP)")
        print("="*80)
        
        # 显示缓存效率
        if "cache_stats" in summary.get("performance_stats", {}):
            cache_info = summary["performance_stats"]["cache_stats"]
            print(f"📊 Cache Performance: {cache_info['cache_hit_rate']:.1f}% hit rate, "
                  f"{cache_info['cache_stats']['total_entries']} entries")
        
        print(json.dumps(summary, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    asyncio.run(main())