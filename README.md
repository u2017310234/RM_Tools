# RM_Tools

**风险管理工具集** - 金融机构风险管理与智能分析工具

---

## 🌟 核心项目

### 1. Excel 智能转换系统（两阶段架构）

将金融机构的 Excel 报表（包含复杂公式、VBA）智能转换为生产级 Python 代码

#### 📦 项目组成

| 项目 | 功能 | 依赖 | 状态 |
|------|------|------|------|
| **[excel_parser](excel_parser/)** | 第一阶段：机械化提取<br>纯技术的 Excel 结构提取器 | openpyxl, pandas | ✅ 完成 |
| **[excel_to_code](excel_to_code/)** | 第二阶段：AI 智能语义化<br>三层 Agent 架构进行智能分析 | LLM API (Gemini/Claude/GPT) | ✅ 完成 |

#### 🚀 快速开始

```bash
# 方式 1: 一键演示（推荐）
./demo_workflow.sh "Margin Call.xlsm"

# 方式 2: 手动执行两阶段
# 第一阶段：提取结构化 JSON
cd excel_parser
python main.py --input ../Margin_Call.xlsm --output output/margin_call.json

# 第二阶段：AI 智能分析
cd ../excel_to_code
python main.py --input ../excel_parser/output/margin_call.json
```

#### 📚 详细文档

- **[项目架构说明](PROJECT_ARCHITECTURE.md)** - 两阶段架构设计理念
- **[快速开始指南](QUICKSTART.md)** - 详细使用教程
- **[第一阶段文档](excel_parser/README.md)** - excel_parser 详细说明
- **[第二阶段文档](excel_to_code/README.md)** - excel_to_code 详细说明

---

## 🎯 其他风险管理工具

### 金融风险分析

- **[frm_tools](frm_tools/)** - 金融风险管理工具集
  - 风险识别、评估、监控
  - 合规管理、事件记录
  - 策略管理、控制评估

- **[frm_tools_granular](frm_tools_granular/)** - 精细化风险管理
  - 更细粒度的风险分析
  - 高级风险模型

### 企业风险建模

- **[enterprise_risk_graph](enterprise_risk_graph/)** - 企业风险图谱
  - 基于图数据库的风险关联分析
  - 供应链风险传导模拟
  - LLM 集成的智能风险识别

- **[enterprise_risk_lstm](enterprise_risk_lstm/)** - LSTM 风险预测
  - 时间序列风险预测
  - 深度学习风险建模
  - 可视化风险趋势

### 专项管理工具

- **[asset_management_admission](asset_management_admission/)** - 资产管理准入系统
  - 尽职调查、合规审查
  - 项目监控、风险评估
  - AI 风险识别

- **[risk_case_management](risk_case_management/)** - 风险案例管理
  - 案例库管理
  - 知识图谱构建

- **[sanctions_compliance_monitor](sanctions_compliance_monitor/)** - 制裁合规监控
  - 制裁名单监控
  - 合规检查自动化

- **[public_opinion_monitoring](public_opinion_monitoring/)** - 舆情监控
  - 舆情数据采集
  - 情感分析

### Excel 工具

- **[excel_workbook_diff](excel_workbook_diff/)** - Excel 文件对比
  - 工作簿差异分析
  - 变更报告生成

- **[wps-advanced-toolkit](wps-advanced-toolkit/)** - WPS 高级工具包
  - WPS 自动化工具

- **[wps-json-to-comments](wps-json-to-comments/)** - JSON 转 WPS 批注

### AI 辅助工具

- **[finmod_copilot](finmod_copilot/)** - 金融建模 Copilot
  - 早期的 Excel 转代码探索
  - VBA 提取与分析

- **[ai-annotation-system](ai-annotation-system/)** - AI 标注系统
  - 数据标注工具
  - 支持离线使用

---

## 💻 技术栈

### 核心技术

- **Python 3.8+** - 主要开发语言
- **openpyxl** - Excel 文件解析
- **pandas/numpy** - 数据处理
- **LLM APIs** - AI 智能分析（Gemini, Claude, ChatGPT）

### 风险建模

- **PyTorch/TensorFlow** - 深度学习框架
- **NetworkX** - 图分析
- **Matplotlib/Plotly** - 可视化

### 其他工具

- **FastAPI** - Web API
- **Jupyter** - 交互式分析

---

## 📖 使用场景

### 1. Excel 报表自动化

**问题**: 金融机构有大量手工 Excel 报表，包含复杂公式和 VBA

**解决方案**: 使用 excel_parser + excel_to_code 两阶段转换

```bash
# 提取结构
cd excel_parser
python main.py --input risk_report.xlsm --output output/risk_report.json

# AI 生成代码
cd ../excel_to_code
python main.py --input ../excel_parser/output/risk_report.json --generate
```

### 2. 风险评估与监控

**问题**: 需要实时监控多维度风险指标

**解决方案**: 使用 frm_tools + enterprise_risk_lstm

```bash
# 风险识别
python frm_tools/risk_identification.py

# LSTM 预测
python enterprise_risk_lstm/prediction/forecast.py
```

### 3. 合规检查

**问题**: 制裁名单检查、合规审查

**解决方案**: 使用 sanctions_compliance_monitor + asset_management_admission

### 4. 供应链风险

**问题**: 供应链风险传导分析

**解决方案**: 使用 enterprise_risk_graph

```bash
python enterprise_risk_graph/supply_chain/risk_propagation.py
```

---

## 🛠️ 安装与配置

### 基础安装

```bash
# 克隆仓库
git clone <repository-url>
cd RM_Tools

# 安装通用依赖
pip install -r requirements.txt
```

### 特定项目安装

```bash
# Excel 智能转换（第一阶段）
cd excel_parser
pip install -r requirements.txt

# Excel 智能转换（第二阶段，需 LLM）
cd ../excel_to_code
pip install -r requirements.txt

# 企业风险图谱
cd ../enterprise_risk_graph
pip install -r requirements.txt

# LSTM 风险预测
cd ../enterprise_risk_lstm
pip install -r requirements.txt
```

### LLM API 配置（可选）

编辑 `excel_to_code/config.py`:

```python
# 选择 LLM 提供商
LLM_PROVIDER = "gemini"

# API Keys
GEMINI_API_KEY = "your-api-key"
ANTHROPIC_API_KEY = "your-api-key"
OPENAI_API_KEY = "your-api-key"
```

---

## 📊 项目状态

| 项目 | 状态 | 最后更新 |
|------|------|----------|
| excel_parser | ✅ 生产就绪 | 2024 |
| excel_to_code | ✅ 生产就绪 | 2024 |
| frm_tools | ✅ 稳定 | 2024 |
| enterprise_risk_graph | 🔄 开发中 | 2024 |
| enterprise_risk_lstm | 🔄 开发中 | 2024 |
| asset_management_admission | ✅ 稳定 | 2024 |

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

### 开发指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📝 许可证

见 [LICENSE](LICENSE) 文件

---

## 📧 联系方式

如有问题或建议，欢迎提交 Issue

---

## 🎓 学习资源

- **[PROJECT_ARCHITECTURE.md](PROJECT_ARCHITECTURE.md)** - 两阶段架构详解
- **[QUICKSTART.md](QUICKSTART.md)** - 快速开始教程
- **[excel_to_code/ARCHITECTURE_INSIGHTS.md](excel_to_code/ARCHITECTURE_INSIGHTS.md)** - 架构洞察

---

## ⭐ Star History

如果这个项目对你有帮助，请给一个 Star ⭐️

---

**RM_Tools** - 让风险管理更智能 🚀
 
