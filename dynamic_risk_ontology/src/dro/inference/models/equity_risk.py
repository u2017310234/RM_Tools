"""
股权风险模型
规则：基于股权穿透比例计算风险传染
"""
from .base import BaseRiskModel
from typing import Dict, Any


class EquityRiskModel(BaseRiskModel):
    """股权风险模型 v1"""

    def __init__(self):
        super().__init__()
        self.version = "v1_equity_model"

    def calculate(
        self,
        relationship: Dict[str, Any],
        source_entity: Dict[str, Any],
        target_entity: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        股权风险计算逻辑：
        - 风险评分基于股权比例（percentage）
        - 如果源实体有损失金额，推演金额 = 损失金额 × 股权比例
        """
        percentage = relationship.get("percentage", 0) / 100.0  # 转换为小数

        # 占位：假设事件导致源实体损失 5000 万
        source_loss = 50000000  # 实际应从事件中提取
        risk_score = min(percentage * 1.5, 1.0)  # 简单加权
        inferred_amount = source_loss * percentage

        explanation = (
            f"{source_entity['name']} 持有 {target_entity['name']} "
            f"{percentage*100:.1f}% 股权，推演风险评分: {risk_score:.2f}"
        )

        return {
            "risk_score": risk_score,
            "inferred_amount": inferred_amount,
            "explanation": explanation,
        }
