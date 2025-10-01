"""
Sanctions Compliance Monitor - Main Entry Point
制裁合规监控系统 - 主入口文件
"""
import asyncio
import logging
import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

from data_collection.sanctions_collector import SanctionsCollector
from data_collection.news_collector import NewsCollector
from analysis.text_analyzer import SanctionsTextAnalyzer
from risk_assessment.risk_evaluator import SanctionsRiskEvaluator
from alerts.alert_manager import AlertManager
from reports.report_generator import ComplianceReportGenerator, ReportConfig
# from visualization.dashboard import start_dashboard_server  # [暫時註釋] 無此模組

class SanctionsComplianceMonitor:
    """制裁合规监控系统主类"""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.logger = self._setup_logger()
        
        # 初始化组件
        self.sanctions_collector = None
        self.news_collector = None
        self.text_analyzer = None
        self.risk_evaluator = None
        self.alert_manager = None
        self.report_generator = None
        
        # 数据存储
        self.sanctions_data = []
        self.news_data = []
        self.analysis_results = []
        self.alerts_data = []
        
    def _setup_logger(self) -> logging.Logger:
        """设置日志"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('sanctions_monitor.log', encoding='utf-8')
            ]
        )
        
        logger = logging.getLogger(__name__)
        return logger
        
    async def initialize(self):
        """初始化系统组件"""
        self.logger.info("Initializing Sanctions Compliance Monitor...")
        
        try:
            # 初始化各组件
            self.sanctions_collector = SanctionsCollector(
                str(self.config_dir / "sanctions_sources.json")
            )
            
            self.news_collector = NewsCollector(
                str(self.config_dir / "news_sources.json")
            )
            
            self.text_analyzer = SanctionsTextAnalyzer(
                str(self.config_dir / "risk_keywords.json")
            )
            
            self.risk_evaluator = SanctionsRiskEvaluator()
            
            self.alert_manager = AlertManager(
                str(self.config_dir / "alert_rules.json")
            )
            
            self.report_generator = ComplianceReportGenerator()
            
            self.logger.info("All components initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize components: {e}")
            raise
            
    async def collect_data(self) -> Dict[str, int]:
        """收集所有数据"""
        self.logger.info("Starting data collection...")
        
        results = {"sanctions": 0, "news": 0, "errors": 0}
        
        # 收集制裁数据
        try:
            async with self.sanctions_collector as collector:
                sanctions = await collector.collect_all_sanctions()
                self.sanctions_data = collector.sanctions_to_dict(sanctions)
                results["sanctions"] = len(self.sanctions_data)
                self.logger.info(f"Collected {results['sanctions']} sanctions entries")
        except Exception as e:
            self.logger.error(f"Failed to collect sanctions data: {e}")
            results["errors"] += 1
            
        # 收集新闻数据
        try:
            async with self.news_collector as collector:
                news = await collector.collect_all_news()
                self.news_data = news
                results["news"] = len(self.news_data)
                self.logger.info(f"Collected {results['news']} news articles")
        except Exception as e:
            self.logger.error(f"Failed to collect news data: {e}")
            results["errors"] += 1
            
        return results
        
    async def analyze_data(self) -> Dict[str, int]:
        """分析收集的数据"""
        self.logger.info("Starting data analysis...")
        
        results = {"analyzed": 0, "alerts": 0, "errors": 0}
        
        # 准备分析文本
        texts_to_analyze = []
        
        # 添加新闻文本
        for news in self.news_data:
            texts_to_analyze.append({
                "content": news.get("content", ""),
                "source": news.get("source", "news"),
                "url": news.get("url", ""),
                "title": news.get("title", "")
            })
            
        # 分析文本
        try:
            analysis_results = self.text_analyzer.batch_analyze(texts_to_analyze)
            self.analysis_results = [
                {
                    "text": result.text,
                    "language": result.language,
                    "entities": result.entities,
                    "sanctions_keywords": result.sanctions_keywords,
                    "risk_score": result.risk_score,
                    "sentiment": result.sentiment,
                    "geographic_mentions": result.geographic_mentions,
                    "compliance_terms": result.compliance_terms,
                    "summary": result.summary,
                    "timestamp": datetime.now().isoformat()
                }
                for result in analysis_results
            ]
            
            results["analyzed"] = len(self.analysis_results)
            self.logger.info(f"Analyzed {results['analyzed']} texts")
            
        except Exception as e:
            self.logger.error(f"Failed to analyze data: {e}")
            results["errors"] += 1
            
        return results
        
    async def generate_alerts(self) -> Dict[str, int]:
        """生成预警"""
        self.logger.info("Generating alerts...")
        
        results = {"alerts": 0, "notifications_sent": 0, "errors": 0}
        
        try:
            all_alerts = []
            
            # 基于分析结果生成预警
            for analysis_result in self.analysis_results:
                # 转换为分析结果对象
                from collections import namedtuple
                AnalysisResult = namedtuple('AnalysisResult', analysis_result.keys())
                result_obj = AnalysisResult(**analysis_result)
                
                # 评估预警条件
                alerts = await self.alert_manager.evaluate_alert_conditions(result_obj)
                all_alerts.extend(alerts)
                
            # 发送预警通知
            notification_results = {}
            for alert in all_alerts:
                send_results = await self.alert_manager.send_alert(alert)
                for channel, success in send_results.items():
                    if success:
                        notification_results[channel] = notification_results.get(channel, 0) + 1
                        
            # 保存预警数据
            self.alerts_data = [
                {
                    "id": alert.id,
                    "title": alert.title,
                    "description": alert.description,
                    "level": alert.level.value,
                    "status": alert.status.value,
                    "source": alert.source,
                    "entity_name": alert.entity_name,
                    "entity_type": alert.entity_type,
                    "risk_score": alert.risk_score,
                    "keywords": alert.keywords,
                    "geographic_mentions": alert.geographic_mentions,
                    "timestamp": alert.timestamp.isoformat(),
                    "metadata": alert.metadata
                }
                for alert in all_alerts
            ]
            
            results["alerts"] = len(all_alerts)
            results["notifications_sent"] = sum(notification_results.values())
            
            self.logger.info(f"Generated {results['alerts']} alerts, sent {results['notifications_sent']} notifications")
            
        except Exception as e:
            self.logger.error(f"Failed to generate alerts: {e}")
            results["errors"] += 1
            
        return results
        
    async def generate_report(self, output_format: str = "html") -> str:
        """生成报告"""
        self.logger.info(f"Generating report in {output_format} format...")
        
        try:
            config = ReportConfig(
                title="制裁合规监控报告",
                subtitle="自动生成报告",
                author="制裁合规监控系统",
                department="合规部",
                classification="内部使用",
                time_range=f"截至{datetime.now().strftime('%Y年%m月%d日')}",
                output_format=output_format
            )
            
            filename, content = self.report_generator.generate_comprehensive_report(
                self.sanctions_data,
                self.alerts_data,
                self.analysis_results,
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
                    
            self.logger.info(f"Report saved to {report_path}")
            return str(report_path)
            
        except Exception as e:
            self.logger.error(f"Failed to generate report: {e}")
            raise
            
    def save_data(self, output_dir: str = "output"):
        """保存所有数据到文件"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # 保存制裁数据
        if self.sanctions_data:
            sanctions_file = output_path / f"sanctions_data_{timestamp}.json"
            with open(sanctions_file, 'w', encoding='utf-8') as f:
                json.dump(self.sanctions_data, f, ensure_ascii=False, indent=2)
            self.logger.info(f"Sanctions data saved to {sanctions_file}")
            
        # 保存新闻数据
        if self.news_data:
            news_file = output_path / f"news_data_{timestamp}.json"
            with open(news_file, 'w', encoding='utf-8') as f:
                json.dump(self.news_data, f, ensure_ascii=False, indent=2)
            self.logger.info(f"News data saved to {news_file}")
            
        # 保存分析结果
        if self.analysis_results:
            analysis_file = output_path / f"analysis_results_{timestamp}.json"
            with open(analysis_file, 'w', encoding='utf-8') as f:
                json.dump(self.analysis_results, f, ensure_ascii=False, indent=2)
            self.logger.info(f"Analysis results saved to {analysis_file}")
            
        # 保存预警数据
        if self.alerts_data:
            alerts_file = output_path / f"alerts_data_{timestamp}.json"
            with open(alerts_file, 'w', encoding='utf-8') as f:
                json.dump(self.alerts_data, f, ensure_ascii=False, indent=2)
            self.logger.info(f"Alerts data saved to {alerts_file}")
            
    async def run_full_cycle(self) -> Dict[str, Any]:
        """运行完整的监控周期"""
        self.logger.info("Starting full monitoring cycle...")
        
        start_time = datetime.now()
        summary = {
            "start_time": start_time.isoformat(),
            "status": "running",
            "steps": {}
        }
        
        try:
            # 1. 初始化
            await self.initialize()
            summary["steps"]["initialization"] = "completed"
            
            # 2. 数据收集
            collect_results = await self.collect_data()
            summary["steps"]["data_collection"] = collect_results
            
            # 3. 数据分析
            analysis_results = await self.analyze_data()
            summary["steps"]["data_analysis"] = analysis_results
            
            # 4. 预警生成
            alert_results = await self.generate_alerts()
            summary["steps"]["alert_generation"] = alert_results
            
            # 5. 生成报告
            report_path = await self.generate_report()
            summary["steps"]["report_generation"] = {"report_path": report_path}
            
            # 6. 保存数据
            self.save_data()
            summary["steps"]["data_saving"] = "completed"
            
            # 完成
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            summary.update({
                "end_time": end_time.isoformat(),
                "duration_seconds": duration,
                "status": "completed",
                "total_sanctions": len(self.sanctions_data),
                "total_news": len(self.news_data),
                "total_analyses": len(self.analysis_results),
                "total_alerts": len(self.alerts_data)
            })
            
            self.logger.info(f"Full monitoring cycle completed in {duration:.2f} seconds")
            
        except Exception as e:
            summary["status"] = "error"
            summary["error"] = str(e)
            self.logger.error(f"Full monitoring cycle failed: {e}")
            raise
            
        return summary

