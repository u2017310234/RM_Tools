# 🚀 快速开始 - Excel 智能转换系统

## 📋 前置要求

```bash
# 1. Python 3.8+
python --version

# 2. 安装依赖（第一阶段 - excel_parser）
cd excel_parser
pip install -r requirements.txt

# 3. 安装依赖（第二阶段 - excel_to_code，如需 LLM）
cd ../excel_to_code
pip install -r requirements.txt
```

---

## 🎯 使用场景

### 场景 1: 只提取结构化信息（不需要 AI）

**适用于**: 快速分析、批量处理、人工审核

```bash
cd excel_parser
python main.py --input ../Margin_Call.xlsm --output output/margin_call.json
```

**输出**: `output/margin_call.json` - 包含完整的结构化数据

---

### 场景 2: 完整转换（提取 + AI 生成代码）

**步骤 1: 机械化提取**

```bash
cd excel_parser
python main.py --input ../Margin_Call.xlsm --output output/margin_call.json
```

**步骤 2: AI 智能分析**

```bash
cd ../excel_to_code
python main.py --input ../excel_parser/output/margin_call.json
```

**输出**:
- `output/contexts/margin_call_enhanced.json` - 增强的语义上下文
- `output/prompts/margin_call_prompt.md` - 优化的 LLM Prompt

**步骤 3: 生成代码（手动或自动）**

```bash
# 方式 1: 手动（推荐）
# 复制 output/prompts/margin_call_prompt.md 的内容到 Gemini/Claude/ChatGPT

# 方式 2: 自动（需要配置 API key）
python main.py --input ../excel_parser/output/margin_call.json --generate --llm gemini
```

---

### 场景 3: 批量提取 + 选择性生成

**批量提取**（第一阶段，免费且快速）

```bash
cd excel_parser

# 处理多个文件
for file in ../examples/*.xlsx; do
    filename=$(basename "$file" .xlsx)
    python main.py --input "$file" --output "output/${filename}.json"
done
```

**选择性生成**（第二阶段，按需调用 AI）

```bash
cd ../excel_to_code

# 只对重要的文件进行 AI 分析
python main.py --input ../excel_parser/output/important_report.json --generate
```

---

## 🧪 测试示例

### 使用项目自带的 Margin Call.xlsm

```bash
# 完整工作流
cd /workspaces/RM_Tools

# 第一阶段
cd excel_parser
python main.py --input ../Margin\ Call.xlsm --output output/margin_call.json

# 第二阶段
cd ../excel_to_code
python main.py --input ../excel_parser/output/margin_call.json
```

**预期输出**:

```
第一阶段输出:
  ✓ excel_parser/output/margin_call.json (17.2 KB)

第二阶段输出:
  ✓ excel_to_code/output/contexts/margin_call_enhanced.json (25.4 KB)
  ✓ excel_to_code/output/prompts/margin_call_prompt.md (4.3 KB)
```

---

## 📖 详细说明

### 第一阶段: excel_parser

**功能**: 纯技术提取，无 AI 依赖

| 提取内容 | 说明 |
|---------|------|
| 元数据 | 文件名、大小、修改时间 |
| 工作簿结构 | 工作表列表、活动表 |
| 单元格数据 | 值、类型、格式 |
| 公式 | 原始公式 + 依赖分析 |
| 依赖图 | 拓扑排序、关键路径 |
| 命名范围 | 名称、引用、作用域 |
| VBA 检测 | 是否包含宏 |
| 数据验证 | 验证规则、下拉列表 |
| 条件格式 | 格式规则 |

**命令行选项**:

```bash
python excel_parser/main.py --help

选项:
  --input, -i    Excel 输入文件（必需）
  --output, -o   JSON 输出路径（可选，默认 output/<filename>.json）
  --verbose, -v  详细模式
```

---

### 第二阶段: excel_to_code

**功能**: 三层 Agent 智能分析

| Agent | 职责 |
|-------|------|
| TableAnalyzerAgent | 识别表格类型（期权定价/风险计算/报表） |
| DataExtractorAgent | 语义标注（公式 → 业务含义） |
| InsightGeneratorAgent | 生成自然语言描述 + 优化建议 |

**命令行选项**:

```bash
python excel_to_code/main.py --help

选项:
  --input, -i     JSON 输入文件（必需，来自第一阶段）
  --output, -o    Python 输出路径（可选）
  --generate, -g  自动调用 LLM 生成代码（需要 API key）
  --llm           LLM 提供商（gemini/anthropic/openai/local）
  --focus         转换焦点（full/formulas/vba/optimization）
```

