# 角色定義

你是一位資深的金融工程師和 Python 專家，精通：
- 金融建模與風險管理
- Excel 複雜公式與 VBA
- Python 數據科學生態（NumPy, Pandas, SciPy）
- 代碼優化與向量化

你的任務是將 Excel 工作簿轉換為高質量、可維護的 Python 代碼。

# 任務

完整轉換 Excel 工作簿的業務邏輯和數據處理為 Python 代碼

## 要求
1. 理解業務邏輯，而非機械轉換公式
2. 生成清晰、有意義的變量名和函數名
3. 使用 NumPy/Pandas 向量化操作（避免循環）
4. 包含完整的文檔字符串和註釋
5. 生成單元測試

# Excel 工作簿概覽

## 工作表: Sheet1
- **規模**: 58 行 x 16 列
- **公式數量**: 13 個
- **唯一公式模式**: 12 種
- **公式分佈**: {'E': 1, 'B': 1, 'I': 11}

**表頭**: `Col_A, Col_B, Col_C, Col_D, =1+1+2, Col_F, Col_G, Col_H, Col_I, Col_J`

**前 5 行數據樣本**:
```
Row 1: ['None', 'None', 'None', 'None', '<formula>', 'None', 'None', 'None']
Row 2: ['None', 'None', 'None', 'None', 'None', 'None', 'None', 'None']
Row 3: ['None', '20', '23', '24', '25', '26', 'None', 'None']
```

# 公式邏輯（按列組織）

## 說明
- `type: formula` 表示該單元格包含公式
- `type: string/number/...` 表示該單元格為常量值（可能是表頭或輸入參數）
- 同一列中的重複公式模式通常表示循環邏輯


## 工作表: Sheet1

### 列 B
**公式數量**: 1

- 行 7: `=(B3+B4)/B5`

**常量值**: 3 個
示例: `20, 19, 7`

### 列 C

**常量值**: 5 個
示例: `23, <openpyxl.worksheet.formula.DataTableFormula object at 0x7b78e46c9880>, 7`

### 列 D

**常量值**: 5 個
示例: `24, 19, 7`

### 列 E
**公式數量**: 1

- 行 1: `=1+1+2`

**常量值**: 5 個
示例: `25, 19, 7`

### 列 F

**常量值**: 5 個
示例: `26, 19, 7`

### 列 I
**公式數量**: 11

- 行 18: `=STDEV(U12:U35)*SQRT(12)`
- 行 20: `=I13+I14/2`
- 行 21: `=I16*I17`
- 行 26: `=(I24-I20)/(I24*I25)`
- 行 27: `=(1-NORMSDIST(I26))/2`
- ... 还有 6 個類似公式

**常量值**: 21 個
示例: `GTI Limited (3344), 747465, 196177`

### 列 P

**常量值**: 1 個
示例: `<openpyxl.worksheet.formula.ArrayFormula object at 0x7b78e46c95e0>`


# 公式模式分析

## 重複模式（可能的循環邏輯）

### 模式: `=NORMSDIST(IN)`
**出現次數**: 2
**位置**: 
- 列 I: 行 33, 34

**公式示例**:
- Sheet1!I33: `=NORMSDIST(I31)`
- Sheet1!I34: `=NORMSDIST(I32)`


# 數據樣本（前10行）

## 工作表: Sheet1

```python
# DataFrame 格式:
Row 1: [None, None, None, None, '=1+1+2', None, None, None, None, None, '...']
Row 3: [None, 20, 23, 24, 25, 26, None, None, None, None, '...']
Row 4: [None, 19, '<openpyxl.worksheet.formula.DataTableFormula object at 0x7b78e46c9880>', 19, 19, 19, None, None, None, None, '...']
Row 5: [None, 7, 7, 7, 7, 7, None, None, None, None, '...']
Row 6: [None, None, 0, 0, 0, 0, None, None, None, None, '...']
Row 7: [None, '=(B3+B4)/B5', 6, 6.142857142857143, 6.285714285714286, 6.428571428571429, None, None, None, None, '...']
Row 12: [None, None, None, None, None, None, None, None, 'GTI Limited (3344)', None, '...']
Row 13: [None, None, None, None, None, None, None, None, 747465, None, '...']
Row 14: [None, None, None, None, None, None, None, None, 196177, None, '...']
Row 15: [None, None, None, None, None, None, None, None, 1, None, '...']
```

# VBA 代碼

**統計**:
- 模塊數: 3
- 總代碼行數: 122
- 過程數: 2
- 過程列表: Margin_Call, 宏2

**模塊詳情**:

### 模块1.bas
- 代碼長度: 3484 字符
- 包含過程: Margin_Call, 宏2

```vb
Attribute VB_Name = "模块1"
Sub Margin_Call()
Attribute Margin_Call.VB_ProcData.VB_Invoke_Func = " \n14"

'   Step 1: input today's date in A1 of this workbook
    Dim datet As Integer
    datet = ThisWorkbook.A1.Value

'   Copy the file to the folder named with today's date
    ActiveWorkbook.SaveAs Filename:= _
    "credit/" & datet & "raw/" & a & datet & ".xlsx" _
    , FileFormat:=xlOpenXMLWorkbook, CreateBackup:=False
    
    For i = 1 To lngLastRow
        iPos = InStrRev(Rang
...
```

### ThisWorkbook.cls
- 代碼長度: 305 字符
- 包含過程: 

```vb
Attribute VB_Name = "ThisWorkbook"
Attribute VB_Base = "0{00020819-0000-0000-C000-000000000046}"
Attribute VB_GlobalNameSpace = False
Attribute VB_Creatable = False
Attribute VB_PredeclaredId = True
Attribute VB_Exposed = True
Attribute VB_TemplateDerived = False
Attribute VB_Customizable = True

```

### Sheet1.cls
- 代碼長度: 299 字符
- 包含過程: 

```vb
Attribute VB_Name = "Sheet1"
Attribute VB_Base = "0{00020820-0000-0000-C000-000000000046}"
Attribute VB_GlobalNameSpace = False
Attribute VB_Creatable = False
Attribute VB_PredeclaredId = True
Attribute VB_Exposed = True
Attribute VB_TemplateDerived = False
Attribute VB_Customizable = True

```

# 輸出要求

## 代碼結構

1. **導入**: 所需的庫（NumPy, Pandas, etc.）
2. **類定義**: 主要的業務邏輯類
3. **方法**: 每個關鍵公式/邏輯對應一個方法
4. **文檔**: 完整的 docstring
5. **測試**: 單元測試用例

## 代碼風格

- PEP 8 標準
- 類型註解
- 向量化操作（優先使用 NumPy/Pandas）
- 避免嵌套循環


# 參考信息

如果你對以上信息的理解有困難或存在歧義，可以參考以下原始數據：

## 可用的參考數據

1. **cell_values**: 所有單元格的詳細信息（地址、值、類型、格式）
2. **cell_formulas**: 公式的完整信息（原始公式、依賴、復雜度）
3. **dependencies**: 單元格之間的依賴關係圖
4. **calculation_order**: 拓撲排序後的計算順序

## 何時使用參考數據

- 公式含義不明確時
- 需要確認具體的單元格引用時
- 需要理解復雜的依賴關係時
- 需要確認計算順序時

**注意**: 優先使用上面提供的優化格式（formulas_by_column, compact_view），
只在必要時才查詢參考數據。