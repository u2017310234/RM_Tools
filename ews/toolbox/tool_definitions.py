"""
FR 2: Tool Definitions

This module defines all 10 core tools with their interfaces.
Each tool is defined with:
- name: Tool identifier
- description: What the tool does (for LLM to understand)
- input_schema: Pydantic model defining input parameters
- function: The actual implementation (stub for now)
"""
from typing import Any, Dict, List
from pydantic import BaseModel, Field


# ========== Tool Input Schemas ==========

class SearchInternalCreditDbInput(BaseModel):
    """Input schema for search_internal_credit_db"""
    customer_id: str = Field(..., description="客户ID")
    query: str = Field(..., description="查询内容，例如：'担保合同'、'股权质押情况'")


class FetchInternalFinancialsInput(BaseModel):
    """Input schema for fetch_internal_financials"""
    customer_id: str = Field(..., description="客户ID")
    items: List[str] = Field(..., description="要查询的财务项目列表，例如：['账上现金', '债务结构', 'EBITDA']")


class SearchInternalEwsDbInput(BaseModel):
    """Input schema for search_internal_ews_db"""
    customer_id: str = Field(..., description="客户ID")
    history_months: int = Field(default=12, description="查询历史月数")


class FetchInternalProjectionsInput(BaseModel):
    """Input schema for fetch_internal_projections"""
    customer_id: str = Field(..., description="客户ID")


class SearchLegalDbInput(BaseModel):
    """Input schema for search_legal_db"""
    query: str = Field(..., description="查询内容，例如：'XX公司 股权冻结'")


class SearchMacroDbInput(BaseModel):
    """Input schema for search_macro_db"""
    industry_name: str = Field(..., description="行业名称")
    metrics: List[str] = Field(..., description="要查询的指标，例如：['行业景气度', '行业平均增速']")


class SearchCompetitorDbInput(BaseModel):
    """Input schema for search_competitor_db"""
    competitor_names: List[str] = Field(..., description="竞争对手名称列表")
    metrics: List[str] = Field(..., description="要查询的指标，例如：['销量', '价格']")


class SearchSupplyChainDbInput(BaseModel):
    """Input schema for search_supply_chain_db"""
    customer_id: str = Field(..., description="客户ID")
    material_name: str = Field(default="", description="物料名称（可选）")


class SearchExternalNewsInput(BaseModel):
    """Input schema for search_external_news"""
    query: str = Field(..., description="搜索关键词")


class SearchSocialMediaInput(BaseModel):
    """Input schema for search_social_media"""
    query: str = Field(..., description="搜索关键词")


# ========== Tool Output Schemas ==========

class ToolOutput(BaseModel):
    """Base output schema for all tools"""
    content: str = Field(..., description="Tool output content")
    source: str = Field(..., description="Data source identifier")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


# ========== Tool Implementations ==========

def search_internal_credit_db(customer_id: str, query: str) -> Dict[str, Any]:
    """
    Tool 1: 搜索内部信审数据库
    
    用于查询：信审报告、担保合同、贷款条款、关键人条款、股权质押情况、
    控制权变更条款、交叉违约条款
    
    Args:
        customer_id: 客户ID
        query: 查询内容
    
    Returns:
        Mock data (in production, this would query actual database)
    """
    # TODO: Implement actual database query
    return {
        "content": f"[MOCK] 内部信审数据库查询结果 - 客户: {customer_id}, 查询: {query}\n"
                  f"示例结果：该客户存在股权质押，质押率60%；担保合同中包含交叉违约条款。",
        "source": "internal_credit_db",
        "metadata": {
            "customer_id": customer_id,
            "query": query,
            "records_found": 3
        }
    }


def fetch_internal_financials(customer_id: str, items: List[str]) -> Dict[str, Any]:
    """
    Tool 2: 获取客户最新的内部财务数据
    
    用于查询：账上现金、债务结构、到期短债、应付账款、收入/销量、
    成本结构、EBITDA、库存等
    
    Args:
        customer_id: 客户ID
        items: 要查询的财务项目列表
    
    Returns:
        Mock financial data
    """
    # TODO: Implement actual financial data fetch
    mock_data = {
        "账上现金": "5000万元",
        "债务结构": "短期借款3亿，长期借款5亿",
        "到期短债": "1.5亿（未来6个月内）",
        "EBITDA": "8000万元",
        "应付账款": "2亿元"
    }
    
    return {
        "data": {item: mock_data.get(item, f"[无数据: {item}]") for item in items},
        "source": "internal_financial_db",
        "metadata": {
            "customer_id": customer_id,
            "as_of_date": "2025-10-31"
        }
    }


