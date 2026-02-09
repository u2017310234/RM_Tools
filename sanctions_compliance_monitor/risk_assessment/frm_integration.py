"""
FRM Tools Integration for Sanctions Compliance
将细粒度风险管理工具集成到制裁合规监控系统
"""

import sys
import os
from pathlib import Path

# 添加 frm_tools_granular 到路径
FRM_TOOLS_PATH = Path(__file__).parent.parent.parent / "frm_tools_granular"
sys.path.insert(0, str(FRM_TOOLS_PATH))

# 导入相关 FRM 工具
try:
    from calculate_risk_score import calculate_risk_score
    from map_score_to_risk_level import map_score_to_level
    from calculate_expected_shortfall import calculate_expected_shortfall
    from calculate_credit_risk_exposure import calculate_credit_exposure
except ImportError as e:
    print(f"Warning: Could not import FRM tools: {e}")
    print(f"Make sure frm_tools_granular is available at: {FRM_TOOLS_PATH}")


class SanctionsRiskFRMIntegration:
    """
    集成FRM风险管理工具到制裁合规系统
    """
    
    def __init__(self):
        self.frm_available = True
        try:
            # 测试导入
            calculate_risk_score(1, 1)
        except:
            self.frm_available = False
            print("Warning: FRM tools not fully available")
    
    def calculate_sanctions_risk_score(self, 
                                       entity_data: dict,
                                       likelihood_factors: dict,
                                       impact_factors: dict) -> dict:
        """
        计算实体的制裁风险分数
        
        Args:
            entity_data: 实体基本信息
            likelihood_factors: 可能性因素 (jurisdiction, industry, transaction_history等)
            impact_factors: 影响因素 (exposure_amount, business_importance等)
        
        Returns:
            风险评估结果字典
        """
        # 计算可能性得分 (1-5)
        likelihood_score = self._calculate_likelihood(likelihood_factors)
        
        # 计算影响得分 (1-5)
        impact_score = self._calculate_impact(impact_factors)
        
        # 使用 FRM 工具计算风险分数
        if self.frm_available:
            risk_score = calculate_risk_score(likelihood_score, impact_score, method="multiply")
        else:
            risk_score = likelihood_score * impact_score
        
        # 映射到风险等级
        if self.frm_available:
            risk_level = map_score_to_level(risk_score)
        else:
            risk_level = self._simple_level_mapping(risk_score)
        
        return {
            "entity_id": entity_data.get("id"),
            "entity_name": entity_data.get("name"),
            "likelihood_score": likelihood_score,
            "impact_score": impact_score,
            "total_risk_score": risk_score,
            "risk_level": risk_level,
            "assessment_timestamp": entity_data.get("timestamp"),
            "factors": {
                "likelihood": likelihood_factors,
                "impact": impact_factors
            }
        }
    
    def calculate_portfolio_sanctions_exposure(self, counterparties: list) -> dict:
        """
        计算交易对手组合的制裁风险敞口
        类似于信用风险敞口，但针对制裁风险
        
        Args:
            counterparties: 交易对手列表，每个包含:
                - name: 名称
                - exposure: 敞口金额
                - sanctions_probability: 被制裁概率
                - loss_given_sanctions: 制裁后损失比例
        
        Returns:
            组合制裁风险敞口分析
        """
        if not self.frm_available:
            return {"error": "FRM tools not available"}
        
        total_exposure = 0
        total_expected_loss = 0
        counterparty_risks = []
        
        for cp in counterparties:
            # 使用信用风险敞口工具计算制裁风险敞口
            risk_calc = calculate_credit_exposure(
                principal=cp.get("exposure", 0),
                probability_of_default=cp.get("sanctions_probability", 0),
                loss_given_default=cp.get("loss_given_sanctions", 0.7)  # 假设制裁后损失70%
            )
            
            if "error" not in risk_calc:
                total_exposure += cp.get("exposure", 0)
                total_expected_loss += risk_calc["expected_loss"]
                counterparty_risks.append({
                    "name": cp.get("name"),
                    "exposure": cp.get("exposure"),
                    "expected_loss": risk_calc["expected_loss"],
                    "expected_loss_percentage": risk_calc["expected_loss_percentage"]
                })
        
        return {
            "total_exposure": total_exposure,
            "total_expected_loss": total_expected_loss,
            "expected_loss_rate": (total_expected_loss / total_exposure * 100) if total_exposure > 0 else 0,
            "num_counterparties": len(counterparties),
            "high_risk_counterparties": [
                cp for cp in counterparty_risks 
                if cp["expected_loss_percentage"] > 5.0
            ],
            "counterparty_details": counterparty_risks
        }
    
    def _calculate_likelihood(self, factors: dict) -> float:
        """
        基于因素计算可能性得分 (1-5)
        """
        score = 3.0  # 基准分
        
        # 司法管辖区风险
        high_risk_jurisdictions = ["iran", "north korea", "syria", "russia", "belarus"]
        jurisdiction = factors.get("jurisdiction", "").lower()
        if any(j in jurisdiction for j in high_risk_jurisdictions):
            score += 1.5
        
        # 行业风险
        high_risk_industries = ["defense", "military", "energy", "banking"]
        industry = factors.get("industry", "").lower()
        if any(i in industry for i in high_risk_industries):
            score += 0.5
        
        # 历史违规记录
        if factors.get("has_violations", False):
            score += 1.0
        
        # 交易模式异常
        if factors.get("unusual_transactions", False):
            score += 0.5
        
        # 限制在 1-5 范围
        return max(1.0, min(5.0, score))
    
    def _calculate_impact(self, factors: dict) -> float:
        """
        基于因素计算影响得分 (1-5)
        """
        score = 2.0  # 基准分
        
        # 敞口金额
        exposure = factors.get("exposure_amount", 0)
        if exposure > 10_000_000:
            score += 2.0
        elif exposure > 1_000_000:
            score += 1.0
        elif exposure > 100_000:
            score += 0.5
        
        # 业务重要性
        importance = factors.get("business_importance", "medium")
        if importance == "critical":
            score += 1.5
        elif importance == "high":
            score += 1.0
        
        # 合同期限
        contract_years = factors.get("contract_duration_years", 1)
        if contract_years > 5:
            score += 0.5
        
        # 限制在 1-5 范围
        return max(1.0, min(5.0, score))
    
    def _simple_level_mapping(self, score: float) -> str:
        """简单的风险等级映射（当FRM工具不可用时）"""
        if score >= 20:
            return "Critical"
        elif score >= 12:
            return "High"
        elif score >= 6:
            return "Medium"
        else:
            return "Low"


