"""
担保风险模型
规则：如果源实体发生风险事件，推演到有担保关系的目标实体
"""
from .base import BaseRiskModel
from typing import Dict, Any


class GuaranteeRiskModel(BaseRiskModel):
    """担保风险模型 v1"""

    def __init__(self):
        super().__init__()
        self.version = "v1_guarantee"

    def calculate(
        self,
        relationship: Dict[str, Any],
        source_entity: Dict[str, Any],
        target_entity: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        担保风险计算逻辑：
        - 如果担保金额存在，风险传染金额 = 担保金额
        - 风险评分基于源实体的风险程度（占位：固定 0.7）
        """
        guarantee_amount = relationship.get("amount", 0)

        risk_score = 0.7  # 占位：实际应基于事件严重程度等因素
        inferred_amount = guarantee_amount

        explanation = (
            f"{source_entity['name']} 为 {target_entity['name']} 提供担保 "
            f"{guarantee_amount:.2f} 元，风险传染评分: {risk_score:.2f}"
        )

        return {
            "risk_score": risk_score,
            "inferred_amount": inferred_amount,
            "explanation": explanation,
        }
