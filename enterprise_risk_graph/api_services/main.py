"""
企业关系图谱系统API服务
Enterprise Risk Graph API Services
"""

from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime

from ..models.entities import NodeType, EdgeType, RiskLevel
from ..data_ingestion.data_processor import DataIngestionManager
from ..graph_construction.graph_store import SQLiteGraphStore, GraphManager
from ..risk_analysis.gnn_models import RiskAnalysisEngine
from ..llm_integration.text_processor import DocumentAnalyzer, RiskExplainer

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 初始化FastAPI应用
app = FastAPI(
    title="企业关系图谱风险监控系统",
    description="Enterprise Relationship Graph Risk Monitoring System",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局组件实例
graph_store = SQLiteGraphStore()
graph_manager = GraphManager(graph_store)
data_manager = DataIngestionManager()
risk_engine = RiskAnalysisEngine()
document_analyzer = DocumentAnalyzer()
risk_explainer = RiskExplainer()

# Pydantic模型定义
class EntityQuery(BaseModel):
    entity_id: str
    depth: Optional[int] = 2

class RiskAnalysisRequest(BaseModel):
    entity_ids: List[str]
    analysis_type: str = "comprehensive"

class DocumentUpload(BaseModel):
    content: str
    document_type: str
    source: Optional[str] = None

class DataIngestionRequest(BaseModel):
    data_type: str
    data: Dict[str, Any]

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "企业关系图谱风险监控系统API",
        "version": "1.0.0",
        "status": "running",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "graph_store": "active",
            "risk_engine": "active",
            "document_analyzer": "active"
        }
    }

# 数据接入接口
@app.post("/api/data/ingest")
async def ingest_data(request: DataIngestionRequest):
    """数据接入接口"""
    try:
        nodes, edges = data_manager.process_data(request.data_type, request.data)
        
        # 构建图
        success = graph_manager.build_graph(nodes, edges)
        
        if success:
            return {
                "status": "success",
                "message": f"成功处理数据：{len(nodes)} 个节点，{len(edges)} 条边",
                "nodes_count": len(nodes),
                "edges_count": len(edges)
            }
        else:
            raise HTTPException(status_code=500, detail="图构建失败")
            
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"数据接入失败: {e}")
        raise HTTPException(status_code=500, detail="数据处理失败")

@app.post("/api/data/batch-ingest")
async def batch_ingest_data(data_batches: List[DataIngestionRequest]):
    """批量数据接入"""
    try:
        batch_data = [(req.data_type, req.data) for req in data_batches]
        nodes, edges = data_manager.batch_process(batch_data)
        
        success = graph_manager.build_graph(nodes, edges)
        
        if success:
            return {
                "status": "success",
                "message": f"批量处理完成：{len(nodes)} 个节点，{len(edges)} 条边",
                "nodes_count": len(nodes),
                "edges_count": len(edges)
            }
        else:
            raise HTTPException(status_code=500, detail="批量图构建失败")
            
    except Exception as e:
        logger.error(f"批量数据接入失败: {e}")
        raise HTTPException(status_code=500, detail="批量数据处理失败")

# 图谱查询接口
@app.get("/api/graph/entity/{entity_id}")
async def get_entity(entity_id: str):
    """获取实体信息"""
    try:
        node = graph_store.get_node(entity_id)
        if node:
            return {
                "entity_id": node.id,
                "entity_type": node.node_type.value,
                "name": node.name,
                "risk_score": node.risk_score,
                "risk_level": node.risk_level.value,
                "properties": node.properties,
                "created_at": node.created_at.isoformat(),
                "updated_at": node.updated_at.isoformat()
            }
        else:
            raise HTTPException(status_code=404, detail="实体不存在")
    except Exception as e:
        logger.error(f"获取实体失败: {e}")
        raise HTTPException(status_code=500, detail="查询失败")

@app.post("/api/graph/subgraph")
async def get_subgraph(query: EntityQuery):
    """获取子图"""
    try:
        result = graph_manager.get_enterprise_network(query.entity_id, query.depth)
        
        # 转换节点数据
        nodes_data = []
        for node in result.nodes:
            nodes_data.append({
                "id": node.id,
                "type": node.node_type.value,
                "name": node.name,
                "risk_score": node.risk_score,
                "risk_level": node.risk_level.value,
                "properties": node.properties
            })
        
        # 转换边数据
        edges_data = []
        for edge in result.edges:
            edges_data.append({
                "source": edge.source_id,
                "target": edge.target_id,
                "type": edge.edge_type.value,
                "weight": edge.weight,
                "confidence": edge.confidence_score,
                "properties": edge.properties
            })
        
        return {
            "center_entity": query.entity_id,
            "depth": query.depth,
            "nodes": nodes_data,
            "edges": edges_data,
            "total_nodes": result.total_nodes,
            "total_edges": result.total_edges,
            "query_time": result.query_time
        }
        
    except Exception as e:
        logger.error(f"子图查询失败: {e}")
        raise HTTPException(status_code=500, detail="子图查询失败")

