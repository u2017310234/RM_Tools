# EWS 快速开始指南

## 5分钟上手

### 1. 安装依赖

```bash
cd /workspaces/RM_Tools/ews
pip install -r requirements.txt
```

### 2. 运行演示

```bash
python demo.py
```

你会看到3个演示场景：
- 法律/监管事件（财务造假立案调查）
- 市场信号事件（销量下滑）
- 供应链风险事件（供应商断供）

### 3. 查看输出

演示会生成3个JSON报告文件：
- `demo_report_legal.json`
- `demo_report_market.json`
- `demo_report_supply_chain.json`

### 4. 测试你的第一个事件

创建一个Python脚本 `my_first_event.py`:

```python
from ews.orchestrator.router import classify_event
from ews.orchestrator.models import RawEvent
from ews.agent_core.agent_executor import run_analysis

# 创建你的事件
raw_event = RawEvent(
    source="my_source",
    timestamp="2025-11-03T20:00:00Z",
    content="[在这里输入你的风险事件描述]",
    metadata={"customer_id": "CUST_999"}
)

# 分类和分析
routed_event = classify_event(raw_event)
print(f"事件被路由到: {routed_event.playbook_id}")

risk_report = run_analysis(routed_event)
print(f"\n风险等级: {risk_report.risk_level.value}")
print(f"分析摘要: {risk_report.analysis_summary}")
```

运行：
```bash
python my_first_event.py
```

## 理解核心概念

### 数据流

```
你的事件 → 路由器 → 选择剧本 → AI分析 → 风险报告
```

### 7个剧本

1. **市场信号** - 价格、销量变化
2. **运营困难** - 停工、停产
3. **供应链** - 断供、原材料问题
4. **法律监管** - 立案、诉讼、处罚
5. **公司治理** - 高管变动、股权变化
6. **财务恶化** - 亏损、现金流问题
7. **信心指标** - 评级下调、舆情危机

### 10个工具

Agent可以调用这些工具获取数据：
1. 内部信审数据库
2. 内部财务数据
3. EWS历史警报
4. 财务预测
5. 法律数据库
6. 宏观/行业数据
7. 竞争对手数据
8. 供应链数据
9. 外部新闻
10. 社交媒体舆情

## 运行测试

```bash
# 安装pytest
pip install pytest

# 运行所有测试
pytest tests/ -v

# 运行特定测试
pytest tests/test_ews.py::TestOrchestrator -v
```

## 下一步

### 生产环境部署

当前版本是"核心框架"，生产环境需要：

1. **配置LLM API**
   - 在 `config.py` 设置你的API密钥
   - 实现 `agent_executor.py` 中的 `call_llm()` 函数

2. **连接真实数据源**
   - 修改 `toolbox/tool_definitions.py` 中的工具函数
   - 连接你的数据库和API

3. **优化性能**
   - 实现异步工具调用
   - 添加缓存机制
   - 优化SOP提示词

### 自定义开发

- **添加新剧本**: 查看 `DOCUMENTATION.md` 的"扩展指南"部分
- **修改SOP**: 编辑 `agent_core/playbooks/` 中的文件
- **调整分类**: 修改 `orchestrator/router.py` 中的关键词

## 需要帮助？

- 📖 完整文档: `DOCUMENTATION.md`
- 🐛 问题追踪: 在项目仓库创建Issue
- 💡 示例代码: 查看 `demo.py`

## 项目结构速览

```
ews/
├── orchestrator/       # 事件路由器
│   ├── router.py      # 分类逻辑
│   └── models.py      # 数据模型
├── toolbox/           # 10个工具
│   └── tool_definitions.py
├── agent_core/        # AI Agent核心
│   ├── agent_executor.py  # ReAct循环
│   └── playbooks/     # 7个剧本SOP
├── output/            # 输出Schema
│   └── schemas.py
├── tests/             # 测试
├── config.py          # 配置
├── demo.py            # 演示脚本
└── README.md          # 项目说明
```

Happy coding! 🚀