---

## 🔧 配置 LLM API（可选）

如果需要自动生成代码，编辑 `excel_to_code/config.py`:

```python
# 选择 LLM 提供商
LLM_PROVIDER = "gemini"  # gemini, anthropic, openai, local

# API Keys
GEMINI_API_KEY = "your-api-key-here"
ANTHROPIC_API_KEY = "your-api-key-here"
OPENAI_API_KEY = "your-api-key-here"

# 模型选择
GEMINI_MODEL = "gemini-2.0-flash-exp"
CLAUDE_MODEL = "claude-3-5-sonnet-20241022"
OPENAI_MODEL = "gpt-4-turbo"
```

---

## 💡 常见问题

### Q1: 第一阶段提取需要多长时间？

**A**: 非常快，通常 1-5 秒（即使对于复杂的 Excel 文件）

```bash
# 示例：Margin Call.xlsm（13 公式，1 工作表）
real    0m2.341s
```

### Q2: 第二阶段需要多长时间？

**A**: 取决于是否调用 LLM

- 只生成 Prompt: 5-10 秒
- 调用 LLM 生成代码: 30-60 秒（取决于 LLM 提供商）

### Q3: 能否跳过第二阶段？

**A**: 可以！第一阶段的 JSON 本身就很有价值：

- 用于文档化（理解 Excel 结构）
- 用于审计（检查公式依赖）
- 用于数据迁移（导出到数据库）
- 用于人工分析（不需要 AI）

### Q4: 能否批量处理？

**A**: 可以！第一阶段支持批量：

```bash
cd excel_parser

# Linux/Mac
for file in ../examples/*.xlsx; do
    python main.py --input "$file" --output "output/$(basename "$file" .xlsx).json"
done

# Windows (PowerShell)
Get-ChildItem ..\examples\*.xlsx | ForEach-Object {
    python main.py --input $_.FullName --output "output\$($_.BaseName).json"
}
```

### Q5: 第二阶段的 Prompt 能用在其他 LLM 吗？

**A**: 完全可以！生成的 Prompt 是通用的，可以复制到任何 LLM：

- Gemini (Google)
- Claude (Anthropic)
- ChatGPT (OpenAI)
- 本地部署的 LLaMA、Qwen 等

---

## 📚 更多资源

- **项目架构**: [PROJECT_ARCHITECTURE.md](PROJECT_ARCHITECTURE.md)
- **第一阶段**: [excel_parser/README.md](excel_parser/README.md)
- **第二阶段**: [excel_to_code/README.md](excel_to_code/README.md)
- **架构洞察**: [excel_to_code/ARCHITECTURE_INSIGHTS.md](excel_to_code/ARCHITECTURE_INSIGHTS.md)

---

## 🎉 完整示例输出

### Margin Call.xlsm 的提取结果

**第一阶段 JSON**（部分）:

```json
{
  "metadata": {
    "filename": "Margin Call.xlsm",
    "sheets": ["MarginCall"],
    "total_cells": 58,
    "formula_cells": 13
  },
  "formulas": [
    {
      "address": "E24",
      "formula": "=I24*EXP((H24-0.5*J24^2)*K24+J24*L24*SQRT(K24))",
      "dependencies": ["I24", "H24", "J24", "K24", "L24"]
    }
  ]
}
```

**第二阶段 Prompt**（部分）:

```markdown
## 业务理解

这是一个 **期权定价模型（Black-Scholes）**

### 核心逻辑

1. **输入参数**:
   - spot_price (I24): 标的资产现价
   - risk_free_rate (H24): 无风险利率
   - volatility (J24): 波动率
   - time_to_maturity (K24): 到期时间
   
2. **计算公式**:
   - 蒙特卡洛模拟路径生成
   - S(T) = S(0) * exp((r - 0.5σ²)T + σZ√T)

### 建议的 Python 实现

class BlackScholesSimulator:
    def __init__(self, spot_price, risk_free_rate, volatility, time_to_maturity):
        ...
```

---

## 🚦 下一步

1. ✅ **运行测试**: 使用 `Margin Call.xlsm` 验证工作流
2. ✅ **阅读架构**: 查看 `PROJECT_ARCHITECTURE.md`
3. ✅ **配置 LLM**: 如需自动生成，编辑 `config.py`
4. ✅ **处理自己的文件**: 替换为你的 Excel 文件

祝使用愉快！🎉
