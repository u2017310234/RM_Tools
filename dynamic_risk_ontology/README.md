# Dynamic Risk Ontology (DRO) - 企业级动态风险本体系统

## 📋 项目概述

**Dynamic Risk Ontology (DRO)** 是一个企业级的资产质量监控决策操作系统，基于"本体优先"架构，实现可信的、可演进的数字孪生模型。

### 三大核心能力

1. **信任 (Trust)** - 100% 可信的人工审核流程
2. **智能 (Intelligence)** - 可插拔的多模型并行推演引擎
3. **行动 (Action)** - 可跟踪、可审计的任务闭环

## 🎯 MVP 目标

当一个上市公司（关联方）发布盈利预警时，系统能够：
1. ✅ 可信地（经审核地）摄入该事件
2. ✅ 自动推演对信贷客户的多维度风险传染
3. ✅ 允许分析师创建处置任务（行动闭环）

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                      审核前端 (HITL)                          │
│                    React + D3.js 可视化                       │
└────────────────────────┬────────────────────────────────────┘
                         │ REST API
┌────────────────────────┴────────────────────────────────────┐
│                    应用 API (FastAPI)                         │
│  ┌─────────────┬──────────────┬─────────────────────────┐   │
│  │ 分析接口    │  审核接口     │    行动接口              │   │
│  └─────────────┴──────────────┴─────────────────────────┘   │
└──────┬────────────────────────┬─────────────────────────────┘
       │                        │
   ┌───▼───┐               ┌────▼─────┐
   │ Neo4j │◄──────────────│  Celery  │
   │ Graph │               │ 推演引擎  │
   │  DB   │               └────▲─────┘
   └───▲───┘                    │
       │                        │
   ┌───┴─────────────────────┬──┴──────┐
   │  数据摄入服务 (LangChain) │ Redis   │
   │  + LLM 提取器            │ Broker  │
   └─────────────────────────┴─────────┘
```

## 📁 项目结构

```
dynamic_risk_ontology/
├── README.md                      # 项目文档
├── docker-compose.yml             # Docker 编排
├── .env.example                   # 环境变量模板
├── requirements.txt               # Python 依赖
│
├── ontology/                      # 组件1: 本体模型
│   ├── models.py                  # 节点和边的数据模型
│   ├── schema.cypher              # Neo4j 初始化脚本
│   └── connector.py               # Neo4j 连接器
│
├── ingestion/                     # 组件2: 数据摄入服务
│   ├── service.py                 # 主服务入口
│   ├── llm_extractor.py           # LLM 提取器
│   ├── prompts.py                 # 提示词模板
│   └── monitors/                  # 数据源监控器
│       ├── news_monitor.py        # 新闻监控
│       └── file_monitor.py        # 文件监控
│
├── inference/                     # 组件3: 推演引擎
│   ├── engine.py                  # Celery 任务引擎
│   ├── scheduler.py               # 模型调度器
│   ├── registry.py                # 模型注册表
│   └── models/                    # 风险模型插件
│       ├── base.py                # 基类
│       ├── guarantee_risk.py      # 担保风险模型
│       ├── equity_risk.py         # 股权风险模型
│       └── gnn_model.py           # GNN 模型
│
├── api/                           # 组件4: 应用 API
│   ├── main.py                    # FastAPI 主入口
│   ├── routes/
│   │   ├── analytics.py           # 分析接口
│   │   ├── review.py              # 审核接口
│   │   └── actions.py             # 行动接口
│   ├── schemas.py                 # Pydantic 数据模型
│   └── dependencies.py            # 依赖注入
│
├── frontend/                      # 组件5: 审核前端
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ReviewDashboard.jsx
│   │   │   ├── EventDetail.jsx
│   │   │   └── TaskManager.jsx
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
├── common/                        # 共享组件
│   ├── config.py                  # 配置管理
│   ├── message_queue.py           # 消息队列封装
│   └── logger.py                  # 日志工具
│
└── tests/                         # 测试
    ├── test_ontology.py
    ├── test_ingestion.py
    ├── test_inference.py
    └── test_api.py
```

## 🚀 快速开始

### 1. 环境准备

```bash
# 克隆项目
cd /workspaces/RM_Tools/dynamic_risk_ontology

# 复制环境变量
cp .env.example .env

