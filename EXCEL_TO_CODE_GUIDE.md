# Excel to Python Code - 完整工作流

从 Excel 文件（.xlsx, .xlsm）到 Python 代码的完整自动化流程。

## 🎯 项目愿景

**将金融机构的 Excel 报表智能转换为可维护的 Python 代码**

## 🏗️ 两阶段架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        Excel 文件                                │
│                   (.xlsx, .xlsm, .xls)                           │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │
        ┌────────────────▼────────────────┐
        │     第一阶段: excel_parser      │
        │     机械化提取 + 高确定性        │
        └────────────────┬────────────────┘
                         │
                         │ JSON (含优化格式)
                         │ • formulas_by_column ⭐
                         │ • compact_view ⭐
                         │ • tables_by_row
                         │ • vba_code
                         │ • 原格式（参考）
                         │
        ┌────────────────▼────────────────┐
        │     第二阶段: excel_to_code     │
        │     智能语义化 + LLM 驱动       │
        └────────────────┬────────────────┘
                         │
                         │ Prompt.md
                         │ (优化的 LLM Prompt)
                         │
        ┌────────────────▼────────────────┐
        │         LLM (Gemini/Claude)     │
        │         代码生成                 │
        └────────────────┬────────────────┘
                         │
                         ▼
                   Python 代码
                   (.py + 测试)
```

## 📦 第一阶段：excel_parser

**定位**: 纯技术的结构化提取器

### 特点
- ✅ 无 AI 依赖
- ✅ 高确定性、快速可靠
- ✅ 完整的技术信息提取
- ✅ 支持 VBA 代码提取

### 核心功能
1. **基础提取**: 单元格值、公式、格式
2. **依赖分析**: 计算图、拓扑排序
3. **VBA 提取**: 完整的宏代码（使用 oletools）
4. **优化格式**: 
   - `formulas_by_column`: 按列组织公式（减少 23.7% token）
   - `compact_view`: 紧凑预览
   - `tables_by_row`: 快速转 DataFrame

### 快速开始

```bash
cd excel_parser

# 简单示例
python examples/demo_simple.py

# 完整演示（8个功能）
python examples/demo_complete.py

# 命令行使用
python main.py --input your_file.xlsx --output output/result.json
```

### 输出
- `result.json` - 完整的结构化数据
- `*.bas` - VBA 模块文件
- 可选导出：CSV, Markdown

📖 [详细文档](excel_parser/README.md) | [格式指南](excel_parser/FORMAT_GUIDE.md)

---

## 🤖 第二阶段：excel_to_code

**定位**: 智能语义化 Prompt 生成器

### 特点
- ✅ 以优化格式为主要输入
- ✅ 三层数据结构（primary/auxiliary/reference）
- ✅ 自动分析公式模式
- ✅ 生成高质量 LLM Prompt

### 核心功能
1. **上下文重组**: 将第一阶段输出重组为三层结构
2. **Prompt 生成**: 针对 LLM 优化的提示词
3. **模式识别**: 自动识别重复公式（循环逻辑）
4. **焦点模式**: full/formulas/data/vba

### 快速开始

```bash
cd excel_to_code

# 基本使用（输入第一阶段的 JSON）
python main.py --input ../excel_parser/output/result.json

# 指定焦点模式
python main.py --input input.json --focus formulas
```

### 输出
- `*_reorganized.json` - 重组后的上下文
- `*_prompt.md` - LLM Prompt（可直接复制给 AI）

### 下一步
1. 查看生成的 Prompt
2. 复制到 [Gemini](https://gemini.google.com/) / [Claude](https://claude.ai/) / [ChatGPT](https://chat.openai.com/)
3. 获得 Python 代码

📖 [详细文档](excel_to_code/README.md) | [重构总结](excel_to_code/REFACTORING_SUMMARY.md) | [快速开始](excel_to_code/QUICKSTART.md)

---

## 🚀 完整工作流示例

### 步骤 1: 提取 Excel 结构

```bash
cd excel_parser
python main.py --input "../Margin Call.xlsm" --output output/margin_call.json
```

**输出**:
```
✅ 提取完成
✅ 上下文已保存: output/margin_call.json
   ✓ VBA 模块已保存: Margin Call_模块1.bas
   ✓ VBA 模块已保存: Margin Call_ThisWorkbook.cls.bas
   ✓ VBA 模块已保存: Margin Call_Sheet1.cls.bas
```

### 步骤 2: 生成 LLM Prompt

```bash
cd ../excel_to_code
python main.py --input ../excel_parser/output/margin_call.json
```

**输出**:
```
📊 数据统计:
   • 总单元格: 928
   • 总公式数: 13
   • 公式密度: 1.40%

✅ 智能分析完成!
📁 输出文件:
  - 重组上下文: output/contexts/margin_call_reorganized.json
  - LLM Prompt: output/prompts/margin_call_prompt.md
```

### 步骤 3: 生成 Python 代码

```bash
# 查看 Prompt
cat output/prompts/margin_call_prompt.md

