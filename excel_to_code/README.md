# Excel to Code - 第二階段# Excel to Code - 第二阶段：AI 智能语义化



將 `excel_parser` 生成的 JSON 轉換為 Python 代碼的 LLM Prompt。## 🎯 项目定位



## 特點**AI 驱动的代码生成系统（基于第一阶段的结构化 JSON）**



✨ **優化的 Prompt 生成器**- ✅ 三层 Agent 架构

- 以 `formulas_by_column` 為主要輸入（按列組織公式）- ✅ LLM 智能理解业务逻辑

- 使用 `compact_view` 提供快速概覽- ✅ 生成生产级 Python 代码

- 三層數據結構：primary（主要）/ auxiliary（輔助）/ reference（參考）- ✅ 自动测试与验证

- 自動提取公式模式和重複邏輯

## 🏗️ 核心理念

🧠 **智能上下文重組**

- 自動重組第一階段的 JSON 輸出**从结构化数据到业务代码的智能转换**

- 優先展示最重要的信息

- 減少 token 消耗（約 23.7%）1. **输入** - excel_parser 的结构化 JSON

2. **Agent 分析** - 三层智能分析（结构→语义→洞察）

📝 **靈活的焦點模式**3. **LLM 生成** - 优雅的 Python 代码

- `full`: 完整轉換（默認）4. **验证** - 确保结果一致

- `formulas`: 只關注公式邏輯

- `data`: 只關注數據處理## 📁 專案結構

- `vba`: 只關注 VBA 邏輯

```

## 架構excel_to_code/

├── extractors/          # 上下文提取器（不依賴 LLM）

```│   ├── cell_extractor.py         # 儲存格值與類型

第一階段（excel_parser）               第二階段（excel_to_code）│   ├── formula_extractor.py      # 公式與依賴關係

├─ 機械提取                         ├─ 智能重組│   ├── dependency_analyzer.py    # 依賴圖與計算順序

│  ├─ cell_values                   │  ├─ primary/│   ├── vba_extractor.py          # VBA 代碼分析

│  ├─ cell_formulas                 │  │  ├─ formulas_by_column ⭐│   ├── pattern_detector.py       # 重複模式與循環識別

│  ├─ vba_code                      │  │  └─ compact_view ⭐│   ├── semantic_analyzer.py      # 語義與業務邏輯分析

│  ├─ tables_by_row                 │  ├─ auxiliary/│   └── context_extractor.py      # 主提取器（整合所有）

│  └─ formulas_by_column ⭐         │  │  ├─ tables_by_row│

│                                    │  │  ├─ vba_code├── formatters/          # 上下文格式化器

└─ 輸出 JSON                         │  │  └─ named_ranges│   ├── llm_prompt_builder.py    # 為 LLM 構建 prompt

                                     │  └─ reference/│   ├── markdown_formatter.py    # Markdown 文檔生成

                                     │     └─ (原格式，僅在需要時查詢)│   └── context_optimizer.py     # 優化上下文大小

                                     ││

                                     ├─ Prompt 生成├── generators/          # 代碼生成器

                                     │  ├─ 角色定義│   ├── llm_client.py            # LLM API 客戶端

                                     │  ├─ Excel 概覽（compact_view）│   ├── code_generator.py        # Python 代碼生成

                                     │  ├─ 公式邏輯（formulas_by_column）│   └── test_generator.py        # 單元測試生成

                                     │  ├─ 公式模式分析│

                                     │  ├─ 數據樣本├── validators/          # 驗證器

                                     │  ├─ VBA 描述│   ├── result_validator.py      # 結果一致性驗證

                                     │  └─ 輸出要求│   └── code_quality.py          # 代碼品質檢查

                                     ││

                                     └─ 輸出 Prompt.md├── output/              # 輸出目錄

```│   ├── contexts/        # 提取的上下文

│   ├── prompts/         # 生成的 prompts

## 使用方法│   ├── generated_code/  # 生成的代碼

│   └── reports/         # 驗證報告

### 基本用法│

├── examples/            # 示例與演示

```bash│   └── convert_margin_call.py

# 1. 第一階段：機械提取│

cd excel_parser├── config.py            # 配置文件

python main.py --input your_file.xlsx --output output/your_file.json├── main.py              # 主程序入口

└── requirements.txt     # 依賴清單

# 2. 第二階段：生成 Prompt```

cd ../excel_to_code

python main.py --input ../excel_parser/output/your_file.json## 🚀 快速開始

```

### 1. 安裝依賴

### 高級選項

```bash

```bashcd excel_to_code

# 指定焦點模式pip install -r requirements.txt

python main.py --input input.json --focus formulas```



# 指定輸出文件### 2. 配置 LLM API

python main.py --input input.json --output my_code.py