# 编辑 .env 文件，填入必要的配置
nano .env
```

### 2. 启动服务

```bash
# 使用 Docker Compose 启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps
```

### 3. 初始化数据库

```bash
# 执行 Neo4j 初始化脚本
docker-compose exec api python -m ontology.init_db
```

### 4. 访问服务

- **API 文档**: http://localhost:8000/docs
- **审核前端**: http://localhost:3000
- **Neo4j 浏览器**: http://localhost:7474

## 📖 核心概念

### 本体模型 (Ontology)

#### 节点类型 (Nodes)
- `Entity` - 实体（公司/个人）
- `Asset` - 资产（贷款/债券）
- `Event` - 事件（盈利预警/处罚等）
- `Document` - 证据（PDF/HTML）
- `Issuer` - 发布方（监管机构/评级机构）
- `User` - 系统用户
- `Task` - 处置任务

#### 边类型 (Edges)
- **静态关系**: `HAS_RELATIONSHIP`, `OWNS_ASSET`
- **动态事件**: `ACTED_ON`, `ISSUED_BY`, `REFERENCES_DOC`
- **推演结果**: `INFERRED_IMPACT_ON`
- **行动闭环**: `IS_ABOUT`, `ASSIGNED_TO`

### 审核流程 (Trust Workflow)

```
新事件 → status: 'pending' → 人工审核 → status: 'approved' → 触发推演
                                    ↓
                               status: 'rejected' → 归档
```

### 推演引擎 (Inference Engine)

支持可插拔的风险模型：
- 规则基础模型（担保链、股权穿透）
- 图神经网络（GNN）
- 自定义模型（通过插件接口）

## 🔧 配置说明

### 环境变量

```bash
# Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password

# Redis
REDIS_URL=redis://localhost:6379/0

# LLM API
OPENAI_API_KEY=sk-...
# 或使用 Gemini
GOOGLE_API_KEY=...

# 消息队列
RABBITMQ_URL=amqp://guest:guest@localhost:5672/

# API
API_HOST=0.0.0.0
API_PORT=8000
```

## 📊 使用示例

### 1. 摄入一个事件

```bash
# 通过 API 手动提交
curl -X POST http://localhost:8000/ingestion/submit \
  -H "Content-Type: application/json" \
  -d '{
    "text": "XX公司发布2024年度盈利预警，预计亏损5000万元",
    "source_url": "https://example.com/news/123"
  }'
```

### 2. 审核事件

```bash
# 获取待审核事件列表
curl http://localhost:8000/review/pending_events

# 批准事件
curl -X POST http://localhost:8000/review/approve_event/Event_001 \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 3. 查询推演结果

```bash
# 查询某个客户的风险
curl http://localhost:8000/analytics/entity/Client_A/inferred_risks
```

### 4. 创建处置任务

```bash
curl -X POST http://localhost:8000/actions/task \
  -H "Content-Type: application/json" \
  -d '{
    "title": "调查XX公司担保链影响",
    "assigneeId": "User_001",
    "aboutEventId": "Event_001",
    "dueDate": "2025-11-10"
  }'
```

## 🧪 测试

```bash
# 运行所有测试
pytest tests/

# 运行特定测试
pytest tests/test_inference.py -v

# 运行端到端测试
pytest tests/test_e2e.py
```

## 📈 性能优化

- **Neo4j 索引**: 自动为 `id`, `status` 等字段创建索引
- **Celery 并行**: 支持多 worker 并行处理推演任务
- **Redis 缓存**: 缓存频繁查询的图结构
- **分页查询**: API 默认分页，避免大数据量查询

## 🔒 安全性

- ✅ JWT 身份认证
- ✅ 基于角色的访问控制 (RBAC)
- ✅ 审计日志（所有操作记录 `createdBy`, `approvedBy`）
- ✅ 数据版本控制（保留历史状态）

## 📚 扩展开发

### 添加新的风险模型

1. 在 `inference/models/` 创建新模型文件
2. 继承 `BaseRiskModel`
3. 在 `registry.json` 注册模型

```python
# inference/models/my_model.py
from .base import BaseRiskModel

class MyRiskModel(BaseRiskModel):
    def calculate(self, relationship, source_entity, target_entity):
        # 实现你的风险计算逻辑
        return {
            "risk_score": 0.75,
            "inferred_amount": 1000000
        }
```

## 🤝 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

MIT License

## 📞 联系方式

- 项目维护者: RM_Tools Team
- Email: support@example.com
- Issue Tracker: GitHub Issues

---

**注意**: 这是一个企业级系统，请在生产环境部署前进行充分的安全审计和性能测试。
