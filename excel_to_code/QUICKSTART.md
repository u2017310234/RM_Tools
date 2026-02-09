# 快速開始 - Excel to Code 完整工作流

## 🚀 5 分鐘上手

### 前置要求
- Python 3.8+
- openpyxl 3.1.0+
- oletools 0.60+ (可選，用於 VBA)

### 安裝依賴

```bash
# 進入項目根目錄
cd /workspaces/RM_Tools

# 安裝第一階段依賴
cd excel_parser
pip install -r requirements.txt

# 第二階段無額外依賴
```

## 📝 完整示例：轉換 Margin Call.xlsm

### 步驟 1: 機械提取（第一階段）

```bash
cd /workspaces/RM_Tools/excel_parser
python main.py --input "../Margin Call.xlsm" --output output/margin_call.json
```

**輸出**:
```
🔍 開始提取: Margin Call.xlsm
✅ 提取完成
✅ 上下文已保存: output/margin_call.json
✓ VBA 模塊已保存: Margin Call_模块1.bas
✓ VBA 模塊已保存: Margin Call_ThisWorkbook.cls.bas
✓ VBA 模塊已保存: Margin Call_Sheet1.cls.bas
✅ 完成! 输出: output/margin_call.json
```

### 步驟 2: 生成 Prompt（第二階段）

```bash
cd ../excel_to_code
python main.py --input ../excel_parser/output/margin_call.json
```

**輸出**:
```
🤖 Excel to Code - 第二階段：AI 智能語義化

📂 步驟 1/4: 加載並重組 JSON 數據...
   ✓ 加載成功: margin_call
   
   📊 數據統計:
      • 總單元格: 928
      • 總公式數: 13
      • 公式密度: 1.40%
      • 工作表 'Sheet1': 58 x 16 (13 公式)
   
   ✓ 上下文重組完成（優先使用 formulas_by_column）

🧠 步驟 2/4: 準備增強上下文...
   ✓ 使用重組後的上下文（primary/auxiliary/reference 結構）
   ✓ 重組上下文保存: output/contexts/margin_call_reorganized.json

📝 步驟 3/4: 構建優化的 LLM Prompt...
   ✓ Prompt 保存: output/prompts/margin_call_prompt.md
   ✓ Prompt 長度: 4541 字符
   ✓ 焦點模式: full

⏭️  步驟 4/4: 跳過代碼生成（使用 --generate 啟用）

✅ 智能分析完成!

📁 輸出文件:
  - 重組上下文: output/contexts/margin_call_reorganized.json
  - LLM Prompt: output/prompts/margin_call_prompt.md

💡 下一步:
  1. 查看生成的 Prompt
  2. 複製 Prompt 內容到 LLM (Gemini, Claude, ChatGPT)
  3. 或配置 config.py 中的 API key 使用 --generate 自動生成
```

### 步驟 3: 查看生成的 Prompt

```bash
cat output/prompts/margin_call_prompt.md
```

**Prompt 內容預覽**:

```markdown
# 角色定義

你是一位資深的金融工程師和 Python 專家，精通：
- 金融建模與風險管理
- Excel 複雜公式與 VBA
- Python 數據科學生態（NumPy, Pandas, SciPy）
- 代碼優化與向量化

# Excel 工作簿概覽

## 工作表: Sheet1
- **規模**: 58 行 x 16 列
- **公式數量**: 13 個
- **唯一公式模式**: 12 種
- **公式分佈**: {'E': 1, 'B': 1, 'I': 11}

# 公式邏輯（按列組織）

### 列 B
**公式數量**: 1
- 行 7: `=(B3+B4)/B5`

### 列 I
**公式數量**: 11
- 行 18: `=STDEV(U12:U35)*SQRT(12)`
- 行 20: `=I13+I14/2`
- 行 21: `=I16*I17`
...
```

### 步驟 4: 複製給 LLM 生成代碼

