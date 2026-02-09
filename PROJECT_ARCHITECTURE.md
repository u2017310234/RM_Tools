# Excel 智能转换系统 - 项目架构

## 🏗️ 两阶段架构

```
┌─────────────────────────────────────────────────────────────┐
│                      Excel 文件                              │
│                  (Margin Call.xlsm)                          │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  第一阶段: excel_parser (机械化提取)                          │
│                                                              │
│  特点:                                                       │
│  • 无 AI 依赖                                                │
│  • 高确定性、快速可靠                                         │
│  • 纯技术提取                                                │
│                                                              │
│  输入: Excel 文件 (.xlsx / .xlsm)                            │
│  输出: 结构化 JSON                                           │
│                                                              │
│  提取内容:                                                   │
│  ✓ 元数据                                                    │
│  ✓ 工作簿结构                                                │
│  ✓ 单元格值与类型                                            │
│  ✓ 公式（原始 + 依赖）                                       │
│  ✓ 依赖关系图                                                │
│  ✓ 计算顺序                                                  │
│  ✓ 命名范围                                                  │
│  ✓ VBA 检测                                                  │
│  ✓ 数据验证                                                  │
│  ✓ 条件格式                                                  │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            │ 结构化 JSON
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  第二阶段: excel_to_code (AI 智能语义化)                      │
│                                                              │
│  特点:                                                       │
│  • 三层 Agent 架构                                           │
│  • LLM 智能理解                                              │
│  • 业务逻辑推测                                              │
│                                                              │
│  输入: 第一阶段的 JSON                                       │
│  输出: Python 代码                                           │
│                                                              │
│  处理流程:                                                   │
│  ┌────────────────────────────────────────────────┐         │
│  │ Agent 1: TableAnalyzerAgent                    │         │
│  │  • 分析表格类型（期权定价/风险计算/报表）       │         │
│  │  • 识别区域布局（输入/计算/输出）              │         │
│  │  • 分析数据流向                                │         │
│  └────────────────┬───────────────────────────────┘         │
│                   │                                          │
│                   ▼                                          │
│  ┌────────────────────────────────────────────────┐         │
│  │ Agent 2: DataExtractorAgent                    │         │
│  │  • 语义标注（公式 → 业务含义）                 │         │
│  │  • 实体提取（识别业务对象）                    │         │
│  │  • 关系建模（实体关系图）                      │         │
│  │  • 参数推测（I24 → spot_price）               │         │
│  └────────────────┬───────────────────────────────┘         │
│                   │                                          │
│                   ▼                                          │
│  ┌────────────────────────────────────────────────┐         │
│  │ Agent 3: InsightGeneratorAgent                 │         │
│  │  • 自然语言描述（业务逻辑说明）                │         │
│  │  • 数据洞察（关键发现）                        │         │
│  │  • 优化建议（向量化/缓存）                     │         │
│  └────────────────┬───────────────────────────────┘         │
│                   │                                          │
│                   ▼                                          │
│  ┌────────────────────────────────────────────────┐         │
│  │ LLM Prompt Builder                             │         │
│  │  • 整合所有分析结果                            │         │
│  │  • 生成优化的 Prompt                           │         │
│  └────────────────┬───────────────────────────────┘         │
│                   │                                          │
│                   ▼                                          │
│  ┌────────────────────────────────────────────────┐         │
│  │ Code Generator (LLM)                           │         │
│  │  • Gemini / Claude / ChatGPT                   │         │
│  │  • 生成 Python 类                              │         │
│  │  • 生成单元测试                                │         │
│  │  • 生成文档                                    │         │
│  └────────────────┬───────────────────────────────┘         │
│                   │                                          │
└───────────────────┼──────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│                   生产级 Python 代码                          │
│                                                              │
│  • 清晰的类结构                                              │
│  • 有意义的变量名                                            │
│  • 完整的文档字符串                                          │
│  • 单元测试                                                  │
│  • 向量化优化                                                │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 项目结构

```
RM_Tools/
├── excel_parser/              # 第一阶段
│   ├── extractors/
│   │   └── excel_parser.py   # 核心提取器
│   ├── output/                # JSON 输出
│   ├── main.py                # 命令行入口
│   ├── requirements.txt       # 依赖（无 AI）
│   └── README.md
│
└── excel_to_code/             # 第二阶段
    ├── extractors/
    │   └── enhanced_extractor.py  # 三层 Agent
    ├── formatters/
    │   └── llm_prompt_builder.py  # Prompt 构建
    ├── generators/
    │   └── code_generator.py      # LLM 调用
    ├── validators/
    │   └── result_validator.py    # 验证器
    ├── output/
    │   ├── contexts/          # 增强上下文
    │   ├── prompts/           # 生成的 Prompt
    │   └── generated_code/    # Python 代码
    ├── main.py
    ├── requirements.txt       # 依赖（含 LLM）
    └── README.md
