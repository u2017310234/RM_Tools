# 制裁合规监控系统 - FRM集成快速开始指南

## 🎯 概述

本指南展示如何在制裁合规监控系统中使用新集成的FRM（Financial Risk Manager）量化风险工具。

## 📋 前置条件

```bash
# 确保已安装依赖
pip install numpy

# 确保 frm_tools_granular 目录存在
ls -la /workspaces/RM_Tools/frm_tools_granular/
```

## 🚀 快速使用

### 1. 基础风险评估

```python
from risk_assessment.frm_integration import SanctionsRiskFRMIntegration

# 初始化FRM集成
frm = SanctionsRiskFRMIntegration()

# 定义实体信息
entity = {
    "id": "ENTITY_12345",
    "name": "Example Corporation Ltd",
    "timestamp": "2025-10-01"
}

# 定义可能性因素
likelihood_factors = {
    "jurisdiction": "Russia",          # 司法管辖区
    "industry": "energy",              # 行业
    "has_violations": False,           # 历史违规记录
    "unusual_transactions": True       # 交易模式异常
}

# 定义影响因素
impact_factors = {
    "exposure_amount": 5_000_000,      # 敞口金额
    "business_importance": "high",     # 业务重要性: low/medium/high/critical
    "contract_duration_years": 3       # 合同期限
}

# 计算风险评分
risk_result = frm.calculate_sanctions_risk_score(
    entity, 
    likelihood_factors, 
    impact_factors
)

print(f"实体: {risk_result['entity_name']}")
print(f"风险分数: {risk_result['total_risk_score']:.2f}")
print(f"风险等级: {risk_result['risk_level']}")
print(f"可能性得分: {risk_result['likelihood_score']:.1f}/5.0")
print(f"影响得分: {risk_result['impact_score']:.1f}/5.0")
```

**输出示例**:
```
实体: Example Corporation Ltd
风险分数: 20.00
风险等级: High
可能性得分: 4.5/5.0
影响得分: 4.5/5.0
```

### 2. 投资组合风险敞口分析

```python
from risk_assessment.frm_integration import SanctionsRiskFRMIntegration

frm = SanctionsRiskFRMIntegration()

# 定义交易对手组合
counterparties = [
    {
        "name": "Russian Energy Company A",
        "exposure": 3_000_000,                # 敞口金额
        "sanctions_probability": 0.20,        # 被制裁概率 20%
        "loss_given_sanctions": 0.85          # 制裁后损失率 85%
    },
    {
        "name": "Chinese Tech Company B",
        "exposure": 8_000_000,
        "sanctions_probability": 0.05,        # 较低风险 5%
        "loss_given_sanctions": 0.50
    },
    {
        "name": "Iranian Bank C",
        "exposure": 1_500_000,
        "sanctions_probability": 0.40,        # 高风险 40%
        "loss_given_sanctions": 0.95
    },
    {
        "name": "UK Manufacturing Company D",
        "exposure": 12_000_000,
        "sanctions_probability": 0.01,        # 极低风险 1%
        "loss_given_sanctions": 0.30
    }
]

# 计算组合风险敞口
portfolio_risk = frm.calculate_portfolio_sanctions_exposure(counterparties)

print(f"总敞口: ${portfolio_risk['total_exposure']:,.0f}")
print(f"预期损失: ${portfolio_risk['total_expected_loss']:,.0f}")
print(f"预期损失率: {portfolio_risk['expected_loss_rate']:.2f}%")
print(f"\n高风险交易对手 (预期损失 > 5%):")
for cp in portfolio_risk['high_risk_counterparties']:
    print(f"  • {cp['name']}")
    print(f"    预期损失: ${cp['expected_loss']:,.0f} ({cp['expected_loss_percentage']:.2f}%)")
```

**输出示例**:
```
总敞口: $24,500,000
预期损失: $935,000
预期损失率: 3.82%

高风险交易对手 (预期损失 > 5%):
  • Russian Energy Company A
    预期损失: $510,000 (17.00%)
  • Iranian Bank C
    预期损失: $570,000 (38.00%)
```

### 3. 集成到现有监控系统

#### A. 在数据收集后添加FRM评估