編輯 `config.py`：

# 未來：自動調用 LLM 生成代碼（需要配置 API key）

python main.py --input input.json --generate```python

```LLM_PROVIDER = "gemini"  # 或 "anthropic", "openai"

API_KEY = "your-api-key"

## 輸出文件```



運行後會在 `output/` 目錄下生成：### 3. 轉換 Excel 報表



``````bash

output/python main.py --input ../Margin_Call.xlsm --output output/margin_call.py

├── contexts/```

│   └── your_file_reorganized.json    # 重組後的上下文

└── prompts/或使用 Python API：

    └── your_file_prompt.md           # LLM Prompt（可直接複製給 AI）

``````python

from excel_to_code import ExcelToCodeConverter

## Prompt 結構

converter = ExcelToCodeConverter()

生成的 Prompt 包含以下部分：result = converter.convert("../Margin_Call.xlsm")



1. **角色定義**: 將 LLM 設定為金融工程師和 Python 專家# 查看生成的代碼

2. **任務描述**: 明確轉換目標和要求print(result.python_code)

3. **Excel 概覽**: 使用 `compact_view` 快速了解結構

4. **公式邏輯**: 使用 `formulas_by_column` 展示按列組織的公式# 驗證結果

5. **公式模式**: 自動識別重複模式（循環邏輯）result.validate()

6. **數據樣本**: 使用 `tables_by_row` 提供數據示例```

7. **VBA 代碼**: 如果存在，展示 VBA 邏輯

8. **輸出要求**: 指定生成代碼的結構和風格## 📊 工作流程



## 示例### Phase 1: 完整上下文提取（不依賴 LLM）



### Margin Call.xlsm提取以下信息：



```bash- ✅ 儲存格數值與類型

cd excel_parser- ✅ 儲存格公式（原始 + 結構化）

python main.py --input "../Margin Call.xlsm" --output output/margin_call.json- ✅ 儲存格依賴關係與計算順序

- ✅ VBA 代碼與調用關係

cd ../excel_to_code- ✅ 重複模式識別（循環結構）

python main.py --input ../excel_parser/output/margin_call.json- ✅ 命名範圍與變數語義

```- ✅ 表格結構與業務分區

- ✅ 外部數據源與連接

**輸出統計**:- ✅ 條件格式與驗證規則

- Prompt 長度: 4,541 字符- ✅ 元數據（作者、版本等）

- Prompt 行數: 232 行

- 包含: 13 個公式, 3 個 VBA 模塊### Phase 2: 智能格式化

- 重組後 JSON: 減少約 23.7% 大小

將提取的上下文整理成：

**生成的 Prompt** 會包含：

- 工作表概覽（58 行 x 16 列）- 📄 結構化 JSON

- 按列組織的公式（B, E, I 列）- 📝 Markdown 文檔（業務邏輯說明）

- 公式模式分析（12 種唯一模式）- 🎯 LLM Prompt（引導生成優質代碼）

- VBA 代碼描述（3 個模塊，122 行）

### Phase 3: LLM 代碼生成

## 核心組件

使用 LLM 生成：

### 1. ContextReorganizer

- 🐍 優雅的 Python 類（非逐行翻譯）

重組 JSON 為三層結構：- 📚 完整的文檔字符串

- 🧪 單元測試（使用 Excel 實際值驗證）

```python- 🔍 業務邏輯識別（例如「這是 Black-Scholes 模型」）

from extractors.context_reorganizer import ContextReorganizer

### Phase 4: 自動驗證

reorganizer = ContextReorganizer()

reorganized_context = reorganizer.reorganize(full_json)- ✅ 計算結果與 Excel 一致性檢查

- ✅ 代碼品質檢查（linting）

# 提取統計- ✅ 測試覆蓋率報告

stats = reorganizer.extract_statistics(reorganized_context)

print(f"總公式: {stats['total_formulas']}")## 🎨 特色功能

print(f"公式密度: {stats['formula_density']:.2f}%")

```### 1. 智能模式識別



### 2. OptimizedPromptBuilder自動識別 Excel 中的重複模式：



生成優化的 LLM Prompt：```python

# Excel: A2:A100 每行都是 =B2*C2, =B3*C3, ...

```python# 轉換為：

from formatters.optimized_prompt_builder import OptimizedPromptBuilderdf['A'] = df['B'] * df['C']

```

builder = OptimizedPromptBuilder(reorganized_context)

prompt = builder.build_prompt(focus="full", sheet_name=None)### 2. 業務邏輯理解



# 保存 Prompt不只是翻譯公式，還理解業務含義：

builder.save_prompt("output.md", focus="full")

``````python

# Excel: =LN(S/(K*EXP(-r*T)))/(σ*SQRT(T))+σ*SQRT(T)/2

## 配置# 轉換為：

def calculate_d1(spot_price, strike_price, rate, time, volatility):

編輯 `config.py` 設置：    """Calculate d1 parameter in Black-Scholes formula"""

    return (np.log(spot_price / strike_price) + 

```python            (rate + 0.5 * volatility**2) * time) / (volatility * np.sqrt(time))