def search_internal_ews_db(customer_id: str, history_months: int = 12) -> Dict[str, Any]:
    """
    Tool 3: 搜索EWS系统历史警报
    
    查询客户"病史"
    
    Args:
        customer_id: 客户ID
        history_months: 查询历史月数
    
    Returns:
        Mock historical alerts
    """
    # TODO: Implement actual EWS database query
    return {
        "alerts": [
            {
                "date": "2025-08-15",
                "type": "市场信号",
                "severity": "Medium",
                "summary": "销量下滑10%"
            },
            {
                "date": "2025-06-20",
                "type": "信心指标",
                "severity": "Low",
                "summary": "行业评级下调"
            }
        ],
        "source": "internal_ews_db",
        "metadata": {
            "customer_id": customer_id,
            "period_months": history_months
        }
    }


def fetch_internal_projections(customer_id: str) -> Dict[str, Any]:
    """
    Tool 4: 获取我行内部对客户未来的财务预测
    
    Args:
        customer_id: 客户ID
    
    Returns:
        Mock financial projections
    """
    # TODO: Implement actual projections fetch
    return {
        "projections": {
            "2026_revenue": "预计收入20亿元（增长5%）",
            "2026_ebitda": "预计EBITDA 1.5亿元",
            "debt_capacity": "可承受债务规模8亿元",
            "risk_rating": "BBB"
        },
        "source": "internal_projections_db",
        "metadata": {
            "customer_id": customer_id,
            "model_version": "v2.1",
            "updated_date": "2025-10-01"
        }
    }


def search_legal_db(query: str) -> Dict[str, Any]:
    """
    Tool 5: 搜索外部法律/工商数据库
    
    用于查询：股权冻结、股权拍卖、涉诉涉案、立案调查、失信被执行人、
    票据诉讼、历史案例罚款
    
    Args:
        query: 查询内容
    
    Returns:
        Mock legal data
    """
    # TODO: Implement actual legal database query
    return {
        "content": f"[MOCK] 法律数据库查询结果 - 查询: {query}\n"
                  f"示例结果：该公司存在3起诉讼案件，涉案金额约5000万元；无失信被执行记录。",
        "source": "external_legal_db",
        "metadata": {
            "query": query,
            "cases_found": 3,
            "total_amount": "50000000"
        }
    }


def search_macro_db(industry_name: str, metrics: List[str]) -> Dict[str, Any]:
    """
    Tool 6: 获取宏观和行业数据
    
    用于查询：行业景气度、行业平均增速、行业均价
    
    Args:
        industry_name: 行业名称
        metrics: 要查询的指标
    
    Returns:
        Mock macro/industry data
    """
    # TODO: Implement actual macro database query
    mock_data = {
        "行业景气度": "45（较低，低于50荣枯线）",
        "行业平均增速": "-2%（同比下降）",
        "行业均价": "下降5%"
    }
    
    return {
        "data": {metric: mock_data.get(metric, f"[无数据: {metric}]") for metric in metrics},
        "source": "macro_db",
        "metadata": {
            "industry": industry_name,
            "as_of_date": "2025-10-31"
        }
    }


def search_competitor_db(competitor_names: List[str], metrics: List[str]) -> Dict[str, Any]:
    """
    Tool 7: 获取竞争对手数据
    
    用于查询：竞对销量、竞对价格
    
    Args:
        competitor_names: 竞争对手名称列表
        metrics: 要查询的指标
    
    Returns:
        Mock competitor data
    """
    # TODO: Implement actual competitor database query
    return {
        "data": {
            competitor: {
                metric: f"[MOCK] {competitor} {metric}数据"
                for metric in metrics
            }
            for competitor in competitor_names
        },
        "source": "competitor_db",
        "metadata": {
            "competitors": competitor_names,
            "as_of_date": "2025-10-31"
        }
    }


def search_supply_chain_db(customer_id: str, material_name: str = "") -> Dict[str, Any]:
    """
    Tool 8: 查询供应链数据
    
    用于查询：核心供应商、备用供应商、核心客户
    
    Args:
        customer_id: 客户ID
        material_name: 物料名称（可选）
    
    Returns:
        Mock supply chain data
    """
    # TODO: Implement actual supply chain database query
    return {
        "data": {
            "core_suppliers": ["供应商A（占比40%）", "供应商B（占比30%）"],
            "backup_suppliers": ["供应商C", "供应商D"],
            "core_customers": ["客户X（占比25%）", "客户Y（占比20%）"]
        },
        "source": "supply_chain_db",
        "metadata": {
            "customer_id": customer_id,
            "material": material_name or "全部"
        }
    }