```python
# 在 enhanced_main.py 或 main.py 中添加

from risk_assessment.frm_integration import SanctionsRiskFRMIntegration
from risk_assessment.intelligent_risk_evaluator import IntelligentRiskEvaluator

async def enhanced_entity_screening(entity_data):
    """增强的实体筛查流程"""
    
    # 1. 原有的智能风险评估
    risk_evaluator = IntelligentRiskEvaluator()
    basic_risk = await risk_evaluator.evaluate_entity_risk(entity_data)
    
    # 2. 添加FRM量化评估
    frm = SanctionsRiskFRMIntegration()
    
    likelihood_factors = {
        "jurisdiction": entity_data.get("country"),
        "industry": entity_data.get("industry"),
        "has_violations": len(entity_data.get("violations", [])) > 0,
        "unusual_transactions": basic_risk.get("transaction_anomaly", False)
    }
    
    impact_factors = {
        "exposure_amount": entity_data.get("total_exposure", 0),
        "business_importance": entity_data.get("importance_level", "medium"),
        "contract_duration_years": entity_data.get("contract_years", 1)
    }
    
    frm_risk = frm.calculate_sanctions_risk_score(
        entity_data,
        likelihood_factors,
        impact_factors
    )
    
    # 3. 合并风险评估结果
    combined_risk = {
        "entity_id": entity_data["id"],
        "entity_name": entity_data["name"],
        "basic_risk_score": basic_risk["risk_score"],
        "frm_risk_score": frm_risk["total_risk_score"],
        "frm_risk_level": frm_risk["risk_level"],
        "composite_score": (basic_risk["risk_score"] + frm_risk["total_risk_score"]) / 2,
        "timestamp": datetime.now().isoformat()
    }
    
    return combined_risk
```

#### B. 在预警系统中使用FRM阈值

```python
# 在 alerts/alert_manager.py 中

class EnhancedAlertManager:
    
    def __init__(self):
        self.frm = SanctionsRiskFRMIntegration()
        self.alert_thresholds = {
            "Critical": 20,  # FRM分数 >= 20 触发严重预警
            "High": 12,      # FRM分数 >= 12 触发高级预警
            "Medium": 6,     # FRM分数 >= 6 触发中级预警
        }
    
    async def check_and_generate_alerts(self, risk_assessment):
        """基于FRM风险评分生成预警"""
        
        frm_score = risk_assessment.get("frm_risk_score", 0)
        frm_level = risk_assessment.get("frm_risk_level", "Low")
        
        if frm_level in ["Critical", "High"]:
            await self.send_urgent_alert({
                "type": "SANCTIONS_RISK_HIGH",
                "entity": risk_assessment["entity_name"],
                "frm_score": frm_score,
                "level": frm_level,
                "action_required": "Immediate review and escalation",
                "timestamp": datetime.now().isoformat()
            })
        elif frm_level == "Medium":
            await self.send_standard_alert({
                "type": "SANCTIONS_RISK_MEDIUM",
                "entity": risk_assessment["entity_name"],
                "frm_score": frm_score,
                "action_required": "Schedule review within 48 hours"
            })
```

#### C. 在报告中展示FRM指标

```python
# 在 reports/report_generator.py 中

class EnhancedReportGenerator:
    
    def generate_executive_summary(self, portfolio_data):
        """生成包含FRM指标的高管摘要报告"""
        
        frm = SanctionsRiskFRMIntegration()
        
        # 计算组合风险
        portfolio_risk = frm.calculate_portfolio_sanctions_exposure(
            portfolio_data["counterparties"]
        )
        
        report = {
            "report_date": datetime.now().isoformat(),
            "executive_summary": {
                "total_entities_monitored": len(portfolio_data["entities"]),
                "high_risk_entities": portfolio_data["high_risk_count"],
                "portfolio_metrics": {
                    "total_exposure": portfolio_risk["total_exposure"],
                    "expected_loss": portfolio_risk["total_expected_loss"],
                    "expected_loss_rate": portfolio_risk["expected_loss_rate"],
                    "var_95_estimate": portfolio_risk["total_expected_loss"] * 1.65  # 简化估算
                },
                "key_risks": portfolio_risk["high_risk_counterparties"]
            },
            "recommendations": self._generate_recommendations(portfolio_risk)
        }
        
        return report
    
    def _generate_recommendations(self, portfolio_risk):
        """基于FRM分析生成建议"""
        recommendations = []
        
        if portfolio_risk["expected_loss_rate"] > 5.0:
            recommendations.append({
                "priority": "High",
                "action": "Review exposure limits",
                "reason": f"Portfolio expected loss rate ({portfolio_risk['expected_loss_rate']:.2f}%) exceeds 5% threshold"
            })
        
        for cp in portfolio_risk["high_risk_counterparties"]:
            if cp["expected_loss_percentage"] > 10.0:
                recommendations.append({
                    "priority": "Critical",
                    "action": f"Reduce exposure to {cp['name']}",
                    "reason": f"Expected loss rate {cp['expected_loss_percentage']:.2f}% is excessive"
                })
        
        return recommendations
```

