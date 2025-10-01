# 券商资产管理项目准入全流程组件

## 概述

这是一个完整的券商资产管理项目准入全流程组件，提供了从项目申请到后期监控的端到端解决方案。该组件遵循标准的投资管理流程，确保每个项目都经过严格的评估和审查。

## 功能特性

### 🔄 完整的六步流程
1. **项目申请与初步筛选** - 接收项目申请并进行基本资格审查
2. **尽职调查** - 执行法律、财务、业务三个维度的详细调查
3. **风险评估** - 全面评估市场、信用、运营、流动性风险
4. **合规审查** - 检查监管合规、内部政策、ESG标准、反洗钱要求
5. **投资决策** - 基于综合评估做出投资决策
6. **项目建档与后期监控** - 建立项目档案并设置持续监控

### 🎯 核心功能
- ✅ 模块化设计，可独立使用或集成使用
- ✅ 标准化的数据接口和输出格式
- ✅ 可配置的评估标准和决策规则
- ✅ 完整的文档追踪和审计功能
- ✅ 自动化的监控计划生成
- ✅ 丰富的报告和摘要功能

## 快速开始

### 安装依赖

```bash
pip install pandas numpy openpyxl
```

### 基本使用

```python
from asset_management_admission import AssetManagementWorkflow

# 创建工作流实例
workflow = AssetManagementWorkflow()

# 定义筛选标准
screening_criteria = {
    'min_investment': 1000000  # 最小投资额
}

# 执行完整流程
result = workflow.execute_full_workflow('projects.xlsx', screening_criteria)

# 查看结果
print(f"最终决策: {result['final_decision']['decision']}")
```

### 运行演示

```bash
cd asset_management_admission
python demo.py
```

## 架构设计

### 模块结构

```
asset_management_admission/
├── __init__.py                 # 包初始化文件
├── workflow_controller.py      # 主工作流控制器
├── project_application.py      # 项目申请处理
├── due_diligence.py           # 尽职调查
├── risk_assessment.py         # 风险评估
├── compliance_review.py       # 合规审查
├── investment_decision.py     # 投资决策
├── project_monitoring.py      # 项目监控
├── demo.py                    # 使用演示
└── README.md                  # 说明文档
```

### 类图关系

```
AssetManagementWorkflow (主控制器)
├── ProjectApplication (项目申请)
├── DueDiligence (尽职调查)
├── RiskAssessment (风险评估)
├── ComplianceReview (合规审查)
├── InvestmentDecision (投资决策)
└── ProjectMonitoring (项目监控)
```

## 详细功能说明

### 1. 项目申请与初步筛选 (ProjectApplication)

**功能**: 处理项目申请数据的加载和初步筛选

**主要方法**:
- `load_project_data()` - 加载Excel/CSV格式的项目数据
- `preliminary_screening()` - 根据设定标准筛选项目

**输入格式**:
```excel
ProjectName | InvestmentAmount | Industry
项目A       | 1500000         | Tech
项目B       | 2200000         | Health
```

### 2. 尽职调查 (DueDiligence)

**功能**: 执行全面的尽职调查

**调查维度**:
- 法律尽职调查 - 诉讼历史、知识产权、监管合规
- 财务尽职调查 - 财务报表、盈利能力、现金流
- 业务尽职调查 - 市场前景、竞争优势、管理团队

### 3. 风险评估 (RiskAssessment)

**功能**: 识别和量化项目风险

**风险类型**:
- 市场风险 - 基于行业和市场环境
- 信用风险 - 基于投资规模和财务状况
- 运营风险 - 基于管理团队和运营模式
- 流动性风险 - 基于项目类型和退出机制

**输出**: 1-10分的风险评分和风险等级

### 4. 合规审查 (ComplianceReview)

**功能**: 全面的合规性检查

**审查领域**:
- 监管合规 - 证监会、银保监会等监管要求
- 内部政策 - 公司投资政策和流程
- ESG合规 - 环境、社会、治理标准
- AML合规 - 反洗钱要求

### 5. 投资决策 (InvestmentDecision)

**功能**: 综合各项评估结果做出投资决策

**决策因素**:
- 财务指标评估 (权重30%)
- 战略匹配度 (权重25%)
- 风险评分 (权重25%)
- 合规评分 (权重20%)

**决策结果**:
- 批准
- 有条件批准
- 拒绝

### 6. 项目建档与监控 (ProjectMonitoring)

**功能**: 建立项目档案和设置监控计划

**核心功能**:
- 项目档案创建
- 监控计划设置
- 预警机制
- 状态更新
- 监控报告生成

## 配置选项

### 筛选标准配置

```python
screening_criteria = {
    'min_investment': 1000000,      # 最小投资额
    'max_risk_level': 'High',       # 最大风险等级
    'allowed_industries': ['Tech', 'Health', 'Finance']  # 允许的行业
}
```

### 决策标准配置

```python
decision_criteria = {
    'min_investment_threshold': 500000,    # 最小投资门槛
    'max_risk_score': 7.0,                # 最大风险评分
    'min_compliance_score': 80.0,         # 最小合规评分
}
```

## 输出格式

### 工作流结果

```json
{
    "workflow_id": "WF_20241201_143022",
    "start_time": "2024-12-01 14:30:22",
    "end_time": "2024-12-01 14:32:15",
    "workflow_status": "已完成",
    "steps_completed": ["项目申请与初步筛选", "尽职调查", ...],
    "reports": {
        "due_diligence": {...},
        "risk_assessment": {...},
        "compliance_review": {...}
    },
    "final_decision": {
        "decision": "有条件批准",
        "decision_score": 7.25,
        "reason": "项目基本符合要求，需满足特定条件",
        "conditions": ["制定详细的风险缓解计划"]
    },
    "monitoring_setup": {...}
}
```

## 扩展性

### 添加新的评估维度

1. 创建新的评估类
2. 在 `workflow_controller.py` 中添加相应步骤
3. 更新决策逻辑

### 自定义评分算法

可以通过继承基类并重写评分方法来实现自定义算法：

```python
class CustomRiskAssessment(RiskAssessment):
    def assess_market_risk(self):
        # 自定义市场风险评估逻辑
        pass
```

## 最佳实践

### 数据准备
- 确保项目数据格式正确且完整
- 定期更新筛选标准和决策规则
- 建立标准的数据字典

### 流程管理
- 为每个项目建立完整的审计追踪
- 定期检查和更新合规要求
- 确保监控计划的及时执行

### 风险管控
- 设置合理的风险阈值
- 建立有效的预警机制
- 定期评估和调整风险模型

## 故障排除

### 常见问题

1. **文件格式错误**
   - 确保Excel/CSV文件包含必需的列
   - 检查数据类型是否正确

2. **导入错误**
   - 确保所有依赖包已安装
   - 检查文件路径是否正确

3. **评估结果异常**
   - 检查输入数据的完整性
   - 验证配置参数的合理性

## 版本历史

- **v1.0.0** - 初始版本，包含完整的六步流程

## 贡献指南

欢迎提交Issue和Pull Request来改进这个组件。

## 许可证

本项目采用 MIT 许可证。

## 联系方式

如有问题或建议，请联系开发团队。