# 輸出目錄```

OUTPUT_DIR = PROJECT_ROOT / "output"

CONTEXTS_DIR = OUTPUT_DIR / "contexts"### 3. VBA 邏輯整合

PROMPTS_DIR = OUTPUT_DIR / "prompts"

將 VBA 的業務邏輯融入 Python 類：

# LLM 配置

LLM_PROVIDER = "gemini"  # 或 "anthropic", "openai", "local"```python

class MarginCallCalculator:

# API Keys（可選，用於 --generate）    """原始 VBA 的 CalculateMarginCall 子程序"""

GOOGLE_API_KEY = None  # 設置你的 API key    

```    def calculate(self):

        # VBA 邏輯轉換為 Python

## 工作流程        pass

```

```

┌─────────────────┐## 🔧 高級配置

│ Excel 文件      │

│ (.xlsx, .xlsm)  │### 自定義 LLM Prompt 模板

└────────┬────────┘

         │編輯 `formatters/llm_prompt_builder.py` 的模板來調整生成風格。

         │ excel_parser

         │ (第一階段)### 添加自定義模式檢測

         ▼

┌─────────────────┐在 `extractors/pattern_detector.py` 中添加新的模式識別規則。

│ 完整 JSON       │

│ - cell_values   │### 調整驗證閾值

│ - formulas      │

│ - vba_code      │在 `validators/result_validator.py` 中配置數值誤差容忍度。

│ - 新格式 ⭐     │

└────────┬────────┘## 📝 示例

         │

         │ ContextReorganizer查看 `examples/convert_margin_call.py` 了解完整使用示例。

         │ (重組)

         ▼## 🤝 貢獻

┌─────────────────┐

│ 重組後 JSON     │歡迎提交 Issue 和 Pull Request！

│ - primary ⭐    │

│ - auxiliary     │## 📄 授權

│ - reference     │

└────────┬────────┘MIT License

         │
         │ OptimizedPromptBuilder
         │ (生成 Prompt)
         ▼
┌─────────────────┐
│ LLM Prompt.md   │
│ (可複製給 AI)   │
└────────┬────────┘
         │
         │ 手動/自動
         │ (複製或 --generate)
         ▼
┌─────────────────┐
│ Python 代碼     │
│ (.py)           │
└─────────────────┘
```

## 下一步

1. **查看生成的 Prompt**: 
   ```bash
   cat output/prompts/your_file_prompt.md
   ```

2. **複製給 LLM**:
   - 打開 [Google Gemini](https://gemini.google.com/)
   - 或 [Claude](https://claude.ai/)
   - 或 [ChatGPT](https://chat.openai.com/)
   - 粘貼 Prompt，讓 AI 生成代碼

3. **（未來）自動生成**:
   ```bash
   # 配置 API key 後
   python main.py --input input.json --generate
   ```

## 技術細節

### formulas_by_column 格式

```json
{
  "Sheet1": {
    "B": [
      {"row": 7, "value": "=(B3+B4)/B5", "type": "formula"},
      {"row": 3, "value": "20", "type": "number"}
    ],
    "I": [
      {"row": 18, "value": "=STDEV(U12:U35)*SQRT(12)", "type": "formula"},
      {"row": 20, "value": "=I13+I14/2", "type": "formula"}
    ]
  }
}
```

**優勢**:
- 有公式保存公式，無公式保存原值（解決表頭問題）
- 按列組織便於識別重複模式
- 包含行號和類型信息
- 減少約 23.7% 空間

### compact_view 格式

```json
{
  "Sheet1": {
    "dimensions": {"rows": 58, "cols": 16},
    "formula_summary": {
      "total": 13,
      "unique_patterns": 12,
      "by_column": {"B": 1, "E": 1, "I": 11}
    },
    "header": ["Col_A", "Col_B", "=1+1+2", ...],
    "sample_rows": [[null, null, ...], ...]
  }
}
```

**優勢**:
- 快速了解工作表結構
- 顯示前幾行數據樣本
- 統計公式分佈
- 極大減少 token 消耗

## 參考

- [第一階段 excel_parser](../excel_parser/README.md)
- [格式使用指南](../excel_parser/FORMAT_GUIDE.md)
- [項目架構](../PROJECT_ARCHITECTURE.md)

## 維護者

- **版本**: 2.0
- **最後更新**: 2024
- **狀態**: ✅ 可用

## 許可證

MIT