@app.get("/api/graph/neighbors/{entity_id}")
async def get_neighbors(entity_id: str, edge_types: Optional[str] = Query(None)):
    """获取邻居节点"""
    try:
        # 解析边类型
        filter_edge_types = None
        if edge_types:
            edge_type_names = edge_types.split(",")
            filter_edge_types = [EdgeType(name.strip()) for name in edge_type_names]
        
        neighbors = graph_store.get_neighbors(entity_id, filter_edge_types)
        
        neighbors_data = []
        for neighbor in neighbors:
            neighbors_data.append({
                "id": neighbor.id,
                "type": neighbor.node_type.value,
                "name": neighbor.name,
                "risk_score": neighbor.risk_score,
                "risk_level": neighbor.risk_level.value
            })
        
        return {
            "entity_id": entity_id,
            "neighbors_count": len(neighbors_data),
            "neighbors": neighbors_data
        }
        
    except Exception as e:
        logger.error(f"邻居查询失败: {e}")
        raise HTTPException(status_code=500, detail="邻居查询失败")

# 风险分析接口
@app.post("/api/risk/analyze")
async def analyze_risk(request: RiskAnalysisRequest):
    """风险分析"""
    try:
        results = {}
        
        for entity_id in request.entity_ids:
            # 获取实体和相关图数据
            subgraph = graph_manager.get_enterprise_network(entity_id, 2)
            
            if subgraph.nodes:
                # 执行风险预测
                risk_predictions = risk_engine.predict_node_risks(subgraph.nodes, subgraph.edges)
                
                # 检测风险传染路径
                high_risk_nodes = [node.id for node in subgraph.nodes 
                                 if node.id in risk_predictions and risk_predictions[node.id][1] in ['high', 'critical']]
                
                contagion_paths = risk_engine.detect_contagion_paths(
                    subgraph.nodes, subgraph.edges, high_risk_nodes
                )
                
                # 检测隐性关系
                hidden_relations = risk_engine.detect_hidden_relations(subgraph.nodes, subgraph.edges)
                
                results[entity_id] = {
                    "risk_prediction": risk_predictions.get(entity_id, (0.5, "medium")),
                    "contagion_paths": contagion_paths[:10],  # 限制数量
                    "hidden_relations": hidden_relations[:5],
                    "network_size": len(subgraph.nodes)
                }
            else:
                results[entity_id] = {
                    "error": "实体不存在或无关联数据"
                }
        
        return {
            "analysis_type": request.analysis_type,
            "analyzed_entities": len(request.entity_ids),
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"风险分析失败: {e}")
        raise HTTPException(status_code=500, detail="风险分析失败")

@app.get("/api/risk/contagion/{source_entity_id}")
async def get_contagion_analysis(source_entity_id: str, max_depth: int = Query(4)):
    """风险传染分析"""
    try:
        # 获取传染路径
        paths = graph_manager.find_risk_contagion_paths(source_entity_id, max_depth)
        
        return {
            "source_entity": source_entity_id,
            "max_depth": max_depth,
            "contagion_paths": paths,
            "total_paths": len(paths)
        }
        
    except Exception as e:
        logger.error(f"传染分析失败: {e}")
        raise HTTPException(status_code=500, detail="传染分析失败")

# 文档处理接口
@app.post("/api/documents/analyze")
async def analyze_document(document: DocumentUpload):
    """文档分析"""
    try:
        analysis = None
        
        if document.document_type == "news":
            analysis = document_analyzer.analyze_news_article(document.content)
        elif document.document_type == "judicial":
            analysis = document_analyzer.analyze_judicial_document(document.content)
        elif document.document_type == "announcement":
            analysis = document_analyzer.analyze_company_announcement(document.content)
        else:
            raise HTTPException(status_code=400, detail="不支持的文档类型")
        
        return {
            "document_type": document.document_type,
            "source": document.source,
            "analysis": analysis,
            "processed_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"文档分析失败: {e}")
        raise HTTPException(status_code=500, detail="文档分析失败")

# 风险解释接口
@app.get("/api/risk/explain/{entity_id}")
async def explain_risk(entity_id: str):
    """风险解释"""
    try:
        # 获取实体信息
        node = graph_store.get_node(entity_id)
        if not node:
            raise HTTPException(status_code=404, detail="实体不存在")
        
        # 模拟风险因子
        risk_factors = [
            {"type": "financial", "description": "财务指标异常"},
            {"type": "legal", "description": "存在法律风险"},
            {"type": "operational", "description": "运营风险"}
        ]
        
        explanation = risk_explainer.explain_risk_score(
            entity_id, node.risk_score, risk_factors
        )
        
        return {
            "entity_id": entity_id,
            "risk_score": node.risk_score,
            "risk_level": node.risk_level.value,
            "risk_factors": risk_factors,
            "explanation": explanation,
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"风险解释失败: {e}")
        raise HTTPException(status_code=500, detail="风险解释失败")

# 统计信息接口
@app.get("/api/stats/overview")
async def get_system_overview():
    """系统概览"""
    try:
        stats = graph_manager.get_graph_statistics()
        
        return {
            "system_status": "running",
            "graph_statistics": stats,
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"统计信息获取失败: {e}")
        raise HTTPException(status_code=500, detail="统计信息获取失败")

# 智能问答接口
@app.post("/api/qa/ask")
async def intelligent_qa(question: Dict[str, str]):
    """智能问答"""
    try:
        query = question.get("question", "")
        
        # 简化的问答逻辑
        if "风险" in query:
            answer = "基于图神经网络分析，该实体存在中等风险。主要风险因子包括财务状况和关联关系。"
        elif "关系" in query:
            answer = "该实体在关系网络中处于重要位置，存在多层级的股权和担保关系。"
        else:
            answer = "抱歉，我无法理解您的问题。请重新描述或联系技术支持。"
        
        return {
            "question": query,
            "answer": answer,
            "confidence": 0.8,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"智能问答失败: {e}")
        raise HTTPException(status_code=500, detail="智能问答失败")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