def search_external_news(query: str) -> Dict[str, Any]:
    """
    Tool 9: 搜索权威的外部新闻和公告
    
    用于获取：事件详情、公告原文、辞职理由、事故原因、评级报告理由等
    
    Args:
        query: 搜索关键词
    
    Returns:
        Mock news snippets
    """
    # TODO: Implement actual news search
    return {
        "snippets": [
            f"[新闻1] {query} - 相关新闻摘要...",
            f"[新闻2] {query} - 公司公告原文...",
            f"[新闻3] {query} - 分析师评论..."
        ],
        "source": "external_news",
        "metadata": {
            "query": query,
            "results_count": 3,
            "search_date": "2025-11-03"
        }
    }


def search_social_media(query: str) -> Dict[str, Any]:
    """
    Tool 10: 搜索社交媒体和论坛舆情
    
    用于获取：客户抱怨、市场传闻、内部爆料
    
    Args:
        query: 搜索关键词
    
    Returns:
        Mock social media posts
    """
    # TODO: Implement actual social media search
    return {
        "posts": [
            f"[微博] 关于{query}的讨论...",
            f"[论坛] {query}相关爆料...",
            f"[评论] 用户对{query}的看法..."
        ],
        "source": "social_media",
        "metadata": {
            "query": query,
            "posts_count": 3,
            "sentiment": "负面为主"
        }
    }


# ========== Tool Registry ==========

TOOLS = [
    {
        "name": "search_internal_credit_db",
        "description": "搜索内部信审数据库。用于查询信审报告、担保合同、贷款条款、关键人条款、股权质押情况、控制权变更条款、交叉违约条款。",
        "input_schema": SearchInternalCreditDbInput,
        "function": search_internal_credit_db
    },
    {
        "name": "fetch_internal_financials",
        "description": "获取客户最新的内部财务数据。用于查询'账上现金'、'债务结构'、'到期短债'、'应付账款'、'收入/销量'、'成本结构'、'EBITDA'、'库存'等。",
        "input_schema": FetchInternalFinancialsInput,
        "function": fetch_internal_financials
    },
    {
        "name": "search_internal_ews_db",
        "description": "搜索EWS系统历史警报，查询客户'病史'。",
        "input_schema": SearchInternalEwsDbInput,
        "function": search_internal_ews_db
    },
    {
        "name": "fetch_internal_projections",
        "description": "获取我行内部对客户未来的财务预测。",
        "input_schema": FetchInternalProjectionsInput,
        "function": fetch_internal_projections
    },
    {
        "name": "search_legal_db",
        "description": "搜索外部法律/工商数据库。用于查询'股权冻结'、'股权拍卖'、'涉诉涉案'、'立案调查'、'失信被执行人'、'票据诉讼'、'历史案例罚款'。",
        "input_schema": SearchLegalDbInput,
        "function": search_legal_db
    },
    {
        "name": "search_macro_db",
        "description": "获取宏观和行业数据。用于查询'行业景气度'、'行业平均增速'、'行业均价'。",
        "input_schema": SearchMacroDbInput,
        "function": search_macro_db
    },
    {
        "name": "search_competitor_db",
        "description": "获取竞争对手数据。用于查询'竞对销量'、'竞对价格'。",
        "input_schema": SearchCompetitorDbInput,
        "function": search_competitor_db
    },
    {
        "name": "search_supply_chain_db",
        "description": "查询供应链数据。用于查询'核心供应商'、'备用供应商'、'核心客户'。",
        "input_schema": SearchSupplyChainDbInput,
        "function": search_supply_chain_db
    },
    {
        "name": "search_external_news",
        "description": "搜索权威的外部新闻和公告。用于获取事件详情、公告原文、辞职理由、事故原因、评级报告理由等。",
        "input_schema": SearchExternalNewsInput,
        "function": search_external_news
    },
    {
        "name": "search_social_media",
        "description": "搜索社交媒体和论坛舆情。用于获取'客户抱怨'、'市场传闻'、'内部爆料'。",
        "input_schema": SearchSocialMediaInput,
        "function": search_social_media
    }
]


def get_tool_by_name(name: str) -> Dict[str, Any]:
    """Get tool definition by name"""
    for tool in TOOLS:
        if tool["name"] == name:
            return tool
    raise ValueError(f"Tool not found: {name}")


def list_tools() -> List[Dict[str, Any]]:
    """List all available tools"""
    return TOOLS
