# 📚 文档导航

欢迎使用 **Excel 智能转换系统**！本指南帮助你快速找到所需的文档。

---

## 🚀 快速入口

### 我是新用户，想快速开始

1. **[QUICKSTART.md](QUICKSTART.md)** - 5 分钟快速上手
   - 安装依赖
   - 运行示例
   - 常见问题

2. **[demo_workflow.sh](demo_workflow.sh)** - 一键演示脚本
   ```bash
   ./demo_workflow.sh "Margin Call.xlsm"
   ```

### 我想了解架构设计

1. **[PROJECT_ARCHITECTURE.md](PROJECT_ARCHITECTURE.md)** - 两阶段架构总览
   - 为什么拆分？
   - 如何工作？
   - 使用场景

2. **[ARCHITECTURE_COMPARISON.md](ARCHITECTURE_COMPARISON.md)** - 详细对比分析
   - 旧 vs 新架构
   - 设计理念
   - 性能对比

### 我想查看项目完成情况

**[REFACTORING_SUMMARY.md](REFACTORING_SUMMARY.md)** - 重构完成总结
- 已完成的工作
- 待完成的工作
- 后续优化建议

---

## 📖 分阶段文档

### 第一阶段: excel_parser（机械化提取）

| 文档 | 内容 |
|------|------|
| **[excel_parser/README.md](excel_parser/README.md)** | 第一阶段完整文档 |
| **[excel_parser/extractors/excel_parser.py](excel_parser/extractors/excel_parser.py)** | 核心提取器代码（583 行） |

**快速命令**:
```bash
cd excel_parser
python main.py --input ../Margin_Call.xlsm --output output/margin_call.json
```

### 第二阶段: excel_to_code（AI 智能语义化）

| 文档 | 内容 |
|------|------|
| **[excel_to_code/README.md](excel_to_code/README.md)** | 第二阶段完整文档 |
| **[excel_to_code/ARCHITECTURE_INSIGHTS.md](excel_to_code/ARCHITECTURE_INSIGHTS.md)** | 架构洞察 |
| **[excel_to_code/PROJECT_SUMMARY.md](excel_to_code/PROJECT_SUMMARY.md)** | 项目总结 |
| **[excel_to_code/EXECUTION_SUMMARY.md](excel_to_code/EXECUTION_SUMMARY.md)** | 执行总结 |

**快速命令**:
```bash
cd excel_to_code
python main.py --input ../excel_parser/output/margin_call.json
```

---

## 🎯 按需求查找

### 需求: 我想理解项目结构

```
RM_Tools/
├── 📄 README.md                      # 项目总览
├── 📄 PROJECT_ARCHITECTURE.md        # 架构设计
├── 📄 ARCHITECTURE_COMPARISON.md     # 架构对比
├── 📄 QUICKSTART.md                  # 快速开始
├── 📄 REFACTORING_SUMMARY.md         # 重构总结
├── 📄 DOCUMENTATION_INDEX.md         # 本文档
│
├── 🔧 demo_workflow.sh               # 演示脚本
│
├── 📁 excel_parser/                  # 第一阶段
│   ├── README.md
│   ├── main.py
│   ├── requirements.txt
│   └── extractors/
│       └── excel_parser.py
│
└── 📁 excel_to_code/                 # 第二阶段
    ├── README.md
    ├── main.py
    ├── config.py
    ├── requirements.txt
    ├── ARCHITECTURE_INSIGHTS.md
    ├── PROJECT_SUMMARY.md
    ├── EXECUTION_SUMMARY.md
    ├── extractors/
    │   └── enhanced_extractor.py
    ├── formatters/
    │   └── llm_prompt_builder.py
    └── generators/
        └── code_generator.py
```

### 需求: 我想批量处理文件