# 复制内容到 LLM，或使用 API（未来功能）
# python main.py --input input.json --generate
```

---

## 📊 性能数据

### Margin Call.xlsm 示例

| 指标 | 数值 |
|------|------|
| Excel 文件大小 | 19.91 KB |
| 工作表数 | 1 |
| 单元格数 | 928 |
| 公式数 | 13 |
| VBA 模块 | 3 个（122 行） |
| **第一阶段输出** | |
| JSON 大小 | 45 KB |
| 提取时间 | < 1 秒 |
| **第二阶段输出** | |
| Prompt 长度 | 4,541 字符 |
| Prompt 行数 | 232 行 |
| Token 节省 | 23.7% |

---

## 🎨 设计亮点

### 1. 两阶段分离

| 阶段 | 职责 | 技术 | 优势 |
|------|------|------|------|
| **第一阶段** | 机械提取 | openpyxl, oletools | 高确定性、无 AI 成本 |
| **第二阶段** | 语义分析 | LLM Prompt | 高质量代码生成 |

**好处**:
- 第一阶段可独立使用（数据分析、格式转换）
- 第二阶段可重复优化 Prompt（无需重新提取）
- 降低 LLM token 消耗

### 2. 优化的数据格式

**问题**: 原始单元格格式导致：
- Token 消耗过大
- 难以识别模式
- 表头信息丢失

**解决**: 新格式
- `formulas_by_column`: 按列组织，有公式保存公式，无公式保存原值
- `compact_view`: 极致压缩的预览
- 三层结构: primary（主要）/ auxiliary（辅助）/ reference（参考）

**效果**: 减少 23.7% token 消耗

### 3. 渐进式文档

```
README.md          → 快速了解项目
    ↓
QUICKSTART.md      → 5分钟上手
    ↓
demo_simple.py     → 运行简单示例
    ↓
demo_complete.py   → 完整功能演示
    ↓
FORMAT_GUIDE.md    → 深入理解格式
```

---

## 📚 文档导航

### 第一阶段（excel_parser）
- [README.md](excel_parser/README.md) - 完整文档
- [FORMAT_GUIDE.md](excel_parser/FORMAT_GUIDE.md) - 格式详解
- [demo_simple.py](excel_parser/examples/demo_simple.py) - 简单示例
- [demo_complete.py](excel_parser/examples/demo_complete.py) - 完整演示

### 第二阶段（excel_to_code）
- [README.md](excel_to_code/README.md) - 完整文档
- [QUICKSTART.md](excel_to_code/QUICKSTART.md) - 快速开始
- [REFACTORING_SUMMARY.md](excel_to_code/REFACTORING_SUMMARY.md) - 重构总结

### 架构文档
- [PROJECT_ARCHITECTURE.md](PROJECT_ARCHITECTURE.md) - 整体架构
- [ARCHITECTURE_COMPARISON.md](ARCHITECTURE_COMPARISON.md) - 架构对比

---

## 💡 最佳实践

### 1. 文件组织

```
your_project/
├── excel_files/
│   └── your_model.xlsm
├── extracted_json/          # 第一阶段输出
│   ├── your_model.json
│   └── your_model_*.bas
├── prompts/                 # 第二阶段输出
│   └── your_model_prompt.md
└── generated_code/          # LLM 生成
    ├── your_model.py
    └── test_your_model.py
```

### 2. 批量处理

```bash
# 第一阶段：批量提取
cd excel_parser
for file in ../excel_files/*.xlsx; do
    basename=$(basename "$file" .xlsx)
    python main.py --input "$file" --output "extracted_json/${basename}.json"
done

# 第二阶段：批量生成 Prompt
cd ../excel_to_code
for json in ../extracted_json/*.json; do
    python main.py --input "$json"
done
```

### 3. 焦点模式选择

| 场景 | 推荐模式 | 说明 |
|------|----------|------|
| 完整转换 | `full` | 包含所有信息（默认） |
| 只关注计算逻辑 | `formulas` | 专注公式，跳过数据和 VBA |
| 只关注数据处理 | `data` | 专注数据表格 |
| 只转换 VBA | `vba` | 专注 VBA 逻辑 |

---

## 🔧 依赖安装

### 第一阶段

```bash
cd excel_parser
pip install -r requirements.txt
```

**主要依赖**:
- `openpyxl >= 3.1.0` - Excel 解析
- `oletools >= 0.60` - VBA 提取
- `pandas` - 数据处理

### 第二阶段

```bash
cd excel_to_code
# 无额外依赖（纯 Python）
```

---

## 🎯 适用场景

### ✅ 适合

1. **金融建模**: 期权定价、风险计算、VaR 模型
2. **数据报表**: 复杂的 Excel 报表自动化
3. **业务逻辑迁移**: 从 Excel 迁移到 Python
4. **遗留系统**: 理解和重构老旧 Excel 工具
5. **VBA 转 Python**: 将 VBA 宏转为 Python 脚本

### ❌ 不适合

1. 简单的数据读取（直接用 pandas 即可）
2. 纯数据表格（没有公式和逻辑）
3. 实时交互式工具（Excel 更合适）

---

## 🚧 未来计划

### 短期
- [ ] LLM API 集成（Gemini, Anthropic, OpenAI）
- [ ] `--generate` 自动生成代码
- [ ] 代码验证和测试生成

### 中期
- [ ] Web UI（上传 Excel → 下载 Python）
- [ ] 多 Agent 协作（结构分析、数据提取、洞察生成）
- [ ] 支持更多格式（.xls, Google Sheets）

### 长期
- [ ] Excel 模式库（常见金融模型模板）
- [ ] 自动识别业务类型
- [ ] 完整项目生成（含 CI/CD）

---

## 🤝 贡献

欢迎提交：
- Bug 报告
- 功能建议
- 文档改进
- 代码优化

---

## 📄 许可证

MIT License

---

## 🙏 致谢

感谢两阶段架构设计：
- 第一阶段：机械化、高确定性
- 第二阶段：智能化、LLM 驱动

让每个阶段专注于自己擅长的事情，最大化整体效果！

---

**开始使用**: 查看 [excel_parser/README.md](excel_parser/README.md) 或运行 `excel_parser/examples/demo_simple.py` 🚀