```

---

## 🚀 完整工作流

### 步骤 1: 机械化提取

```bash
cd excel_parser
python main.py --input ../Margin_Call.xlsm --output output/margin_call.json
```

**输出**: `output/margin_call.json` (结构化数据)

### 步骤 2: 智能分析 + 代码生成

```bash
cd ../excel_to_code
python main.py --input ../excel_parser/output/margin_call.json --output generated_code/margin_call.py --llm gemini
```

**输出**: `generated_code/margin_call.py` (Python 代码)

### 或者：手动模式

```bash
# 第一阶段
cd excel_parser
python main.py --input ../Margin_Call.xlsm --output output/margin_call.json

# 第二阶段（不自动调用 LLM）
cd ../excel_to_code
python main.py --input ../excel_parser/output/margin_call.json

# 查看生成的 Prompt
cat output/prompts/margin_call_prompt.md

# 手动复制到 LLM，获取代码
```

---

## 🎯 设计原则

### 第一阶段（excel_parser）

| 原则 | 说明 |
|------|------|
| **确定性** | 相同输入 → 相同输出 |
| **独立性** | 无外部 API 依赖 |
| **完整性** | 提取所有结构化信息 |
| **高效性** | 快速、低内存占用 |

### 第二阶段（excel_to_code）

| 原则 | 说明 |
|------|------|
| **智能性** | AI 理解业务逻辑 |
| **灵活性** | 支持多种 LLM |
| **模块化** | Agent 职责分离 |
| **可验证** | 输出可测试 |

---

## 📊 两阶段对比

| 维度 | 第一阶段 | 第二阶段 |
|------|---------|---------|
| **输入** | Excel 文件 | JSON 数据 |
| **输出** | JSON | Python 代码 |
| **方法** | 纯算法 | AI + 算法 |
| **依赖** | openpyxl | LLM API |
| **速度** | 快（秒级） | 慢（分钟级） |
| **确定性** | 高 | 中 |
| **智能性** | 无 | 高 |
| **成本** | 免费 | LLM 费用 |

---

## 💡 为什么要拆分？

### 1. **职责分离**
- 第一阶段：机械提取（不需要理解业务）
- 第二阶段：智能理解（需要 AI）

### 2. **独立可测**
- 第一阶段输出稳定，可单独测试
- 第二阶段可以多次实验，不影响第一阶段

### 3. **灵活组合**
- 一次提取，多次生成
- 可以用不同的 LLM 生成不同风格的代码

### 4. **成本优化**
- 第一阶段免费，可以批量处理
- 第二阶段按需调用 LLM

### 5. **清晰的边界**
- 技术 vs 业务
- 确定 vs 随机
- 免费 vs 付费

---

## 🎓 使用场景

### 场景 1: 快速分析（只用第一阶段）

```bash
cd excel_parser
python main.py --input report.xlsx --output output/report.json
# 分析 JSON，人工判断
```

### 场景 2: 完整转换（两阶段）

```bash
# 第一阶段
cd excel_parser
python main.py --input model.xlsm --output output/model.json

# 第二阶段
cd ../excel_to_code
python main.py --input ../excel_parser/output/model.json --output generated.py --llm gemini
```

### 场景 3: 批量提取 + 人工生成

```bash
# 批量提取（第一阶段）
for file in *.xlsx; do
    python excel_parser/main.py --input "$file" --output "excel_parser/output/${file%.xlsx}.json"
done

# 人工选择重要的，用第二阶段生成代码
python excel_to_code/main.py --input excel_parser/output/important.json --llm claude
```

---

## 📈 未来扩展

### 第一阶段可扩展方向

- [ ] 支持更多 Excel 特性（数据透视表、图表）
- [ ] 性能优化（大文件处理）
- [ ] 并行提取（多工作表）
- [ ] 增量更新（只提取变更）

### 第二阶段可扩展方向

- [ ] 更多 Agent（性能优化、安全检查）
- [ ] 领域知识库（金融模型库）
- [ ] 多语言支持（Java、R）
- [ ] 交互式调试

---

## ✅ 总结

**两阶段架构的核心价值**：

1. **清晰的职责边界** - 技术提取 vs 智能理解
2. **独立可测试** - 每个阶段都可以单独验证
3. **灵活性** - 可以只用第一阶段，或者两阶段联合
4. **成本优化** - 免费的技术提取 + 按需的 AI 生成
5. **易于维护** - 两个独立的项目，互不干扰

**适用场景**：

- ✅ 需要分析大量 Excel 文件 → 只用第一阶段
- ✅ 需要生成高质量代码 → 两阶段联合
- ✅ 需要实验不同 LLM → 复用第一阶段输出
- ✅ 需要人工审核 → 第一阶段输出可读性强