**文档**: [QUICKSTART.md - 场景 3](QUICKSTART.md#场景-3-批量提取--选择性生成)

**示例**:
```bash
cd excel_parser
for file in ../examples/*.xlsx; do
    python main.py --input "$file" --output "output/$(basename "$file" .xlsx).json"
done
```

### 需求: 我想配置 LLM API

**文档**: [excel_to_code/README.md - LLM 配置](excel_to_code/README.md)

**文件**: `excel_to_code/config.py`

```python
LLM_PROVIDER = "gemini"
GEMINI_API_KEY = "your-api-key"
```

### 需求: 我想理解三层 Agent 架构

**文档**: [excel_to_code/ARCHITECTURE_INSIGHTS.md](excel_to_code/ARCHITECTURE_INSIGHTS.md)

**核心概念**:
1. **TableAnalyzerAgent** - 分析表格类型
2. **DataExtractorAgent** - 语义标注
3. **InsightGeneratorAgent** - 生成洞察

### 需求: 我想查看示例输出

**位置**:
- `excel_parser/output/margin_call.json` - 第一阶段输出
- `excel_to_code/output/contexts/margin_call_enhanced.json` - 增强上下文
- `excel_to_code/output/prompts/margin_call_prompt.md` - LLM Prompt

---

## 🔍 按主题查找

### 主题: 架构设计

| 文档 | 重点 |
|------|------|
| [PROJECT_ARCHITECTURE.md](PROJECT_ARCHITECTURE.md) | 两阶段架构总览 |
| [ARCHITECTURE_COMPARISON.md](ARCHITECTURE_COMPARISON.md) | 旧 vs 新对比 |
| [excel_to_code/ARCHITECTURE_INSIGHTS.md](excel_to_code/ARCHITECTURE_INSIGHTS.md) | Agent 架构详解 |

### 主题: 使用教程

| 文档 | 重点 |
|------|------|
| [QUICKSTART.md](QUICKSTART.md) | 快速开始 + 常见场景 |
| [excel_parser/README.md](excel_parser/README.md) | 第一阶段使用 |
| [excel_to_code/README.md](excel_to_code/README.md) | 第二阶段使用 |

### 主题: 项目总结

| 文档 | 重点 |
|------|------|
| [REFACTORING_SUMMARY.md](REFACTORING_SUMMARY.md) | 重构完成总结 |
| [excel_to_code/PROJECT_SUMMARY.md](excel_to_code/PROJECT_SUMMARY.md) | 早期项目总结 |
| [excel_to_code/EXECUTION_SUMMARY.md](excel_to_code/EXECUTION_SUMMARY.md) | 执行总结 |

### 主题: 技术实现

| 文档 | 重点 |
|------|------|
| [excel_parser/extractors/excel_parser.py](excel_parser/extractors/excel_parser.py) | 提取器实现 |
| [excel_to_code/extractors/enhanced_extractor.py](excel_to_code/extractors/enhanced_extractor.py) | Agent 实现 |
| [excel_to_code/formatters/llm_prompt_builder.py](excel_to_code/formatters/llm_prompt_builder.py) | Prompt 构建 |

---

## 📊 文档关系图

```
                    ┌─────────────────┐
                    │   README.md     │ ← 项目入口
                    │  (项目总览)      │
                    └────────┬────────┘
                             │
                ┌────────────┼────────────┐
                │            │            │
                ▼            ▼            ▼
    ┌───────────────┐  ┌──────────┐  ┌────────────┐
    │ QUICKSTART.md │  │  架构文档 │  │  项目总结  │
    │  (快速开始)    │  │          │  │           │
    └───────┬───────┘  └────┬─────┘  └─────┬──────┘
            │               │              │
            │               │              │
            ▼               ▼              ▼
    ┌─────────────┐  ┌─────────────┐  ┌──────────────┐
    │ demo_       │  │ PROJECT_    │  │ REFACTORING_ │
    │ workflow.sh │  │ ARCHITEC-   │  │ SUMMARY.md   │
    └─────────────┘  │ TURE.md     │  └──────────────┘
                     │             │
                     │ ARCHITEC-   │
                     │ TURE_       │
                     │ COMPARISON  │
                     │ .md         │
                     └──────┬──────┘
                            │
                ┌───────────┴───────────┐
                │                       │
                ▼                       ▼
    ┌───────────────────┐   ┌───────────────────┐
    │  excel_parser/    │   │  excel_to_code/   │
    │  README.md        │   │  README.md        │
    │                   │   │                   │
    │  (第一阶段文档)    │   │  (第二阶段文档)    │
    └───────────────────┘   └─────────┬─────────┘
                                      │
                            ┌─────────┴─────────┐
                            │                   │
                            ▼                   ▼
                    ┌───────────────┐   ┌──────────────┐
                    │ ARCHITECTURE_ │   │ PROJECT_     │
                    │ INSIGHTS.md   │   │ SUMMARY.md   │
                    └───────────────┘   └──────────────┘
```

---

## 🎓 学习路径

### 初级（入门）

1. **[README.md](README.md)** - 了解项目概况
2. **[QUICKSTART.md](QUICKSTART.md)** - 运行第一个示例
3. **[demo_workflow.sh](demo_workflow.sh)** - 体验完整流程

**预计时间**: 15-30 分钟

### 中级（深入）

1. **[PROJECT_ARCHITECTURE.md](PROJECT_ARCHITECTURE.md)** - 理解架构设计
2. **[excel_parser/README.md](excel_parser/README.md)** - 掌握第一阶段
3. **[excel_to_code/README.md](excel_to_code/README.md)** - 掌握第二阶段

**预计时间**: 1-2 小时

### 高级（精通）

1. **[ARCHITECTURE_COMPARISON.md](ARCHITECTURE_COMPARISON.md)** - 理解设计理念
2. **[excel_to_code/ARCHITECTURE_INSIGHTS.md](excel_to_code/ARCHITECTURE_INSIGHTS.md)** - 深入 Agent 架构
3. **源代码阅读** - 理解实现细节

**预计时间**: 3-5 小时

---

## 🛠️ 开发者文档

### 代码结构

| 文件 | 行数 | 描述 |
|------|------|------|
| `excel_parser/extractors/excel_parser.py` | 583 | 核心提取器 |
| `excel_to_code/extractors/enhanced_extractor.py` | ~400 | 三层 Agent |
| `excel_to_code/formatters/llm_prompt_builder.py` | ~300 | Prompt 构建 |
| `excel_to_code/generators/code_generator.py` | ~200 | LLM 调用 |

### API 文档

**第一阶段 API**:
```python
from excel_parser.extractors.excel_parser import ExcelContextExtractor

extractor = ExcelContextExtractor("file.xlsx")
context = extractor.extract_all()
extractor.save_context("output.json")
```

**第二阶段 API**:
```python
from excel_to_code.extractors.enhanced_extractor import EnhancedContextAnalyzer

analyzer = EnhancedContextAnalyzer(context)
enhanced = analyzer.analyze_all()
```

---

## 🤝 贡献指南

### 报告问题

1. 查看 [QUICKSTART.md - 常见问题](QUICKSTART.md#常见问题)
2. 搜索现有 Issue
3. 创建新 Issue（附上详细信息）

### 提交代码

1. 阅读 [PROJECT_ARCHITECTURE.md](PROJECT_ARCHITECTURE.md) 理解架构
2. Fork 项目
3. 创建特性分支
4. 提交 Pull Request

---

## 📞 需要帮助？

### 常见问题

**Q: 我该从哪个文档开始？**

A: 
- 新用户 → [QUICKSTART.md](QUICKSTART.md)
- 了解架构 → [PROJECT_ARCHITECTURE.md](PROJECT_ARCHITECTURE.md)
- 深入学习 → [ARCHITECTURE_COMPARISON.md](ARCHITECTURE_COMPARISON.md)

**Q: 如何运行示例？**

A: 
```bash
./demo_workflow.sh "Margin Call.xlsm"
```

**Q: 如何配置 LLM API？**

A: 编辑 `excel_to_code/config.py`，添加 API key

**Q: 能否只用第一阶段？**

A: 完全可以！第一阶段输出的 JSON 本身就很有价值

### 联系方式

- 提交 Issue
- 查看文档
- 阅读源代码

---

## 📝 更新日志

| 日期 | 版本 | 更新内容 |
|------|------|----------|
| 2024 | 2.0 | 两阶段架构重构完成 |
| 2024 | 1.0 | 初始版本（单一项目） |

---

## ⭐ 推荐阅读顺序

### 快速上手路线

```
README.md
    ↓
QUICKSTART.md
    ↓
demo_workflow.sh (运行)
    ↓
PROJECT_ARCHITECTURE.md
```

### 深入学习路线

```
PROJECT_ARCHITECTURE.md
    ↓
ARCHITECTURE_COMPARISON.md
    ↓
excel_parser/README.md
    ↓
excel_to_code/README.md
    ↓
excel_to_code/ARCHITECTURE_INSIGHTS.md
    ↓
源代码阅读
```

---

**祝学习愉快！** 🚀

如有疑问，请查看相应文档或提交 Issue。
