"""
本体模型 - 数据模型定义
定义所有节点和边的 Pydantic 数据模型
"""
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum
from pydantic import BaseModel, Field


# === 枚举类型 ===

class NodeStatus(str, Enum):
    """节点状态"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class EntityType(str, Enum):
    """实体类型"""
    CUSTOMER = "客户"
    COUNTERPARTY = "关联方"
    INDIVIDUAL = "个人"


class AssetType(str, Enum):
    """资产类型"""
    LOAN = "贷款"
    BOND = "债券"
    GUARANTEE = "担保"


class EventType(str, Enum):
    """事件类型"""
    EARNINGS_WARNING = "盈利预警"
    PENALTY = "处罚"
    RATING_CHANGE = "评级变更"
    LAWSUIT = "诉讼"
    BANKRUPTCY = "破产"
    DEFAULT = "违约"


class RelationshipType(str, Enum):
    """关系类型"""
    EQUITY = "股权穿透"
    GUARANTEE = "担保"
    SUPPLY_CHAIN = "供应链"
    SHAREHOLDING = "持股"


class TaskStatus(str, Enum):
    """任务状态"""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class UserRole(str, Enum):
    """用户角色"""
    ANALYST = "analyst"
    MANAGER = "manager"
    ADMIN = "admin"


# === 节点模型 ===

class BaseNode(BaseModel):
    """节点基类"""
    id: str
    status: NodeStatus = NodeStatus.PENDING
    created_by: str = "system"
    approved_by: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class Entity(BaseNode):
    """实体节点（公司/个人）"""
    name: str
    entity_type: EntityType
    industry: Optional[str] = None
    location: Optional[str] = None
    registered_capital: Optional[float] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Asset(BaseNode):
    """资产节点（贷款/债券）"""
    asset_type: AssetType
    amount: float
    currency: str = "CNY"
    interest_rate: Optional[float] = None
    maturity_date: Optional[date] = None
    credit_rating: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Event(BaseNode):
    """事件节点（核心枢纽）"""
    event_type: EventType
    title: str
    description: str
    timestamp: datetime
    amount: Optional[float] = None  # 如罚款金额
    severity: Optional[float] = None  # 严重程度 0-1
    source_url: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Document(BaseNode):
    """证据节点（活节点）"""
    doc_type: str  # 'PDF', 'HTML', 'JSON'
    url: Optional[str] = None
    file_path: Optional[str] = None
    hash: str  # MD5/SHA256
    original_text: Optional[str] = None
    processed_text: Optional[str] = None
    extraction_metadata: Dict[str, Any] = Field(default_factory=dict)


class Issuer(BaseNode):
    """发布方节点（主体）"""
    name: str
    issuer_type: str  # '监管机构', '评级机构', '新闻媒体'
    credibility_score: float = 1.0  # 可信度 0-1
    metadata: Dict[str, Any] = Field(default_factory=dict)


class User(BaseNode):
    """用户节点"""
    name: str
    email: str
    role: UserRole
    hashed_password: str
    is_active: bool = True


class Task(BaseNode):
    """处置任务节点"""
    title: str
    description: Optional[str] = None
    task_status: TaskStatus = TaskStatus.OPEN
    priority: int = 3  # 1-5, 5最高
    created_date: datetime = Field(default_factory=datetime.now)
    due_date: Optional[date] = None
    completed_date: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


# === 边模型 ===

class BaseRelationship(BaseModel):
    """边基类"""
    status: NodeStatus = NodeStatus.PENDING
    created_by: str = "system"
    approved_by: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    source_doc_id: Optional[str] = None


class HasRelationship(BaseRelationship):
    """实体间关系边（静态关系图）"""
    relationship_type: RelationshipType
    percentage: Optional[float] = None  # 股权比例
    amount: Optional[float] = None  # 担保金额
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class OwnsAsset(BaseRelationship):
    """拥有资产边"""
    role: str  # '借款人', '持有人', '担保人'
    share: Optional[float] = None  # 份额


class ActedOn(BaseRelationship):
    """事件作用于实体边（动态事件图）"""
    impact_type: str  # '直接', '间接'


class IssuedBy(BaseRelationship):
    """事件由发布方发布边"""
    pass


class ReferencesDoc(BaseRelationship):
    """事件引用文档边"""
    page_number: Optional[int] = None
    excerpt: Optional[str] = None


class InferredImpactOn(BaseRelationship):
    """推演结果边（推演结果层）"""
    logic_version: str  # 模型版本，如 'v1_guarantee', 'v2_equity_model'
    risk_score: float  # 风险评分 0-1
    inferred_amount: Optional[float] = None  # 推演金额
    confidence: float = 0.0  # 置信度 0-1
    timestamp: datetime = Field(default_factory=datetime.now)
    inference_status: str = "unseen"  # 'unseen', 'seen', 'task_created'
    explanation: Optional[str] = None  # 推演解释
    metadata: Dict[str, Any] = Field(default_factory=dict)


class IsAbout(BaseRelationship):
    """任务关于事件边（行动闭环层）"""
    pass


class AssignedTo(BaseRelationship):
    """任务分配给用户边"""
    assigned_at: datetime = Field(default_factory=datetime.now)


# === 查询结果模型 ===

class EntityWithRisks(BaseModel):
    """实体及其风险"""
    entity: Entity
    risks: List[Dict[str, Any]]  # 包含事件和推演结果
    total_risk_score: float
    high_risk_count: int


class EventDetail(BaseModel):
    """事件详情"""
    event: Event
    affected_entities: List[Entity]
    issuer: Optional[Issuer]
    documents: List[Document]
    inferred_impacts: List[Dict[str, Any]]


class TaskDetail(BaseModel):
    """任务详情"""
    task: Task
    related_event: Optional[Event]
    assignee: Optional[User]
    progress_notes: List[str]


# === 批量操作模型 ===

class BulkApproval(BaseModel):
    """批量审核"""
    node_ids: List[str]
    approved_by: str
    notes: Optional[str] = None


class InferenceRequest(BaseModel):
    """推演请求"""
    event_id: str
    approved_by: str
    force_rerun: bool = False  # 是否强制重新推演
