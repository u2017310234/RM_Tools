"""
数据实体模型定义
Entity Models for Enterprise Risk Graph System
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Any, Enum
from datetime import datetime
from decimal import Decimal


class NodeType(Enum):
    """节点类型枚举"""
    ENTERPRISE = "enterprise"
    PERSON = "person"
    ACCOUNT = "account"
    CONTRACT = "contract"
    EVENT = "event"


class EdgeType(Enum):
    """边类型枚举"""
    EQUITY = "equity"           # 股权关系
    GUARANTEE = "guarantee"     # 担保关系
    TRANSACTION = "transaction" # 交易关系
    EMPLOYMENT = "employment"   # 任职关系
    JUDICIAL = "judicial"       # 司法关系
    ASSOCIATED = "associated"   # 关联关系


class RiskLevel(Enum):
    """风险等级"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class BaseNode:
    """基础节点类"""
    id: str
    node_type: NodeType
    name: str
    created_at: datetime
    updated_at: datetime
    properties: Dict[str, Any]
    risk_score: float = 0.0
    risk_level: RiskLevel = RiskLevel.LOW


@dataclass
class Enterprise(BaseNode):
    """企业节点"""
    unified_social_credit_code: str  # 统一社会信用代码
    registered_capital: Optional[Decimal] = None
    establishment_date: Optional[datetime] = None
    business_status: Optional[str] = None
    industry_code: Optional[str] = None
    registered_address: Optional[str] = None
    legal_representative: Optional[str] = None
    
    # 风险相关属性
    financial_health_score: float = 0.0
    litigation_count: int = 0
    media_sentiment_score: float = 0.0
    business_anomaly_indicators: Dict[str, Any] = None
    
    def __post_init__(self):
        self.node_type = NodeType.ENTERPRISE
        if self.business_anomaly_indicators is None:
            self.business_anomaly_indicators = {}


@dataclass
class Person(BaseNode):
    """自然人节点"""
    id_number: Optional[str] = None  # 身份证号（加密存储）
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    
    # 风险相关属性
    credit_score: float = 0.0
    blacklist_status: bool = False
    high_risk_associations: List[str] = None
    
    def __post_init__(self):
        self.node_type = NodeType.PERSON
        if self.high_risk_associations is None:
            self.high_risk_associations = []


@dataclass
class BankAccount(BaseNode):
    """银行账户节点"""
    account_number: str  # 账户号（加密存储）
    bank_name: str
    account_type: str
    currency: str = "CNY"
    
    # 风险相关属性
    transaction_anomaly_score: float = 0.0
    suspicious_transaction_count: int = 0
    large_amount_transaction_count: int = 0
    
    def __post_init__(self):
        self.node_type = NodeType.ACCOUNT


@dataclass
class Contract(BaseNode):
    """合同节点"""
    contract_number: str
    contract_type: str
    amount: Optional[Decimal] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    status: str = "active"
    
    def __post_init__(self):
        self.node_type = NodeType.CONTRACT


@dataclass
class RiskEvent(BaseNode):
    """风险事件节点"""
    event_type: str
    severity: RiskLevel
    description: str
    occurrence_date: datetime
    resolution_date: Optional[datetime] = None
    impact_scope: List[str] = None
    
    def __post_init__(self):
        self.node_type = NodeType.EVENT
        if self.impact_scope is None:
            self.impact_scope = []


@dataclass
class BaseEdge:
    """基础边类"""
    source_id: str
    target_id: str
    edge_type: EdgeType
    weight: float
    created_at: datetime
    updated_at: datetime
    properties: Dict[str, Any]
    confidence_score: float = 1.0


@dataclass
class EquityRelation(BaseEdge):
    """股权关系边"""
    shareholding_ratio: Decimal
    investment_amount: Optional[Decimal] = None
    investment_date: Optional[datetime] = None
    
    def __post_init__(self):
        self.edge_type = EdgeType.EQUITY


@dataclass
class GuaranteeRelation(BaseEdge):
    """担保关系边"""
    guarantee_amount: Decimal
    guarantee_type: str  # 连带担保、一般担保等
    start_date: datetime
    end_date: Optional[datetime] = None
    guarantee_status: str = "active"
    
    def __post_init__(self):
        self.edge_type = EdgeType.GUARANTEE


@dataclass
class TransactionRelation(BaseEdge):
    """交易关系边"""
    transaction_amount: Decimal
    transaction_date: datetime
    transaction_type: str
    frequency: int = 1
    
    def __post_init__(self):
        self.edge_type = EdgeType.TRANSACTION


@dataclass
class EmploymentRelation(BaseEdge):
    """任职关系边"""
    position: str
    start_date: datetime
    end_date: Optional[datetime] = None
    employment_status: str = "active"
    
    def __post_init__(self):
        self.edge_type = EdgeType.EMPLOYMENT


@dataclass
class JudicialRelation(BaseEdge):
    """司法关系边"""
    case_number: str
    case_type: str
    court_name: str
    case_status: str
    filing_date: datetime
    judgment_date: Optional[datetime] = None
    
    def __post_init__(self):
        self.edge_type = EdgeType.JUDICIAL


@dataclass
class RiskProfile:
    """风险画像"""
    entity_id: str
    entity_type: NodeType
    overall_risk_score: float
    overall_risk_level: RiskLevel
    
    # 细分风险维度
    financial_risk_score: float = 0.0
    operational_risk_score: float = 0.0
    compliance_risk_score: float = 0.0
    reputation_risk_score: float = 0.0
    association_risk_score: float = 0.0
    
    # 风险因子
    risk_factors: List[Dict[str, Any]] = None
    
    # 风险传染链
    contagion_paths: List[List[str]] = None
    
    # 可解释性描述
    risk_explanation: str = ""
    
    # 更新时间
    last_updated: datetime = None
    
    def __post_init__(self):
        if self.risk_factors is None:
            self.risk_factors = []
        if self.contagion_paths is None:
            self.contagion_paths = []
        if self.last_updated is None:
            self.last_updated = datetime.now()


@dataclass
class RiskContagionPath:
    """风险传染路径"""
    path_id: str
    source_entity_id: str
    target_entity_id: str
    path_nodes: List[str]
    path_edges: List[str]
    contagion_probability: float
    impact_severity: RiskLevel
    path_description: str
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()


# 图谱查询结果类
@dataclass
class GraphQueryResult:
    """图谱查询结果"""
    nodes: List[BaseNode]
    edges: List[BaseEdge]
    total_nodes: int
    total_edges: int
    query_time: float
    
    
@dataclass
class RiskAlert:
    """风险预警"""
    alert_id: str
    entity_id: str
    entity_type: NodeType
    alert_type: str
    risk_level: RiskLevel
    alert_message: str
    alert_time: datetime
    status: str = "active"  # active, resolved, ignored
    resolution_note: Optional[str] = None
