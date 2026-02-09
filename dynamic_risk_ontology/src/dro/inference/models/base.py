"""
风险模型基类
所有推演模型必须继承此基类
"""
from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseRiskModel(ABC):
    """风险模型基类"""

    def __init__(self):
        self.version = "base_v1"

    @abstractmethod
    def calculate(
        self,
        relationship: Dict[str, Any],
        source_entity: Dict[str, Any],
        target_entity: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        计算风险传染

        Args:
            relationship: 关系数据（如担保、股权）
            source_entity: 源实体（事件影响的实体）
            target_entity: 目标实体（推演目标客户）

        Returns:
            {
                "risk_score": float,  # 风险评分 0-1
                "inferred_amount": float,  # 推演金额（可选）
                "explanation": str  # 推演解释
            }
        """
        pass