## 📊 风险评分解释

### 可能性因素 (Likelihood Factors)
| 因素 | 基准分 | 调整 |
|------|--------|------|
| 基准 | 3.0 | - |
| 高风险司法管辖区 | +1.5 | Russia, Iran, North Korea, Syria, Belarus |
| 高风险行业 | +0.5 | Defense, Military, Energy, Banking |
| 历史违规 | +1.0 | 有记录的违规行为 |
| 异常交易 | +0.5 | 交易模式异常 |

### 影响因素 (Impact Factors)
| 因素 | 基准分 | 调整 |
|------|--------|------|
| 基准 | 2.0 | - |
| 敞口金额 | +0.5 - 2.0 | >$100K: +0.5, >$1M: +1.0, >$10M: +2.0 |
| 业务重要性 | +0 - 1.5 | Medium: 0, High: +1.0, Critical: +1.5 |
| 合同期限 | +0.5 | >5年 |

### 风险等级映射
| 分数范围 | 风险等级 | 建议行动 |
|----------|----------|----------|
| 0 - 5 | Low | 标准监控 |
| 6 - 15 | Medium | 加强审查 |
| 16 - 25 | High | 深度尽调、考虑限制敞口 |
| > 25 | Critical | 立即审查、可能终止关系 |

## 🎯 最佳实践

### 1. 定期重新评估
```python
# 每月或季度重新评估所有高风险实体
from datetime import datetime, timedelta

def schedule_reassessment():
    high_risk_entities = get_high_risk_entities()
    for entity in high_risk_entities:
        if entity['last_assessment'] < datetime.now() - timedelta(days=90):
            reassess_entity(entity)
```

### 2. 结合多个信号源
```python
# 不要仅依赖FRM分数，结合多个维度
def comprehensive_risk_assessment(entity):
    return {
        "frm_score": frm.calculate_sanctions_risk_score(...),
        "news_sentiment": analyze_news_sentiment(entity),
        "transaction_anomaly": detect_anomalies(entity),
        "network_risk": calculate_network_risk(entity),
        "final_decision": make_holistic_decision(all_signals)
    }
```

### 3. 文档化决策
```python
# 记录所有风险评估决策
class RiskDecisionLogger:
    def log_assessment(self, entity, risk_score, decision, rationale):
        """记录评估决策用于审计"""
        self.audit_log.append({
            "timestamp": datetime.now(),
            "entity": entity,
            "frm_score": risk_score,
            "decision": decision,
            "rationale": rationale,
            "assessor": current_user
        })
```

## 📝 注意事项

1. **概率估算**: `sanctions_probability` 需要基于专业判断或历史数据
2. **损失率估算**: `loss_given_sanctions` 应该考虑具体业务场景
3. **定期校准**: FRM模型参数应该定期根据实际情况校准
4. **人工审核**: 高风险案例仍需人工专家复核

## 🔗 相关文档

- [完整优化建议](./OPTIMIZATION_RECOMMENDATIONS.md)
- [FRM工具详细文档](../frm_tools_granular/README.md)
- [系统架构文档](./README.md)

## 🆘 故障排除

### FRM工具导入失败
```python
# 检查路径
import sys
print(sys.path)

# 手动添加路径
sys.path.insert(0, '/workspaces/RM_Tools/frm_tools_granular')
```

### NumPy相关错误
```bash
pip install --upgrade numpy
```

### 权限问题
```bash
chmod +x /workspaces/RM_Tools/frm_tools_granular/*.py
```

---

**更新日期**: 2025-10-01  
**版本**: 1.0.0