def demonstrate_frm_integration():
    """
    演示如何在制裁合规监控中使用FRM工具
    """
    print("=== FRM Tools Integration for Sanctions Compliance ===\n")
    
    frm_integration = SanctionsRiskFRMIntegration()
    
    # 示例1: 单个实体风险评估
    print("--- Example 1: Single Entity Risk Assessment ---")
    entity = {
        "id": "ENT_001",
        "name": "Example Trading Corp",
        "timestamp": "2025-10-01"
    }
    
    likelihood_factors = {
        "jurisdiction": "Russia",
        "industry": "energy",
        "has_violations": False,
        "unusual_transactions": True
    }
    
    impact_factors = {
        "exposure_amount": 5_000_000,
        "business_importance": "high",
        "contract_duration_years": 3
    }
    
    risk_assessment = frm_integration.calculate_sanctions_risk_score(
        entity, likelihood_factors, impact_factors
    )
    
    print(f"Entity: {risk_assessment['entity_name']}")
    print(f"Risk Score: {risk_assessment['total_risk_score']:.2f}")
    print(f"Risk Level: {risk_assessment['risk_level']}")
    print(f"Likelihood: {risk_assessment['likelihood_score']:.1f}")
    print(f"Impact: {risk_assessment['impact_score']:.1f}")
    
    # 示例2: 交易对手组合风险敞口
    print("\n\n--- Example 2: Counterparty Portfolio Sanctions Exposure ---")
    counterparties = [
        {
            "name": "Company A (Russia)",
            "exposure": 2_000_000,
            "sanctions_probability": 0.15,
            "loss_given_sanctions": 0.80
        },
        {
            "name": "Company B (China)",
            "exposure": 5_000_000,
            "sanctions_probability": 0.05,
            "loss_given_sanctions": 0.50
        },
        {
            "name": "Company C (Iran)",
            "exposure": 1_000_000,
            "sanctions_probability": 0.30,
            "loss_given_sanctions": 0.90
        },
        {
            "name": "Company D (UK)",
            "exposure": 10_000_000,
            "sanctions_probability": 0.01,
            "loss_given_sanctions": 0.30
        }
    ]
    
    portfolio_risk = frm_integration.calculate_portfolio_sanctions_exposure(counterparties)
    
    if "error" not in portfolio_risk:
        print(f"Total Exposure: ${portfolio_risk['total_exposure']:,.0f}")
        print(f"Total Expected Loss: ${portfolio_risk['total_expected_loss']:,.0f}")
        print(f"Expected Loss Rate: {portfolio_risk['expected_loss_rate']:.2f}%")
        print(f"\nHigh-Risk Counterparties ({len(portfolio_risk['high_risk_counterparties'])}):")
        for cp in portfolio_risk['high_risk_counterparties']:
            print(f"  • {cp['name']}: Expected Loss ${cp['expected_loss']:,.0f} ({cp['expected_loss_percentage']:.2f}%)")


if __name__ == "__main__":
    demonstrate_frm_integration()
