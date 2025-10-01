"""
舆情监控与风险预警系统演示程序
Public Opinion Monitoring & Risk Early Warning System Demo
"""

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path

# 导入系统模块
from data_collection.data_collector import DataCollector
from analysis.text_analyzer import TextAnalyzer
from alerts.alert_manager import AlertManager
from risk_assessment.risk_evaluator import RiskEvaluator

class SystemDemo:
    """系统演示类"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # 创建必要的目录
        Path("logs").mkdir(exist_ok=True)
        Path("config").mkdir(exist_ok=True)
        
        # 初始化组件
        self.data_collector = DataCollector()
        self.text_analyzer = TextAnalyzer()
        self.alert_manager = AlertManager()
        self.risk_evaluator = RiskEvaluator()
        
    def setup_logging(self):
        """设置日志"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/demo.log'),
                logging.StreamHandler()
            ]
        )
    
    def create_sample_articles(self):
        """创建示例文章数据"""
        return [
            {
                'id': 'demo_001',
                'title': '某大型制造企业Q3财报超预期，营收增长15%',
                'content': '''
                某大型制造企业昨日发布第三季度财报，营收达到500亿元，同比增长15%，
                超出市场预期。公司CEO张先生表示，得益于产品创新和市场拓展，
                公司业绩持续向好。受此消息影响，公司股价今日大涨15%，
                创近一年来新高。分析师认为，该公司未来发展前景乐观，
                建议投资者关注其在新兴市场的布局。
                ''',
                'url': 'https://example.com/news/demo_001',
                'source': '财经日报',
                'published_time': datetime.now(),
                'category': 'finance'
            },
            {
                'id': 'demo_002',
                'title': '某化工公司因环保违规被监管部门处罚',
                'content': '''
                环保部门今日宣布，对某化工公司环保违规行为进行严肃处理，
                处以500万元罚款，并要求其立即停产整改。据调查，该公司
                在生产过程中违规排放废水，对当地水源造成污染。公司股价
                应声下跌12%，市值蒸发约20亿元。公司紧急发布公告表示，
                将全力配合整改，确保生产符合环保标准。这一事件引发了
                投资者对化工行业环保风险的担忧。
                ''',
                'url': 'https://example.com/news/demo_002',
                'source': '环保新闻网',
                'published_time': datetime.now(),
                'category': 'environment'
            },
            {
                'id': 'demo_003',
                'title': '科技巨头宣布重大投资计划，布局人工智能',
                'content': '''
                知名科技企业今日宣布投资100亿元建设人工智能研发中心，
                预计将创造5000个高技术就业岗位。公司董事长表示，
                人工智能是未来科技发展的重要方向，公司将持续加大投入。
                这一消息得到了市场的积极响应，公司股价上涨8%。
                分析人士认为，此举将进一步巩固公司在科技领域的领先地位，
                有望带来长期的竞争优势。
                ''',
                'url': 'https://example.com/news/demo_003',
                'source': '科技日报',
                'published_time': datetime.now(),
                'category': 'technology'
            }
        ]
    
    async def demo_data_collection(self):
        """演示数据采集功能"""
        print("\n" + "="*50)
        print("数据采集功能演示")
        print("="*50)
        
        try:
            # 执行数据采集
            articles = await self.data_collector.start_collection()
            
            print(f"✅ 成功采集到 {len(articles)} 篇文章")
            
            for i, article in enumerate(articles[:3], 1):
                print(f"\n文章 {i}:")
                print(f"  标题: {article.title}")
                print(f"  来源: {article.source}")
                print(f"  发布时间: {article.published_time}")
                print(f"  内容长度: {len(article.content)} 字符")
            
            return [
                {
                    'id': article.id,
                    'title': article.title,
                    'content': article.content,
                    'source': article.source,
                    'published_time': article.published_time,
                    'category': article.category
                }
                for article in articles
            ]
            
        except Exception as e:
            print(f"❌ 数据采集失败: {e}")
            print("使用示例数据继续演示...")
            return self.create_sample_articles()
    
    def demo_text_analysis(self, articles):
        """演示文本分析功能"""
        print("\n" + "="*50)
        print("文本分析功能演示")
        print("="*50)
        
        analysis_results = []
        
        for article in articles:
            try:
                # 执行文本分析
                result = self.text_analyzer.analyze_article(article)
                analysis_results.append(result)
                
                print(f"\n📄 文章: {article['title']}")
                print(f"🎯 情感分析:")
                for sentiment, score in result.sentiment.items():
                    print(f"  {sentiment}: {score:.2f}")
                
                print(f"🏷️ 实体识别:")
                for entity in result.entities[:5]:  # 显示前5个实体
                    print(f"  {entity.text} ({entity.label})")
                
                print(f"🔗 关系抽取:")
                for relation in result.relations[:3]:  # 显示前3个关系
                    print(f"  {relation.subject} -> {relation.predicate} -> {relation.object}")
                
                print(f"🏷️ 关键词: {', '.join(result.keywords[:5])}")
                print(f"⚠️ 风险评分: {result.risk_score:.2f}")
                print(f"📝 摘要: {result.summary}")
                
            except Exception as e:
                print(f"❌ 分析文章 {article['title']} 失败: {e}")
        
        return analysis_results
    
    def demo_risk_assessment(self, articles, analysis_results):
        """演示风险评估功能"""
        print("\n" + "="*50)
        print("风险评估功能演示")
        print("="*50)
        
        risk_assessments = []
        
        for article, analysis in zip(articles, analysis_results):
            try:
                # 执行风险评估
                risk_assessment = self.risk_evaluator.evaluate_comprehensive_risk(
                    article=article,
                    analysis_result=analysis
                )
                risk_assessments.append(risk_assessment)
                
                print(f"\n📊 文章: {article['title']}")
                print(f"🎯 综合风险评分: {risk_assessment.get('overall_risk_score', 0):.2f}")
                print(f"📈 风险等级: {risk_assessment.get('risk_level', 'unknown')}")
                
                risk_factors = risk_assessment.get('risk_factors', {})
                print(f"🔍 风险因子:")
                for factor, score in risk_factors.items():
                    print(f"  {factor}: {score:.2f}")
                
                recommendations = risk_assessment.get('recommendations', [])
                if recommendations:
                    print(f"💡 建议措施:")
                    for rec in recommendations[:3]:
                        print(f"  - {rec}")
                
            except Exception as e:
                print(f"❌ 风险评估失败: {e}")
        
        return risk_assessments
    
    async def demo_alert_system(self, articles, analysis_results):
        """演示预警系统功能"""
        print("\n" + "="*50)
        print("预警系统功能演示")
        print("="*50)
        
        try:
            # 启动预警处理器
            alert_task = asyncio.create_task(
                self.alert_manager.start_alert_processor()
            )
            
            # 模拟触发预警
            for article, analysis in zip(articles, analysis_results):
                analysis_data = {
                    'article_id': analysis.article_id,
                    'title': article.get('title', ''),
                    'risk_score': analysis.risk_score,
                    'sentiment': analysis.sentiment,
                    'keywords': analysis.keywords,
                    'entities': [{'text': e.text, 'label': e.label} for e in analysis.entities],
                    'source': article.get('source', '')
                }
                
                await self.alert_manager.evaluate_and_alert(analysis_data)
            
            # 等待处理完成
            await asyncio.sleep(2)
            
            # 获取预警统计
            stats = self.alert_manager.get_alert_statistics()
            
            print(f"✅ 预警系统运行完成")
            print(f"📊 预警统计:")
            print(f"  总预警数: {stats['total_alerts']}")
            print(f"  成功发送: {stats['sent_successfully']}")
            print(f"  按级别分布:")
            for level, count in stats['by_level'].items():
                print(f"    {level}: {count}")
            
            # 停止预警处理器
            self.alert_manager.stop()
            alert_task.cancel()
            
            # 显示预警历史
            if self.alert_manager.alert_history:
                print(f"\n📋 最新预警:")
                for alert in self.alert_manager.alert_history[-3:]:
                    print(f"  🚨 {alert.title}")
                    print(f"     级别: {alert.level.value}")
                    print(f"     时间: {alert.created_time.strftime('%Y-%m-%d %H:%M:%S')}")
                    print(f"     风险评分: {alert.risk_score:.2f}")
            
        except Exception as e:
            print(f"❌ 预警系统演示失败: {e}")
    
    def demo_dashboard_info(self):
        """演示仪表盘信息"""
        print("\n" + "="*50)
        print("可视化仪表盘信息")
        print("="*50)
        
        print("🌐 Web仪表盘地址: http://localhost:8080")
        print("📊 主要功能:")
        print("  - 实时舆情监控")
        print("  - 风险趋势分析")
        print("  - 情感分布统计")
        print("  - 实体关系图谱")
        print("  - 预警管理界面")
        print("  - 数据源统计")
        
        print("\n🔧 API接口:")
        print("  - GET /api/stats - 系统统计")
        print("  - GET /api/articles - 最新文章")
        print("  - GET /api/alerts - 预警信息")
        print("  - GET /api/risk-trend - 风险趋势")
        print("  - POST /api/analysis/manual - 手动分析")
        print("  - WebSocket /ws - 实时数据推送")
    
    def demo_system_info(self):
        """显示系统信息"""
        print("\n" + "="*50)
        print("系统架构信息")
        print("="*50)
        
        print("🏗️ 系统组件:")
        print("  1. 数据采集层 (data_collection/)")
        print("     - 多源数据采集 (RSS、网站、API)")
        print("     - 实时数据流处理")
        print("     - 数据去重与清洗")
        
        print("  2. 智能分析层 (analysis/)")
        print("     - 文本分词与NLP处理")
        print("     - 情感分析")
        print("     - 实体识别与关系抽取")
        print("     - 话题聚类")
        
        print("  3. 风险评估层 (risk_assessment/)")
        print("     - 多维度风险评分")
        print("     - 风险等级划分")
        print("     - 风险因子分析")
        
        print("  4. 预警通知层 (alerts/)")
        print("     - 智能预警规则")
        print("     - 多渠道通知 (邮件、短信、Webhook)")
        print("     - 预警历史管理")
        
        print("  5. 可视化层 (visualization/)")
        print("     - 实时仪表盘")
        print("     - 交互式图表")
        print("     - 关系图谱")
        
        print("\n⚙️ 配置文件:")
        print("  - config/system_config.json - 系统配置")
        print("  - config/data_sources.json - 数据源配置")
        print("  - config/alert_config.json - 预警配置")
    
    async def run_demo(self):
        """运行完整演示"""
        print("🚀 舆情监控与风险预警系统演示")
        print("=" * 60)
        
        # 设置日志
        self.setup_logging()
        
        try:
            # 1. 数据采集演示
            articles = await self.demo_data_collection()
            
            # 2. 文本分析演示
            analysis_results = self.demo_text_analysis(articles)
            
            # 3. 风险评估演示
            risk_assessments = self.demo_risk_assessment(articles, analysis_results)
            
            # 4. 预警系统演示
            await self.demo_alert_system(articles, analysis_results)
            
            # 5. 仪表盘信息
            self.demo_dashboard_info()
            
            # 6. 系统信息
            self.demo_system_info()
            
            print("\n" + "="*60)
            print("✅ 演示完成！")
            print("💡 提示: 运行 'python main.py' 启动完整系统")
            print("🌐 然后访问 http://localhost:8080 查看仪表盘")
            print("="*60)
            
        except Exception as e:
            print(f"❌ 演示过程中发生错误: {e}")
            import traceback
            traceback.print_exc()

async def main():
    """主函数"""
    demo = SystemDemo()
    await demo.run_demo()

if __name__ == "__main__":
    asyncio.run(main())
