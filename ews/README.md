# EWS 事件驱动AI核心 (Event-Driven AI Core)

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Status: Core Complete](https://img.shields.io/badge/Status-Core%20Complete-green.svg)]()

## 📋 项目概述

这是一个用于资产质量早期预警（EWS）的**事件驱动AI核心**系统。本项目实现了一个**SOP驱动的AI智能体（SOP-Driven AI Agent）**架构，能够自动分析风险事件并生成结构化风险报告。

## ✨ 核心特性

- 🎯 **7大风险剧本**: 覆盖市场、运营、供应链、法律、治理、财务、信心等主要风险场景
- 🔧 **10大数据工具**: 完整的数据查询工具集，支持内外部数据源
- 🤖 **ReAct执行引擎**: 实现思考-行动循环，智能调用工具分析风险
- 📊 **结构化输出**: 标准化JSON格式风险报告，易于集成
- 📚 **详细文档**: 5份完整文档，从快速开始到架构设计应有尽有
- 🧪 **可测试性**: Mock友好的设计，便于单元测试和集成测试

## 核心架构

### 数据流

1. **输入（Input）**: 包含"事件型"风险信号的原始JSON对象
2. **处理（Process）**:
   - **路由（Route）**: `Orchestrator` 解析输入并分类到7个剧本之一
   - **执行（Execute）**: `AgentExecutor` 加载对应剧本并调用工具执行CoT推理
3. **输出（Output）**: 结构化的JSON风险分析报告

### 核心组件

```
ews/
├── orchestrator/       # FR 1: 路由与分诊器
├── toolbox/           # FR 2: 10个核心工具
├── agent_core/        # FR 3 & FR 4: Agent执行器和剧本
│   └── playbooks/     # 7个SOP剧本
├── output/            # FR 5: 报告输出Schema
└── demo.py            # 演示脚本
```

## 安装

```bash
pip install -r requirements.txt
```

## 快速开始

```python
from ews.orchestrator.router import classify_event
from ews.agent_core.agent_executor import run_analysis

# 1. 输入原始事件
raw_event = {
    "source": "external_news",
    "timestamp": "2025-11-03T18:00:00Z",
    "content": "XX公司今日公告，因涉嫌财务造假，被监管机构立案调查。",
    "metadata": {"customer_id": "CUST_001"}
}

# 2. 路由到对应剧本
routed_event = classify_event(raw_event)

# 3. 执行分析
risk_report = run_analysis(routed_event)

print(risk_report.json(indent=2))
```

## 7大剧本（Playbooks）

1. **Playbook 1**: 市场信号（价格/销量变化）
2. **Playbook 2**: 运营困难（停工/停产）
3. **Playbook 3**: 供应链风险（断供）
4. **Playbook 4**: 重大法律/监管事件
5. **Playbook 5**: 公司治理变化（高管离职/股权变动）
6. **Playbook 6**: 财务报表恶化
7. **Playbook 7**: 信心指标（评级下调/舆情恶化）

## 10大核心工具

1. `search_internal_credit_db` - 内部信审数据库
2. `fetch_internal_financials` - 内部财务数据
3. `search_internal_ews_db` - 历史警报
4. `fetch_internal_projections` - 财务预测
5. `search_legal_db` - 法律/工商数据库
6. `search_macro_db` - 宏观/行业数据
7. `search_competitor_db` - 竞争对手数据
8. `search_supply_chain_db` - 供应链数据
9. `search_external_news` - 外部新闻
10. `search_social_media` - 社交媒体舆情

## ⚙️ 配置

### LLM 提供商设置

```bash
# 方式1: OpenAI
export OPENAI_API_KEY="your-key"

# 方式2: Anthropic  
export ANTHROPIC_API_KEY="your-key"

# 方式3: Google Gemini (推荐！)
export GEMINI_API_KEY="your-key"
export DEFAULT_LLM_PROVIDER="gemini"
```

### 支持的提供商

| 提供商 | 模型 | 上下文 | 特点 |
|--------|------|--------|------|
| OpenAI | GPT-4 Turbo | 128K | 性能强大 |
| Anthropic | Claude 3 Opus | 200K | 安全可靠 |
| **Gemini** ⭐ | Gemini 1.5 Pro | **2M** | 免费额度、超大上下文 |

### Gemini 快速开始

```python
from llm_integration import LLMClient

# 创建 Gemini 客户端
client = LLMClient(provider="gemini")

messages = [{"role": "user", "content": "分析风险..."}]
response = client.call(messages)
```

获取 Gemini API: https://makersuite.google.com/app/apikey

## License

MIT License
