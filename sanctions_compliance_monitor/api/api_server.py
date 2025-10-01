"""
API Server
API服务器
"""
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import asyncio
import logging
import json
import uuid
from datetime import datetime
from pathlib import Path

# 导入项目模块
import sys
sys.path.append(str(Path(__file__).parent.parent))

from database.database_manager import DatabaseManager
from data_collection.sanctions_collector import SanctionsCollector
from data_collection.news_collector import NewsCollector
from analysis.text_analyzer import SanctionsTextAnalyzer
from risk_assessment.risk_evaluator import SanctionsRiskEvaluator
from alerts.alert_manager import AlertManager
from reports.report_generator import ComplianceReportGenerator, ReportConfig

# Pydantic模型
class AnalyzeTextRequest(BaseModel):
    text: str
    language: str = "auto"

class AlertStatusUpdate(BaseModel):
    status: str
    user: Optional[str] = None

class ReportRequest(BaseModel):
    format: str = "html"
    time_range: str = "30d"
    include_charts: bool = True

class MonitoringRequest(BaseModel):
    mode: str = "full"  # collect, analyze, alert, report, full

# WebSocket连接管理
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.logger = logging.getLogger(__name__)

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        self.logger.info(f"WebSocket connection established. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        self.logger.info(f"WebSocket connection closed. Total: {len(self.active_connections)}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        try:
            await websocket.send_text(message)
        except Exception as e:
            self.logger.error(f"Failed to send personal message: {e}")

    async def broadcast(self, message: str):
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                self.logger.error(f"Failed to broadcast message: {e}")
                disconnected.append(connection)
        
        # 清理断开的连接
        for connection in disconnected:
            self.disconnect(connection)

# 创建FastAPI应用
app = FastAPI(
    title="制裁合规监控系统 API",
    description="Sanctions Compliance Monitor API",
    version="1.0.0"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局变量
db_manager = DatabaseManager()
connection_manager = ConnectionManager()
logger = logging.getLogger(__name__)

# 初始化系统组件
sanctions_collector = None
news_collector = None
text_analyzer = None
risk_evaluator = None
alert_manager = None
report_generator = None

@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    global sanctions_collector, news_collector, text_analyzer
    global risk_evaluator, alert_manager, report_generator
    
    logger.info("Starting Sanctions Compliance Monitor API...")
    
    # 初始化数据库
    await db_manager.initialize()
    
    # 初始化组件
    try:
        sanctions_collector = SanctionsCollector("config/sanctions_sources.json")
        news_collector = NewsCollector("config/news_sources.json")
        text_analyzer = SanctionsTextAnalyzer("config/risk_keywords.json")
        risk_evaluator = SanctionsRiskEvaluator()
        alert_manager = AlertManager("config/alert_rules.json")
        report_generator = ComplianceReportGenerator()
        
        logger.info("All components initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize components: {e}")

# 健康检查
@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/api/status")
async def get_system_status():
    """获取系统状态"""
    try:
        stats = await db_manager.get_statistics()
        return {
            "status": "running",
            "components": {
                "database": "connected",
                "sanctions_collector": "ready" if sanctions_collector else "not initialized",
                "news_collector": "ready" if news_collector else "not initialized",
                "text_analyzer": "ready" if text_analyzer else "not initialized",
                "alert_manager": "ready" if alert_manager else "not initialized"
            },
            "statistics": stats,
            "websocket_connections": len(connection_manager.active_connections)
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}

# 制裁数据API
@app.get("/api/sanctions")
async def get_sanctions(
    limit: int = 100,
    offset: int = 0,
    search: Optional[str] = None,
    source: Optional[str] = None
):
    """获取制裁数据"""
    try:
        sanctions = await db_manager.get_sanctions(limit, offset, search, source)
        total = await db_manager.get_sanctions_count(search, source)
        
        return {
            "data": sanctions,
            "total": total,
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/sanctions/collect")
async def collect_sanctions():
    """手动触发制裁数据收集"""
    try:
        if not sanctions_collector:
            raise HTTPException(status_code=503, detail="Sanctions collector not initialized")
            
        async with sanctions_collector as collector:
            sanctions = await collector.collect_all_sanctions()
            sanctions_data = collector.sanctions_to_dict(sanctions)
            
        # 保存到数据库
        saved_count = await db_manager.save_sanctions(sanctions_data)
        
        # 广播更新
        await connection_manager.broadcast(json.dumps({
            "type": "sanctions_update",
            "count": saved_count,
            "timestamp": datetime.now().isoformat()
        }))
        
        return {"message": f"Collected {saved_count} sanctions", "count": saved_count}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 新闻数据API
@app.get("/api/news")
async def get_news(
    limit: int = 100,
    offset: int = 0,
    search: Optional[str] = None,
    source: Optional[str] = None
):
    """获取新闻数据"""
    try:
        news = await db_manager.get_news(limit, offset, search, source)
        return {"data": news}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/news/collect")
async def collect_news():
    """手动触发新闻数据收集"""
    try:
        if not news_collector:
            raise HTTPException(status_code=503, detail="News collector not initialized")
            
        async with news_collector as collector:
            news_data = await collector.collect_all_news()
            
        # 保存到数据库
        saved_count = await db_manager.save_news(news_data)
        
        # 广播更新
        await connection_manager.broadcast(json.dumps({
            "type": "news_update",
            "count": saved_count,
            "timestamp": datetime.now().isoformat()
        }))
        
        return {"message": f"Collected {saved_count} news articles", "count": saved_count}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 文本分析API
@app.post("/api/analyze")
async def analyze_text(request: AnalyzeTextRequest):
    """分析文本内容"""
    try:
        if not text_analyzer:
            raise HTTPException(status_code=503, detail="Text analyzer not initialized")
            
        # 执行分析
        result = text_analyzer.analyze_text(request.text, request.language)
        
        # 转换为字典格式
        analysis_result = {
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
        
        return analysis_result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 预警API
@app.get("/api/alerts")
async def get_alerts(
    limit: int = 100,
    offset: int = 0,
    level: Optional[str] = None,
    status: Optional[str] = None
):
    """获取预警数据"""
    try:
        alerts = await db_manager.get_alerts(limit, offset, level, status)
        return {"data": alerts}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.patch("/api/alerts/{alert_id}/status")
async def update_alert_status(alert_id: str, request: AlertStatusUpdate):
    """更新预警状态"""
    try:
        success = await db_manager.update_alert_status(
            alert_id, request.status, request.user
        )
        
        if success:
            # 广播状态更新
            await connection_manager.broadcast(json.dumps({
                "type": "alert_status_update",
                "alert_id": alert_id,
                "status": request.status,
                "user": request.user,
                "timestamp": datetime.now().isoformat()
            }))
            
            return {"message": "Alert status updated successfully"}
        else:
            raise HTTPException(status_code=400, detail="Failed to update alert status")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 报告API
@app.post("/api/reports")
async def generate_report(request: ReportRequest):
    """生成合规报告"""
    try:
        if not report_generator:
            raise HTTPException(status_code=503, detail="Report generator not initialized")
            
        # 获取数据
        sanctions_data = await db_manager.get_sanctions(limit=1000)
        alerts_data = await db_manager.get_alerts(limit=1000)
        
        # 生成报告
        config = ReportConfig(
            title="制裁合规监控报告",
            subtitle="API生成报告",
            author="制裁合规监控系统",
            department="合规部",
            classification="内部使用",
            time_range=request.time_range,
            output_format=request.format
        )
        
        filename, content = report_generator.generate_comprehensive_report(
            sanctions_data, alerts_data, [], config
        )
        
        # 保存报告文件
        report_path = Path("reports") / filename
        report_path.parent.mkdir(parents=True, exist_ok=True)
        
        if request.format.lower() == "html":
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(content.decode('utf-8'))
        else:
            with open(report_path, 'wb') as f:
                f.write(content)
                
        return {
            "message": "Report generated successfully",
            "filename": filename,
            "path": str(report_path),
            "format": request.format
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 监控API
@app.post("/api/monitor")
async def start_monitoring(request: MonitoringRequest):
    """启动监控周期"""
    try:
        cycle_id = str(uuid.uuid4())
        start_time = datetime.now()
        
        # 广播监控开始
        await connection_manager.broadcast(json.dumps({
            "type": "monitoring_start",
            "cycle_id": cycle_id,
            "mode": request.mode,
            "timestamp": start_time.isoformat()
        }))
        
        # 异步执行监控任务
        asyncio.create_task(run_monitoring_cycle(cycle_id, request.mode))
        
        return {
            "message": "Monitoring cycle started",
            "cycle_id": cycle_id,
            "mode": request.mode,
            "start_time": start_time.isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def run_monitoring_cycle(cycle_id: str, mode: str):
    """运行监控周期"""
    start_time = datetime.now()
    
    try:
        results = {"cycle_id": cycle_id, "mode": mode}
        
        if mode in ["collect", "full"]:
            # 收集制裁数据
            async with sanctions_collector as collector:
                sanctions = await collector.collect_all_sanctions()
                sanctions_data = collector.sanctions_to_dict(sanctions)
                await db_manager.save_sanctions(sanctions_data)
                results["sanctions_collected"] = len(sanctions_data)
                
            # 收集新闻数据
            async with news_collector as collector:
                news_data = await collector.collect_all_news()
                await db_manager.save_news(news_data)
                results["news_collected"] = len(news_data)
                
        if mode in ["analyze", "full"]:
            # 分析数据
            news_data = await db_manager.get_news(limit=100)
            analysis_results = []
            
            for news in news_data:
                result = text_analyzer.analyze_text(news["content"])
                analysis_results.append({
                    "text": result.text,
                    "language": result.language,
                    "entities": result.entities,
                    "sanctions_keywords": result.sanctions_keywords,
                    "risk_score": result.risk_score,
                    "sentiment": result.sentiment,
                    "geographic_mentions": result.geographic_mentions,
                    "compliance_terms": result.compliance_terms,
                    "summary": result.summary
                })
                
            await db_manager.save_analysis_results(analysis_results)
            results["analyses_completed"] = len(analysis_results)
            
        # 监控完成
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        results.update({
            "status": "completed",
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "duration_seconds": duration
        })
        
        # 保存监控历史
        await db_manager.save_monitoring_cycle(results)
        
        # 广播完成
        await connection_manager.broadcast(json.dumps({
            "type": "monitoring_complete",
            "results": results,
            "timestamp": end_time.isoformat()
        }))
        
    except Exception as e:
        # 广播错误
        await connection_manager.broadcast(json.dumps({
            "type": "monitoring_error",
            "cycle_id": cycle_id,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }))

# WebSocket端点
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket连接端点"""
    await connection_manager.connect(websocket)
    try:
        while True:
            # 接收客户端消息
            data = await websocket.receive_text()
            
            try:
                message = json.loads(data)
                message_type = message.get("type")
                
                if message_type == "ping":
                    await connection_manager.send_personal_message(
                        json.dumps({"type": "pong", "timestamp": datetime.now().isoformat()}),
                        websocket
                    )
                elif message_type == "subscribe":
                    # 订阅特定类型的更新
                    await connection_manager.send_personal_message(
                        json.dumps({
                            "type": "subscription_confirmed",
                            "subscriptions": message.get("subscriptions", [])
                        }),
                        websocket
                    )
                    
            except json.JSONDecodeError:
                await connection_manager.send_personal_message(
                    json.dumps({"type": "error", "message": "Invalid JSON"}),
                    websocket
                )
                
    except WebSocketDisconnect:
        connection_manager.disconnect(websocket)

# 静态文件服务
@app.mount("/static", StaticFiles(directory="visualization"), name="static")

@app.get("/")
async def read_root():
    """根路径重定向到仪表盘"""
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>制裁合规监控系统</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial, sans-serif; text-align: center; margin-top: 100px; }
            .container { max-width: 600px; margin: 0 auto; }
            .btn { display: inline-block; padding: 10px 20px; margin: 10px; 
                   background: #007bff; color: white; text-decoration: none; 
                   border-radius: 5px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>制裁合规监控系统</h1>
            <h2>Sanctions Compliance Monitor</h2>
            <p>系统运行正常，请选择功能：</p>
            <a href="/static/dashboard.html" class="btn">可视化仪表盘</a>
            <a href="/docs" class="btn">API文档</a>
            <a href="/api/status" class="btn">系统状态</a>
        </div>
    </body>
    </html>
    """)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
        log_level="info"
    )