async def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="制裁合规监控系统")
    parser.add_argument("--mode", choices=["collect", "analyze", "alert", "report", "full", "dashboard"], 
                       default="full", help="运行模式")
    parser.add_argument("--config-dir", default="config", help="配置文件目录")
    parser.add_argument("--output-dir", default="output", help="输出目录")
    parser.add_argument("--report-format", choices=["html", "pdf", "excel"], 
                       default="html", help="报告格式")
    parser.add_argument("--dashboard-port", type=int, default=8080, help="仪表盘端口")
    
    args = parser.parse_args()
    
    # 创建监控系统实例
    monitor = SanctionsComplianceMonitor(args.config_dir)
    
    try:
        if args.mode == "dashboard":
            # 启动仪表盘服务器
            print(f"Starting dashboard server on port {args.dashboard_port}")
            print(f"Open http://localhost:{args.dashboard_port} in your browser")
            await start_dashboard_server(args.dashboard_port)
            
        elif args.mode == "full":
            # 运行完整周期
            summary = await monitor.run_full_cycle()
            print("\n=== Monitoring Cycle Summary ===")
            print(json.dumps(summary, indent=2, ensure_ascii=False))
            
        elif args.mode == "collect":
            # 仅收集数据
            await monitor.initialize()
            results = await monitor.collect_data()
            monitor.save_data(args.output_dir)
            print(f"Data collection completed: {results}")
            
        elif args.mode == "analyze":
            # 仅分析数据（需要先有数据）
            await monitor.initialize()
            await monitor.collect_data()
            results = await monitor.analyze_data()
            monitor.save_data(args.output_dir)
            print(f"Data analysis completed: {results}")
            
        elif args.mode == "alert":
            # 仅生成预警
            await monitor.initialize()
            await monitor.collect_data()
            await monitor.analyze_data()
            results = await monitor.generate_alerts()
            monitor.save_data(args.output_dir)
            print(f"Alert generation completed: {results}")
            
        elif args.mode == "report":
            # 仅生成报告（需要先有数据）
            await monitor.initialize()
            await monitor.collect_data()
            await monitor.analyze_data()
            await monitor.generate_alerts()
            report_path = await monitor.generate_report(args.report_format)
            print(f"Report generated: {report_path}")
            
    except KeyboardInterrupt:
        print("\nMonitoring interrupted by user")
    except Exception as e:
        print(f"Error: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())
