"""
券商资产管理项目准入全流程组件

这个包提供了完整的券商资产管理项目准入流程，包括：
1. 项目申请与初步筛选
2. 尽职调查
3. 风险评估
4. 合规审查
5. 投资决策
6. 项目建档与后期监控

主要类:
- AssetManagementWorkflow: 全流程控制器
- ProjectApplication: 项目申请处理
- DueDiligence: 尽职调查
- RiskAssessment: 风险评估
- ComplianceReview: 合规审查
- InvestmentDecision: 投资决策
- ProjectMonitoring: 项目监控
"""

from .workflow_controller import AssetManagementWorkflow
from .project_application import ProjectApplication
from .due_diligence import DueDiligence
from .risk_assessment import RiskAssessment
from .compliance_review import ComplianceReview
from .investment_decision import InvestmentDecision
from .project_monitoring import ProjectMonitoring

__version__ = "1.0.0"
__author__ = "Asset Management Team"

__all__ = [
    'AssetManagementWorkflow',
    'ProjectApplication',
    'DueDiligence',
    'RiskAssessment',
    'ComplianceReview',
    'InvestmentDecision',
    'ProjectMonitoring'
]
