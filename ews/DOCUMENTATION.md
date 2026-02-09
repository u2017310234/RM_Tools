# EWS 事件驱动AI核心 - 项目文档

## 项目概述

本项目实现了一个基于 **SOP驱动的AI智能体（SOP-Driven AI Agent）** 架构的早期预警系统（EWS）核心引擎。

## 架构设计

### 核心数据流

```
原始事件 (RawEvent)
    ↓
[FR 1] Orchestrator (路由器)
    ↓
路由事件 (RoutedEvent)
    ↓
[FR 3] Agent Executor (执行器)
    ↓ 使用 [FR 4] Playbooks (剧本SOP)
    ↓ 调用 [FR 2] Toolbox (工具箱)
    ↓
[FR 5] Risk Report (风险报告)
```

## 功能模块详解

### FR 1: Orchestrator (orchestrator/)

**职责**: 事件分类和路由

**核心文件**:
- `router.py`: 实现事件分类逻辑（基于关键词或LLM）
- `models.py`: 定义 RawEvent 和 RoutedEvent 数据模型

**输入**: RawEvent (原始事件JSON)
**输出**: RoutedEvent (包含 playbook_id)

**分类策略**:
1. 关键词匹配（默认，快速）
2. LLM分类（可选，更准确）

### FR 2: Toolbox (toolbox/)

**职责**: 提供10个核心数据查询工具

**核心文件**:
- `tool_definitions.py`: 定义所有工具的接口和实现

**10个工具**:
1. `search_internal_credit_db` - 信审数据库
2. `fetch_internal_financials` - 财务数据
3. `search_internal_ews_db` - 历史警报
4. `fetch_internal_projections` - 财务预测
5. `search_legal_db` - 法律数据库
6. `search_macro_db` - 宏观/行业数据
7. `search_competitor_db` - 竞争对手数据
8. `search_supply_chain_db` - 供应链数据
9. `search_external_news` - 外部新闻
10. `search_social_media` - 社交媒体舆情

**实现状态**: 所有工具当前为 Mock 实现（返回模拟数据），生产环境需要连接真实数据源。

### FR 3: Agent Executor (agent_core/)

**职责**: 执行ReAct循环，驱动分析流程

**核心文件**:
- `agent_executor.py`: 实现 ReAct (Reasoning and Acting) 循环

**工作流程**:
1. 加载对应的 Playbook SOP
2. 加载可用工具列表
3. 启动 ReAct 循环:
   - **Reason**: LLM根据SOP思考下一步
   - **Act**: 调用工具获取数据
   - 重复直到得出结论或达到最大迭代次数
4. 生成结构化风险报告

**配置**:
- `MAX_ITERATIONS`: 最大循环次数（默认10）
- `TIMEOUT_SECONDS`: 超时时间（默认300秒）

### FR 4: Playbooks (agent_core/playbooks/)

**职责**: 定义7个场景的SOP（标准操作程序）

**7个剧本**:

| Playbook ID | 名称 | 适用场景 |
|------------|------|---------|
| playbook_1_market | 市场信号 | 价格/销量变化 |
| playbook_2_operations | 运营困难 | 停工/停产/裁员 |
| playbook_3_supply_chain | 供应链风险 | 断供/原材料短缺 |
| playbook_4_legal | 法律/监管事件 | 立案调查/诉讼/处罚 |
| playbook_5_governance | 公司治理变化 | 高管离职/股权变动 |
| playbook_6_financials | 财务报表恶化 | 亏损/现金流问题 |
| playbook_7_confidence | 信心指标 | 评级下调/舆情恶化 |

**SOP设计原则**:
- 每个剧本包含明确的分析步骤
- 指定必须调用的工具
- 定义推理逻辑和决策树
- 强调数据驱动（避免臆测）

### FR 5: Output (output/)

**职责**: 定义标准化输出格式

**核心文件**:
- `schemas.py`: 定义 RiskReport Pydantic 模型

**RiskReport 字段**:
- `report_id`: 唯一报告ID
- `customer_id`: 客户ID
- `timestamp`: 生成时间
- `trigger_event_summary`: 触发事件摘要
- `playbook_used`: 使用的剧本
- `risk_level`: 风险等级（High/Medium/Low/Info）
- `analysis_summary`: 分析摘要（1-2句）
- `detailed_reasoning`: 详细推理过程
- `key_facts_found`: 关键发现列表
- `suggested_actions`: 建议行动列表

