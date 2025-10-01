"""
舆情监控与风险预警系统主程序
Public Opinion Monitoring & Risk Early Warning System Main Application
"""

import asyncio
import logging
import json
import signal
import sys
from datetime import datetime
from typing import Dict, Any, List
from pathlib import Path

# 导入各模块
from data_collection.data_collector import DataCollector, RealTimeCollector
from analysis.text_analyzer import TextAnalyzer
from alerts.alert_manager import AlertManager
from risk_assessment.risk_evaluator import EnhancedRiskEvaluator

# 导入Web框架
from fastapi import FastAPI, WebSocket, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn

class PublicOpinionMonitoringSystem:
    """舆情监控系统主类"""
    
    def __init__(self, config_path: str = "config/system_config.json"):
        self.logger = self._setup_logging()
        self.config = self._load_config(config_path)
        
        # 初始化各组件
        self.data_collector = DataCollector()
        self.real_time_collector = None
        self.text_analyzer = TextAnalyzer()
        self.risk_evaluator = RiskEvaluator()
        self.alert_manager = AlertManager()
        
        # 运行状态
        self.is_running = False
        self.tasks = []
        
        # Web应用
        self.app = self._create_web_app()
        
        # 实时数据存储
        self.latest_articles = []
        self.system_stats = {
            "total_articles": 0,
            "risk_events": 0,
            "avg_risk_score": 0.0,
            "alerts_today": 0,
            "last_update": datetime.now().isoformat()
        }

    def _setup_logging(self) -> logging.Logger:
        """设置日志"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/system.log'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """加载系统配置"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.warning(f"配置文件 {config_path} 未找到，使用默认配置")
            return self._get_default_config()

    def _get_default_config(self) -> Dict[str, Any]:
        """默认系统配置"""
        return {
            "system": {
                "name": "舆情监控与风险预警系统",
                "version": "1.0.0",
                "update_interval": 300,  # 秒
                "max_articles_cache": 1000
            },
            "web_server": {
                "host": "0.0.0.0",
                "port": 8080,
                "debug": False
            },
            "data_retention": {
                "articles_days": 30,
                "alerts_days": 90,
                "analytics_days": 365
            }
        }

    def _create_web_app(self) -> FastAPI:
        """创建Web应用"""
        app = FastAPI(
            title="舆情监控与风险预警系统",
            description="Public Opinion Monitoring & Risk Early Warning System",
            version="1.0.0"
        )

        # 静态文件服务
        app.mount("/static", StaticFiles(directory="visualization"), name="static")

        # 路由定义
        @app.get("/")
        async def dashboard():
            """仪表盘页面"""
            with open("visualization/dashboard.html", "r", encoding="utf-8") as f:
                return HTMLResponse(content=f.read())

        @app.get("/api/stats")
        async def get_system_stats():
            """获取系统统计信息"""
            return JSONResponse(content=self.system_stats)

        @app.get("/api/articles")
        async def get_latest_articles(limit: int = 50):
            """获取最新文章"""
            return JSONResponse(content=self.latest_articles[-limit:])

        @app.get("/api/alerts")
        async def get_alerts():
            """获取预警信息"""
            stats = self.alert_manager.get_alert_statistics()
            return JSONResponse(content=stats)

        @app.get("/api/risk-trend")
        async def get_risk_trend(days: int = 7):
            """获取风险趋势数据"""
            # 模拟风险趋势数据
            import random
            from datetime import timedelta
            
            trend_data = []
            for i in range(days):
                date = datetime.now() - timedelta(days=days-1-i)
                trend_data.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "risk_score": round(random.uniform(0.2, 0.8), 2),
                    "article_count": random.randint(50, 200)
                })
            
            return JSONResponse(content=trend_data)

        @app.websocket("/ws")
        async def websocket_endpoint(websocket: WebSocket):
            """WebSocket实时数据推送"""
            await websocket.accept()
            try:
                while True:
                    # 发送最新统计数据
                    await websocket.send_json(self.system_stats)
                    await asyncio.sleep(5)  # 每5秒推送一次
            except Exception as e:
                self.logger.error(f"WebSocket连接错误: {e}")

        @app.post("/api/analysis/manual")
        async def manual_analysis(article_data: Dict[str, Any]):
            """手动分析文章"""
            try:
                result = self.text_analyzer.analyze_article(article_data)
                
                # 转换为可序列化的格式
                analysis_data = {
                    "article_id": result.article_id,
                    "sentiment": result.sentiment,
                    "entities": [{"text": e.text, "label": e.label, "confidence": e.confidence} 
                               for e in result.entities],
                    "relations": [{"subject": r.subject, "predicate": r.predicate, 
                                 "object": r.object, "confidence": r.confidence} 
                                for r in result.relations],
                    "keywords": result.keywords,
                    "risk_score": result.risk_score,
                    "summary": result.summary
                }
                
                return JSONResponse(content=analysis_data)
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

        @app.post("/api/prediction/trend")
        async def predict_trend(request: Dict[str, Any]):
            """LLM趋势预测"""
            try:
                entity = request.get("entity")
                prediction_days = request.get("prediction_days", 7)
                
                if not entity:
                    raise HTTPException(status_code=400, detail="实体名称不能为空")
                
                # 使用增强型风险评估器进行预测
                if hasattr(self.risk_evaluator, 'llm_predictor') and self.risk_evaluator.llm_predictor:
                    # 获取历史数据
                    trend_data = self.risk_evaluator.get_entity_trend_data(entity)
                    
                    if len(trend_data["dates"]) < 3:
                        return JSONResponse(content={
                            "error": "历史数据不足，无法进行AI预测",
                            "fallback": "请等待系统收集更多数据"
                        })
                    
                    # 构建历史数据
                    from prediction.llm_trend_predictor import HistoricalData
                    historical_data = HistoricalData(
                        dates=trend_data["dates"],
                        risk_scores=trend_data["risk_scores"],
                        sentiment_scores=trend_data["sentiment_scores"],
                        article_counts=trend_data["article_counts"],
                        key_events=trend_data["recent_events"],
                        entities_mentioned=[entity]
                    )
                    
                    # 执行预测
                    prediction = await self.risk_evaluator.llm_predictor.predict_trend(
                        entity, historical_data, prediction_days
                    )
                    
                    # 转换为可序列化格式
                    result = {
                        "entity": prediction.entity,
                        "prediction_horizon": prediction.prediction_horizon,
                        "risk_trend": prediction.risk_trend,
                        "confidence_score": prediction.confidence_score,
                        "predicted_risk_scores": prediction.predicted_risk_scores,
                        "key_factors": prediction.key_factors,
                        "reasoning": prediction.reasoning,
                        "potential_events": prediction.potential_events,
                        "recommendation": prediction.recommendation,
                        "prediction_time": prediction.prediction_time.isoformat()
                    }
                    
                    return JSONResponse(content=result)
                else:
                    return JSONResponse(content={
                        "error": "LLM趋势预测功能未启用",
                        "fallback": "请检查配置文件中的LLM设置"
                    })
                    
            except Exception as e:
                self.logger.error(f"趋势预测失败: {e}")
                raise HTTPException(status_code=500, detail=str(e))

        @app.get("/api/prediction/batch/{entities}")
        async def batch_predict_trends(entities: str, prediction_days: int = 7):
            """批量趋势预测"""
            try:
                entity_list = entities.split(",")
                
                if hasattr(self.risk_evaluator, 'llm_predictor') and self.risk_evaluator.llm_predictor:
                    # 准备批量数据
                    entities_data = {}
                    for entity in entity_list:
                        trend_data = self.risk_evaluator.get_entity_trend_data(entity.strip())
                        
                        if len(trend_data["dates"]) >= 3:
                            from prediction.llm_trend_predictor import HistoricalData
                            entities_data[entity.strip()] = HistoricalData(
                                dates=trend_data["dates"],
                                risk_scores=trend_data["risk_scores"],
                                sentiment_scores=trend_data["sentiment_scores"],
                                article_counts=trend_data["article_counts"],
                                key_events=trend_data["recent_events"],
                                entities_mentioned=[entity.strip()]
                            )
                    
                    if not entities_data:
                        return JSONResponse(content={
                            "error": "所有实体的历史数据都不足",
                            "entities": entity_list
                        })
                    
                    # 执行批量预测
                    predictions = await self.risk_evaluator.llm_predictor.predict_multiple_entities(
                        entities_data, prediction_days
                    )
                    
                    # 生成报告
                    report = self.risk_evaluator.llm_predictor.generate_trend_report(predictions)
                    
                    return JSONResponse(content=report)
                else:
                    return JSONResponse(content={
                        "error": "LLM趋势预测功能未启用"
                    })
                    
            except Exception as e:
                self.logger.error(f"批量趋势预测失败: {e}")
                raise HTTPException(status_code=500, detail=str(e))

        @app.get("/api/prediction/entities")
        async def get_available_entities():
            """获取可预测的实体列表"""
            try:
                entities_with_data = []
                
                # 从历史数据中获取有足够数据的实体
                if hasattr(self.risk_evaluator, 'historical_data'):
                    for entity, data in self.risk_evaluator.historical_data.items():
                        if len(data["dates"]) >= 3:
                            entities_with_data.append({
                                "entity": entity,
                                "data_points": len(data["dates"]),
                                "latest_date": data["dates"][-1] if data["dates"] else None,
                                "avg_risk_score": sum(data["risk_scores"]) / len(data["risk_scores"]) if data["risk_scores"] else 0
                            })
                
                return JSONResponse(content={
                    "available_entities": entities_with_data,
                    "total_count": len(entities_with_data)
                })
                
            except Exception as e:
                self.logger.error(f"获取可预测实体失败: {e}")
                raise HTTPException(status_code=500, detail=str(e))

        @app.get("/api/prediction/config")
        async def get_prediction_config():
            """获取预测配置信息"""
            try:
                if hasattr(self.risk_evaluator, 'config'):
                    config_info = {
                        "llm_enabled": self.risk_evaluator.config.get("enable_llm_prediction", False),
                        "model": self.risk_evaluator.config.get("llm_config", {}).get("model", "未配置"),
                        "prediction_days": self.risk_evaluator.config.get("llm_config", {}).get("prediction_days", 7),
                        "cache_ttl_minutes": self.risk_evaluator.config.get("llm_config", {}).get("cache_ttl_minutes", 30),
                        "scheduled_entities": self.risk_evaluator.config.get("prediction_schedule", {}).get("entities", [])
                    }
                else:
                    config_info = {
                        "llm_enabled": False,
                        "error": "配置未加载"
                    }
                
                return JSONResponse(content=config_info)
                
            except Exception as e:
                self.logger.error(f"获取预测配置失败: {e}")
                raise HTTPException(status_code=500, detail=str(e))

        return app

    async def start_system(self):
        """启动系统"""
        self.logger.info("启动舆情监控与风险预警系统")
        self.is_running = True

        try:
            # 启动各个组件
            await self._start_components()
            
            # 设置信号处理
            self._setup_signal_handlers()
            
            # 启动Web服务器
            await self._start_web_server()
            
        except Exception as e:
            self.logger.error(f"系统启动失败: {e}")
            await self.stop_system()
            raise

    async def _start_components(self):
        """启动各个组件"""
        # 启动预警管理器
        alert_task = asyncio.create_task(self.alert_manager.start_alert_processor())
        self.tasks.append(alert_task)

        # 启动实时数据采集
        self.real_time_collector = RealTimeCollector(
            self.data_collector, 
            interval=self.config.get("system", {}).get("update_interval", 300)
        )
        
        collection_task = asyncio.create_task(
            self.real_time_collector.start_real_time_collection(
                callback=self._process_new_articles
            )
        )
        self.tasks.append(collection_task)

        # 启动定期清理任务
        cleanup_task = asyncio.create_task(self._periodic_cleanup())
        self.tasks.append(cleanup_task)

        self.logger.info("所有组件启动完成")

    async def _process_new_articles(self, articles: List[Dict[str, Any]]):
        """处理新采集的文章"""
        try:
            # 分析文章
            analysis_results = self.text_analyzer.analyze_batch(articles)
            
            processed_articles = []
            for i, result in enumerate(analysis_results):
                # 风险评估
                risk_assessment = self.risk_evaluator.evaluate_comprehensive_risk(
                    article=articles[i],
                    analysis_result=result
                )
                
                # 准备数据
                article_data = {
                    **articles[i],
                    "analysis": {
                        "sentiment": result.sentiment,
                        "entities": [{"text": e.text, "label": e.label} for e in result.entities],
                        "keywords": result.keywords,
                        "risk_score": result.risk_score,
                        "summary": result.summary
                    },
                    "risk_assessment": risk_assessment,
                    "processed_time": datetime.now().isoformat()
                }
                
                processed_articles.append(article_data)
                
                # 检查是否需要预警
                await self.alert_manager.evaluate_and_alert(article_data)

            # 更新缓存
            self.latest_articles.extend(processed_articles)
            max_cache = self.config.get("system", {}).get("max_articles_cache", 1000)
            if len(self.latest_articles) > max_cache:
                self.latest_articles = self.latest_articles[-max_cache:]

            # 更新统计信息
            self._update_system_stats(processed_articles)
            
            self.logger.info(f"处理了 {len(processed_articles)} 篇新文章")

        except Exception as e:
            self.logger.error(f"处理新文章时出错: {e}")

    def _update_system_stats(self, articles: List[Dict[str, Any]]):
        """更新系统统计信息"""
        self.system_stats["total_articles"] += len(articles)
        
        # 计算风险事件数量
        high_risk_articles = [
            a for a in articles 
            if a.get("analysis", {}).get("risk_score", 0) > 0.7
        ]
        self.system_stats["risk_events"] += len(high_risk_articles)
        
        # 计算平均风险评分
        if articles:
            risk_scores = [
                a.get("analysis", {}).get("risk_score", 0) 
                for a in articles
            ]
            avg_risk = sum(risk_scores) / len(risk_scores)
            # 使用移动平均
            current_avg = self.system_stats["avg_risk_score"]
            self.system_stats["avg_risk_score"] = round(
                (current_avg * 0.9 + avg_risk * 0.1), 3
            )
        
        self.system_stats["last_update"] = datetime.now().isoformat()

    async def _periodic_cleanup(self):
        """定期清理任务"""
        while self.is_running:
            try:
                # 每小时执行一次清理
                await asyncio.sleep(3600)
                
                # 清理过期文章
                retention_days = self.config.get("data_retention", {}).get("articles_days", 30)
                cutoff_time = datetime.now().timestamp() - (retention_days * 24 * 3600)
                
                self.latest_articles = [
                    article for article in self.latest_articles
                    if datetime.fromisoformat(
                        article.get("processed_time", datetime.now().isoformat())
                    ).timestamp() > cutoff_time
                ]
                
                self.logger.info("执行定期清理任务")
                
            except Exception as e:
                self.logger.error(f"定期清理任务出错: {e}")

    async def _start_web_server(self):
        """启动Web服务器"""
        config = self.config.get("web_server", {})
        host = config.get("host", "0.0.0.0")
        port = config.get("port", 8080)
        
        self.logger.info(f"启动Web服务器: http://{host}:{port}")
        
        # 使用uvicorn启动
        server_config = uvicorn.Config(
            self.app,
            host=host,
            port=port,
            log_level="info"
        )
        server = uvicorn.Server(server_config)
        await server.serve()

    def _setup_signal_handlers(self):
        """设置信号处理器"""
        def signal_handler(signum, frame):
            self.logger.info(f"收到信号 {signum}，开始关闭系统")
            asyncio.create_task(self.stop_system())

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

    async def stop_system(self):
        """停止系统"""
        self.logger.info("正在停止舆情监控系统")
        self.is_running = False

        # 停止实时采集
        if self.real_time_collector:
            self.real_time_collector.stop()

        # 停止预警管理器
        self.alert_manager.stop()

        # 取消所有任务
        for task in self.tasks:
            task.cancel()

        # 等待任务完成
        if self.tasks:
            await asyncio.gather(*self.tasks, return_exceptions=True)

        self.logger.info("系统已停止")

    def get_system_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        return {
            "running": self.is_running,
            "components": {
                "data_collector": bool(self.real_time_collector),
                "text_analyzer": bool(self.text_analyzer),
                "alert_manager": bool(self.alert_manager),
                "risk_evaluator": bool(self.risk_evaluator)
            },
            "stats": self.system_stats,
            "config": self.config.get("system", {}),
            "tasks_count": len(self.tasks)
        }

# 主程序入口
async def main():
    """主程序"""
    # 确保目录存在
    Path("logs").mkdir(exist_ok=True)
    Path("config").mkdir(exist_ok=True)
    
    # 创建系统实例
    system = PublicOpinionMonitoringSystem()
    
    try:
        # 启动系统
        await system.start_system()
    except KeyboardInterrupt:
        print("\n收到中断信号，正在关闭系统...")
    except Exception as e:
        print(f"系统运行错误: {e}")
    finally:
        await system.stop_system()

if __name__ == "__main__":
    # 运行主程序
    asyncio.run(main())