1. **打開你喜歡的 LLM**:
   - [Google Gemini](https://gemini.google.com/)
   - [Claude](https://claude.ai/)
   - [ChatGPT](https://chat.openai.com/)

2. **複製 Prompt**:
   ```bash
   # Linux/Mac
   cat output/prompts/margin_call_prompt.md | xclip -selection clipboard
   
   # 或手動複製
   ```

3. **粘貼並提交**

4. **LLM 將生成**:
   - 清晰的 Python 類
   - 有意義的變量名
   - 完整的文檔字符串
   - 單元測試

## 🎯 其他示例

### 示例 1: 只關注公式邏輯

```bash
cd excel_to_code
python main.py --input input.json --focus formulas
```

生成的 Prompt 將專注於公式轉換，跳過數據和 VBA。

### 示例 2: 只關注 VBA

```bash
python main.py --input input.json --focus vba
```

生成的 Prompt 將專注於 VBA 邏輯轉換。

### 示例 3: 批量處理

```bash
cd excel_parser

# 處理多個文件
for file in *.xlsx; do
    python main.py --input "$file" --output "output/${file%.xlsx}.json"
done

cd ../excel_to_code

# 生成所有 Prompts
for json in ../excel_parser/output/*.json; do
    python main.py --input "$json"
done
```

## 📂 輸出文件說明

### 第一階段輸出 (excel_parser/output/)

```
margin_call.json              # 完整 JSON（含所有格式）
margin_call_模块1.bas         # VBA 模塊 1
margin_call_ThisWorkbook.cls.bas  # ThisWorkbook VBA
margin_call_Sheet1.cls.bas    # Sheet1 VBA
```

**JSON 內容**:
- `cell_values`: 所有單元格的值
- `cell_formulas`: 所有公式的詳細信息
- `vba_code`: VBA 代碼
- `tables_by_row`: 按行組織的數據
- `formulas_by_column`: 按列組織的公式 ⭐
- `compact_view`: 緊湊視圖 ⭐
- 等等...

### 第二階段輸出 (excel_to_code/output/)

```
contexts/
└── margin_call_reorganized.json  # 重組後的 JSON（三層結構）

prompts/
└── margin_call_prompt.md        # LLM Prompt（可直接使用）
```

## 🔧 高級選項

### 自定義輸出路徑

```bash
# 第一階段
python main.py --input file.xlsx --output custom/path/output.json

# 第二階段
python main.py --input input.json --output custom_code.py
```

### 查看幫助

```bash
# 第一階段
cd excel_parser
python main.py --help

# 第二階段
cd excel_to_code
python main.py --help
```

## 🐛 故障排除

### 問題 1: ModuleNotFoundError: openpyxl

**解決**:
```bash
pip install openpyxl
```

### 問題 2: VBA 提取失敗

**解決**:
```bash
pip install oletools
```

### 問題 3: JSON 文件不存在

**檢查**:
```bash
# 確認第一階段成功運行
ls -lh excel_parser/output/

# 使用正確的路徑
python main.py --input ../excel_parser/output/your_file.json
```

### 問題 4: Prompt 太長

**解決**:
```bash
# 使用焦點模式
python main.py --input input.json --focus formulas

# 或指定特定工作表（未來功能）
```

## 💡 最佳實踐

### 1. 文件命名
使用有意義的文件名，避免空格和特殊字符：
```
✅ margin_call_model.xlsx
✅ risk_assessment_2024.xlsm
❌ My File (Final) [v2].xlsx
```

### 2. 工作表組織
在 Excel 中保持清晰的結構：
- 明確的表頭
- 一致的公式模式
- 有意義的命名範圍

### 3. VBA 代碼
確保 VBA 代碼有註釋：
- 提取器會保留註釋
- LLM 會利用註釋理解邏輯

### 4. 大文件處理
對於大型 Excel 文件：
```bash
# 使用焦點模式減少 Prompt 大小
python main.py --input large_file.json --focus formulas
```

## 📖 更多資源

- [excel_parser 詳細文檔](../excel_parser/README.md)
- [格式使用指南](../excel_parser/FORMAT_GUIDE.md)
- [excel_to_code 詳細文檔](./README.md)
- [重構總結](./REFACTORING_SUMMARY.md)

## 🎉 成功標誌

運行成功後，你應該看到：

1. ✅ 第一階段 JSON 文件（含 VBA .bas 文件）
2. ✅ 重組後的 JSON（三層結構）
3. ✅ 優化的 LLM Prompt（.md 文件）
4. ✅ 統計信息顯示正確（單元格數、公式數、密度）

## 🚀 下一步

1. **嘗試你自己的 Excel 文件**
2. **微調 Prompt**（根據 LLM 反饋）
3. **反饋問題**（如果有）
4. **擴展功能**（歡迎貢獻！）

---

**祝你使用愉快！** 🎊