## 使用指南

### 基本使用

```python
from ews.orchestrator.router import classify_event
from ews.orchestrator.models import RawEvent
from ews.agent_core.agent_executor import run_analysis

# 1. 创建原始事件
raw_event = RawEvent(
    source="external_news",
    timestamp="2025-11-03T18:00:00Z",
    content="XX公司因财务造假被立案调查",
    metadata={"customer_id": "CUST_001"}
)

# 2. 路由到剧本
routed_event = classify_event(raw_event)
print(f"路由到: {routed_event.playbook_id}")

# 3. 执行分析
risk_report = run_analysis(routed_event)
print(f"风险等级: {risk_report.risk_level}")
print(f"分析摘要: {risk_report.analysis_summary}")
```

### 运行演示

```bash
cd /workspaces/RM_Tools/ews
python demo.py
```

### 运行测试

```bash
cd /workspaces/RM_Tools/ews
pytest tests/ -v
```

## 配置

### 环境变量

在 `config.py` 或环境变量中设置：

```bash
export OPENAI_API_KEY="your-api-key"
export DEFAULT_LLM_PROVIDER="openai"  # or "anthropic"
```

### 配置选项

- `OPENAI_MODEL`: OpenAI模型名称（默认: gpt-4-turbo-preview）
- `ANTHROPIC_MODEL`: Anthropic模型名称（默认: claude-3-opus-20240229）
- `MAX_ITERATIONS`: Agent最大迭代次数（默认: 10）
- `TIMEOUT_SECONDS`: 分析超时时间（默认: 300）

## 生产部署注意事项

### 1. LLM集成
当前 `agent_executor.py` 中的 `call_llm()` 函数是占位符。生产环境需要：
- 实现真实的 OpenAI/Anthropic API调用
- 添加错误处理和重试逻辑
- 实现token使用跟踪

### 2. 工具实现
当前所有工具返回Mock数据。生产环境需要：
- 连接真实的数据库（信审、财务、EWS等）
- 实现外部API调用（新闻、社交媒体等）
- 添加缓存机制
- 实现异步并发查询

### 3. 结构化输出
当前 `parse_llm_response()` 使用简单的文本解析。建议：
- 使用 OpenAI 的 Function Calling
- 使用 Anthropic 的 Tool Use
- 或使用 JSON Schema 约束LLM输出

### 4. 监控和日志
建议添加：
- 详细的执行日志
- 性能监控（每步耗时）
- LLM token使用统计
- 工具调用频率统计

### 5. 安全性
注意：
- API密钥管理
- 数据访问权限控制
- 输入验证和清洗
- 输出内容审查

## 扩展指南

### 添加新的Playbook

1. 在 `agent_core/playbooks/` 创建新文件: `playbook_8_new.py`
2. 定义 `SOP_PROMPT` 常量
3. 在 `orchestrator/router.py` 的 `PLAYBOOKS` 字典中添加分类规则

### 添加新的Tool

1. 在 `toolbox/tool_definitions.py` 中:
   - 定义 Input Schema (Pydantic模型)
   - 实现工具函数
   - 添加到 `TOOLS` 列表

### 自定义风险等级

修改 `output/schemas.py` 中的 `RiskLevel` 枚举。

## 常见问题

### Q: 为什么工具返回的都是Mock数据？
A: 这是设计的。本项目是"核心框架"，重点是架构和流程。实际数据集成需要根据具体环境实施。

### Q: 如何提高分类准确性？
A: 使用 `classify_event(raw_event, use_llm=True)` 启用LLM分类，但需要先实现真实的LLM调用。

### Q: Agent执行时间太长怎么办？
A: 调整 `Config.MAX_ITERATIONS` 和 `Config.TIMEOUT_SECONDS`，或优化Playbook SOP减少不必要的工具调用。

## 项目状态

### 已完成
- ✅ 完整的模块化架构
- ✅ 7个Playbook SOP定义
- ✅ 10个工具接口定义
- ✅ ReAct循环框架
- ✅ 标准化输出Schema
- ✅ 演示脚本和基本测试

### 待实现（生产环境）
- ⏳ 真实LLM API集成
- ⏳ 真实数据源连接
- ⏳ 结构化输出解析
- ⏳ 异步执行支持
- ⏳ 完整的错误处理
- ⏳ 监控和日志系统

## License

MIT License
