"""
供应链专用数据模型
Supply Chain Specific Data Models
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Any, Enum
from datetime import datetime
from decimal import Decimal

from ..models.entities import BaseNode, BaseEdge, NodeType, EdgeType, RiskLevel

class SupplyChainNodeType(Enum):
    """供应链节点类型"""
    SUPPLIER = "supplier"           # 供应商
    MANUFACTURER = "manufacturer"   # 制造商
    DISTRIBUTOR = "distributor"     # 分销商
    RETAILER = "retailer"          # 零售商
    LOGISTICS = "logistics"        # 物流公司
    WAREHOUSE = "warehouse"        # 仓库
    PRODUCT = "product"           # 产品
    RAW_MATERIAL = "raw_material" # 原材料

class SupplyChainEdgeType(Enum):
    """供应链关系类型"""
    SUPPLY = "supply"               # 供应关系
    PROCUREMENT = "procurement"     # 采购关系
    MANUFACTURING = "manufacturing" # 制造关系
    DISTRIBUTION = "distribution"   # 分销关系
    LOGISTICS = "logistics"         # 物流关系
    DEPENDENCY = "dependency"       # 依赖关系

class SupplyTier(Enum):
    """供应商层级"""
    TIER_1 = "tier_1"  # 一级供应商
    TIER_2 = "tier_2"  # 二级供应商
    TIER_3 = "tier_3"  # 三级供应商
    TIER_N = "tier_n"  # N级供应商

class SupplyChainRiskType(Enum):
    """供应链风险类型"""
    SUPPLIER_FINANCIAL = "supplier_financial"     # 供应商财务风险
    CAPACITY_SHORTAGE = "capacity_shortage"       # 产能不足风险
    QUALITY_ISSUE = "quality_issue"              # 质量风险
    LOGISTICS_DISRUPTION = "logistics_disruption" # 物流中断风险
    GEOPOLITICAL = "geopolitical"                # 地缘政治风险
    NATURAL_DISASTER = "natural_disaster"        # 自然灾害风险
    CYBER_SECURITY = "cyber_security"            # 网络安全风险
    REGULATORY_CHANGE = "regulatory_change"      # 法规变化风险
    CONCENTRATION = "concentration"              # 集中度风险
    SINGLE_SOURCE = "single_source"             # 单一供应源风险

@dataclass
class SupplierNode(BaseNode):
    """供应商节点"""
    supplier_code: str
    supplier_category: str  # 战略供应商、优选供应商、一般供应商
    tier_level: SupplyTier
    
    # 供应商基本信息
    business_license: Optional[str] = None
    certification_status: Dict[str, bool] = None  # ISO9001, ISO14001等认证
    geographic_location: str = ""
    
    # 供应能力
    production_capacity: Optional[float] = None
    capacity_utilization_rate: float = 0.0
    lead_time_days: Optional[int] = None
    
    # 质量指标
    quality_score: float = 0.0
    defect_rate: float = 0.0
    on_time_delivery_rate: float = 0.0
    
    # 财务健康度
    financial_stability_score: float = 0.0
    payment_terms: Optional[str] = None
    
    # 风险指标
    supplier_risk_score: float = 0.0
    backup_suppliers_count: int = 0
    criticality_level: RiskLevel = RiskLevel.LOW
    
    def __post_init__(self):
        self.node_type = NodeType.ENTERPRISE
        if self.certification_status is None:
            self.certification_status = {}

@dataclass
class ProductNode(BaseNode):
    """产品节点"""
    product_code: str
    product_category: str
    product_description: str = ""
    
    # 产品属性
    unit_price: Optional[Decimal] = None
    currency: str = "CNY"
    specifications: Dict[str, Any] = None
    
    # 供应链属性
    critical_component: bool = False
    substitute_availability: bool = True
    complexity_level: int = 1  # 1-简单, 2-中等, 3-复杂
    
    # 质量风险
    quality_requirements: Dict[str, Any] = None
    regulatory_requirements: List[str] = None
    
    def __post_init__(self):
        self.node_type = NodeType.ENTERPRISE
        if self.specifications is None:
            self.specifications = {}
        if self.quality_requirements is None:
            self.quality_requirements = {}
        if self.regulatory_requirements is None:
            self.regulatory_requirements = []

@dataclass
class WarehouseNode(BaseNode):
    """仓库节点"""
    warehouse_code: str
    location: str
    warehouse_type: str  # 原料仓、成品仓、中转仓
    
    # 仓储能力
    storage_capacity: Optional[float] = None
    current_inventory_level: float = 0.0
    safety_stock_level: float = 0.0
    
    # 风险指标
    location_risk_level: RiskLevel = RiskLevel.LOW
    climate_risk: bool = False
    security_level: int = 3  # 1-5级安全等级
    
    def __post_init__(self):
        self.node_type = NodeType.ENTERPRISE

@dataclass
class SupplyRelation(BaseEdge):
    """供应关系边"""
    supply_tier: SupplyTier
    contract_value: Optional[Decimal] = None
    contract_start_date: Optional[datetime] = None
    contract_end_date: Optional[datetime] = None
    
    # 供应特征
    primary_supplier: bool = True
    backup_supplier: bool = False
    supply_volume_percentage: float = 0.0  # 占总供应量的百分比
    
    # 性能指标
    delivery_performance: float = 0.0
    quality_performance: float = 0.0
    cost_competitiveness: float = 0.0
    
    # 风险评估
    supply_risk_level: RiskLevel = RiskLevel.LOW
    dependency_score: float = 0.0  # 依赖程度评分
    
    def __post_init__(self):
        self.edge_type = EdgeType.ASSOCIATED

@dataclass
class LogisticsRelation(BaseEdge):
    """物流关系边"""
    transportation_mode: str  # 陆运、海运、空运、多式联运
    route_description: str = ""
    distance_km: Optional[float] = None
    
    # 物流性能
    transit_time_days: Optional[float] = None
    on_time_rate: float = 0.0
    damage_rate: float = 0.0
    cost_per_unit: Optional[Decimal] = None
    
    # 风险因素
    route_risk_level: RiskLevel = RiskLevel.LOW
    weather_sensitive: bool = False
    border_crossing_required: bool = False
    
    def __post_init__(self):
        self.edge_type = EdgeType.ASSOCIATED

@dataclass
class SupplyChainRiskEvent:
    """供应链风险事件"""
    event_id: str
    risk_type: SupplyChainRiskType
    affected_entities: List[str]  # 受影响的节点ID列表
    
    # 事件基本信息
    event_description: str
    occurrence_date: datetime
    detection_date: datetime
    resolution_date: Optional[datetime] = None
    
    # 影响评估
    severity_level: RiskLevel
    impact_scope: str  # 影响范围描述
    financial_impact: Optional[Decimal] = None
    operational_impact: str = ""
    
    # 应对措施
    mitigation_actions: List[str] = None
    contingency_plans_activated: List[str] = None
    
    def __post_init__(self):
        if self.mitigation_actions is None:
            self.mitigation_actions = []
        if self.contingency_plans_activated is None:
            self.contingency_plans_activated = []

@dataclass
class SupplyChainMetrics:
    """供应链指标"""
    entity_id: str
    measurement_date: datetime
    
    # 效率指标
    inventory_turnover_ratio: float = 0.0
    cash_to_cash_cycle_days: float = 0.0
    order_fulfillment_rate: float = 0.0
    
    # 质量指标
    first_pass_yield: float = 0.0
    customer_complaint_rate: float = 0.0
    supplier_quality_score: float = 0.0
    
    # 风险指标
    supplier_concentration_ratio: float = 0.0  # 前5大供应商占比
    geographic_concentration_risk: float = 0.0
    single_source_dependency_count: int = 0
    
    # 响应能力指标
    supply_chain_flexibility_score: float = 0.0
    demand_forecast_accuracy: float = 0.0
    disruption_recovery_time_days: float = 0.0

@dataclass
class SupplyChainScenario:
    """供应链情景分析"""
    scenario_id: str
    scenario_name: str
    scenario_description: str
    
    # 情景参数
    affected_suppliers: List[str]
    disruption_type: SupplyChainRiskType
    disruption_duration_days: int
    disruption_severity: RiskLevel
    
    # 影响预测
    predicted_revenue_loss: Optional[Decimal] = None
    predicted_cost_increase: Optional[Decimal] = None
    customer_service_impact: float = 0.0
    
    # 应对策略
    recommended_actions: List[str] = None
    alternative_suppliers: List[str] = None
    
    def __post_init__(self):
        if self.recommended_actions is None:
            self.recommended_actions = []
        if self.alternative_suppliers is None:
            self.alternative_suppliers = []

@dataclass
class SupplierPerformanceCard:
    """供应商绩效卡"""
    supplier_id: str
    evaluation_period: str  # 评估周期
    evaluation_date: datetime
    
    # 核心KPI
    overall_score: float  # 总体评分
    quality_score: float  # 质量评分
    delivery_score: float # 交付评分
    cost_score: float     # 成本评分
    service_score: float  # 服务评分
    
    # 详细指标
    on_time_delivery_rate: float = 0.0
    quality_pass_rate: float = 0.0
    cost_savings_achieved: Optional[Decimal] = None
    responsiveness_rating: int = 3  # 1-5评级
    
    # 改进建议
    strengths: List[str] = None
    improvement_areas: List[str] = None
    action_items: List[str] = None
    
    # 评级结果
    performance_rating: str = "C"  # A/B/C/D评级
    continue_partnership: bool = True
    
    def __post_init__(self):
        if self.strengths is None:
            self.strengths = []
        if self.improvement_areas is None:
            self.improvement_areas = []
        if self.action_items is None:
            self.action_items = []
