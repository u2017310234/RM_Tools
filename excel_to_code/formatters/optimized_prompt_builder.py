#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
優化的 LLM Prompt 構建器
以 formulas_by_column 為主，原格式為輔
"""

import json
from pathlib import Path
from typing import Dict, Any, List
import re
from collections import defaultdict


class OptimizedPromptBuilder:
    """為 LLM 構建優化的 Prompt（基於重組後的上下文）"""
    
    def __init__(self, reorganized_context: Dict[str, Any]):
        """
        初始化
        
        Args:
            reorganized_context: 重組後的上下文（primary, auxiliary, reference）
        """
        self.context = reorganized_context
        self.primary = reorganized_context.get('primary', {})
        self.auxiliary = reorganized_context.get('auxiliary', {})
        self.reference = reorganized_context.get('reference', {})
        
    def build_prompt(self, focus: str = "full", sheet_name: str = None) -> str:
        """
        構建 LLM Prompt
        
        Args:
            focus: 焦點模式
                - "full": 完整轉換
                - "formulas": 只關注公式邏輯
                - "data": 只關注數據處理
                - "vba": 只關注 VBA 邏輯
            sheet_name: 指定工作表（None 表示所有工作表）
        
        Returns:
            完整的 Prompt 字符串
        """
        sections = []
        
        # 1. 角色定義
        sections.append(self._get_role_definition())
        
        # 2. 任務描述
        sections.append(self._get_task_description(focus))
        
        # 3. Excel 概覽（使用 compact_view）
        sections.append(self._get_compact_overview(sheet_name))
        
        # 4. 核心邏輯（使用 formulas_by_column）
        sections.append(self._get_formula_logic(sheet_name))
        
        # 5. 公式模式分析
        sections.append(self._get_formula_patterns(sheet_name))
        
        # 6. 數據樣本（使用 tables_by_row）
        if focus in ["full", "data"]:
            sections.append(self._get_data_samples(sheet_name))
        
        # 7. VBA 代碼
        vba = self.auxiliary.get('vba_code', {})
        if vba.get('has_vba') and focus in ["full", "vba"]:
            sections.append(self._get_vba_description())
        
        # 8. 命名範圍
        named_ranges = self.auxiliary.get('named_ranges', {})
        if named_ranges:
            sections.append(self._get_named_ranges())
        
        # 9. 輸出要求
        sections.append(self._get_output_requirements(focus))
        
        # 10. 參考信息提示（如何使用原始數據）
        sections.append(self._get_reference_guide())
        
        return "\n\n".join(sections)
    
    def _get_role_definition(self) -> str:
        """角色定義"""
        return """# 角色定義

你是一位資深的金融工程師和 Python 專家，精通：
- 金融建模與風險管理
- Excel 複雜公式與 VBA
- Python 數據科學生態（NumPy, Pandas, SciPy）
- 代碼優化與向量化

你的任務是將 Excel 工作簿轉換為高質量、可維護的 Python 代碼。"""
    
    def _get_task_description(self, focus: str) -> str:
        """任務描述"""
        focus_descriptions = {
            "full": "完整轉換 Excel 工作簿的業務邏輯和數據處理為 Python 代碼",
            "formulas": "專注於轉換 Excel 公式邏輯",
            "data": "專注於數據處理和分析",
            "vba": "專注於轉換 VBA 宏代碼",
        }
        
        desc = focus_descriptions.get(focus, focus_descriptions["full"])
        
        return f"""# 任務

{desc}

## 要求
1. 理解業務邏輯，而非機械轉換公式
2. 生成清晰、有意義的變量名和函數名
3. 使用 NumPy/Pandas 向量化操作（避免循環）
4. 包含完整的文檔字符串和註釋
5. 生成單元測試"""
    
    def _get_compact_overview(self, sheet_name: str = None) -> str:
        """使用 compact_view 提供概覽"""
        compact = self.primary.get('compact_view', {})
        
        if not compact:
            return ""
        
        if sheet_name:
            sheets_to_show = {sheet_name: compact.get(sheet_name, {})}
        else:
            sheets_to_show = compact
        
        lines = ["# Excel 工作簿概覽"]
        
        for sheet, info in sheets_to_show.items():
            dims = info['dimensions']
            summary = info['formula_summary']
            
            lines.append(f"\n## 工作表: {sheet}")
            lines.append(f"- **規模**: {dims['rows']} 行 x {dims['cols']} 列")
            lines.append(f"- **公式數量**: {summary['total']} 個")
            lines.append(f"- **唯一公式模式**: {summary['unique_patterns']} 種")
            lines.append(f"- **公式分佈**: {summary['by_column']}")
            
            # 表頭
            if info['header']:
                lines.append(f"\n**表頭**: `{', '.join(info['header'][:10])}`")
            
            # 前幾行樣本
            if info['sample_rows']:
                lines.append(f"\n**前 {len(info['sample_rows'])} 行數據樣本**:")
                lines.append("```")
                for idx, row in enumerate(info['sample_rows'][:3], 1):
                    row_display = [str(cell) if cell is not None else 'None' for cell in row[:8]]
                    lines.append(f"Row {idx}: {row_display}")
                lines.append("```")
        
        return "\n".join(lines)
    
    def _get_formula_logic(self, sheet_name: str = None) -> str:
        """使用 formulas_by_column 展示公式邏輯"""
        formulas_by_col = self.primary.get('formulas_by_column', {})
        
        if not formulas_by_col:
            return ""
        
        if sheet_name:
            sheets_to_show = {sheet_name: formulas_by_col.get(sheet_name, {})}
        else:
            sheets_to_show = formulas_by_col
        
        lines = ["# 公式邏輯（按列組織）"]
        lines.append("\n## 說明")
        lines.append("- `type: formula` 表示該單元格包含公式")
        lines.append("- `type: string/number/...` 表示該單元格為常量值（可能是表頭或輸入參數）")
        lines.append("- 同一列中的重複公式模式通常表示循環邏輯\n")
        
        for sheet, columns in sheets_to_show.items():
            lines.append(f"\n## 工作表: {sheet}\n")
            
            # 按列組織
            for col in sorted(columns.keys()):
                items = columns[col]
                
                # 統計這一列的公式
                formulas = [item for item in items if item.get('type') == 'formula']
                values = [item for item in items if item.get('type') != 'formula']
                
                if not formulas and not values:
                    continue
                
                lines.append(f"### 列 {col}")
                
                # 顯示表頭或第一個值
                if values and values[0]['row'] == 1:
                    lines.append(f"**表頭/標籤**: `{values[0]['value']}`\n")
                    values = values[1:]
                
                # 顯示公式
                if formulas:
                    lines.append(f"**公式數量**: {len(formulas)}\n")
                    
                    # 顯示前幾個公式
                    for item in formulas[:5]:
                        lines.append(f"- 行 {item['row']}: `{item['value']}`")
                    
                    if len(formulas) > 5:
                        lines.append(f"- ... 还有 {len(formulas) - 5} 個類似公式")
                
                # 顯示常量值
                if values:
                    lines.append(f"\n**常量值**: {len(values)} 個")
                    sample_values = [str(v['value']) for v in values[:3]]
                    lines.append(f"示例: `{', '.join(sample_values)}`")
                
                lines.append("")  # 空行
        
        return "\n".join(lines)
    
    def _get_formula_patterns(self, sheet_name: str = None) -> str:
        """分析公式模式"""
        formulas_by_col = self.primary.get('formulas_by_column', {})
        
        if not formulas_by_col:
            return ""
        
        if sheet_name:
            sheets_to_analyze = {sheet_name: formulas_by_col.get(sheet_name, {})}
        else:
            sheets_to_analyze = formulas_by_col
        
        # 提取模式
        patterns = defaultdict(list)
        
        for sheet, columns in sheets_to_analyze.items():
            for col, items in columns.items():
                for item in items:
                    if item.get('type') == 'formula':
                        # 提取模式（數字替換為 N）
                        pattern = re.sub(r'\d+', 'N', item['value'])
                        patterns[pattern].append({
                            "sheet": sheet,
                            "col": col,
                            "row": item['row'],
                            "formula": item['value']
                        })
        
        if not patterns:
            return ""
        
        lines = ["# 公式模式分析"]
        lines.append("\n## 重複模式（可能的循環邏輯）\n")
        
        # 只顯示重複的模式
        repeated_patterns = {p: locs for p, locs in patterns.items() if len(locs) > 1}
        
        for pattern, locations in sorted(repeated_patterns.items(), key=lambda x: len(x[1]), reverse=True):
            lines.append(f"### 模式: `{pattern}`")
            lines.append(f"**出現次數**: {len(locations)}")
            lines.append(f"**位置**: ")
            
            # 按列分組
            by_col = defaultdict(list)
            for loc in locations:
                by_col[loc['col']].append(loc['row'])
            
            for col, rows in by_col.items():
                lines.append(f"- 列 {col}: 行 {', '.join(map(str, sorted(rows)[:10]))}")
            
            # 顯示實際公式示例
            lines.append(f"\n**公式示例**:")
            for loc in locations[:2]:
                lines.append(f"- {loc['sheet']}!{loc['col']}{loc['row']}: `{loc['formula']}`")
            
            lines.append("")  # 空行
        
        return "\n".join(lines)
    
    def _get_data_samples(self, sheet_name: str = None) -> str:
        """使用 tables_by_row 提供數據樣本"""
        tables = self.auxiliary.get('tables_by_row', {})
        
        if not tables:
            return ""
        
        if sheet_name:
            sheets_to_show = {sheet_name: tables.get(sheet_name, {})}
        else:
            sheets_to_show = tables
        
        lines = ["# 數據樣本（前10行）"]
        
        for sheet, rows in sheets_to_show.items():
            lines.append(f"\n## 工作表: {sheet}\n")
            
            # 只顯示前10行
            sorted_rows = sorted(rows.items(), key=lambda x: int(x[0].split('_')[1]))
            
            lines.append("```python")
            lines.append("# DataFrame 格式:")
            for row_key, row_data in sorted_rows[:10]:
                row_num = row_key.split('_')[1]
                # 截斷過長的行
                display_data = row_data[:10] + ['...'] if len(row_data) > 10 else row_data
                lines.append(f"Row {row_num}: {display_data}")
            lines.append("```")
        
        return "\n".join(lines)
    
    def _get_vba_description(self) -> str:
        """VBA 代碼描述"""
        vba = self.auxiliary.get('vba_code', {})
        
        if not vba.get('has_vba'):
            return ""
        
        lines = ["# VBA 代碼"]
        
        summary = vba.get('summary', {})
        lines.append(f"\n**統計**:")
        lines.append(f"- 模塊數: {summary.get('module_count', 0)}")
        lines.append(f"- 總代碼行數: {summary.get('total_lines', 0)}")
        lines.append(f"- 過程數: {summary.get('procedure_count', 0)}")
        lines.append(f"- 過程列表: {', '.join(summary.get('procedures', []))}")
        
        modules = vba.get('modules', [])
        if modules:
            lines.append(f"\n**模塊詳情**:")
            for mod in modules[:3]:  # 只顯示前3個模塊
                lines.append(f"\n### {mod.get('filename', 'Unknown')}")
                lines.append(f"- 代碼長度: {mod.get('code_length', 0)} 字符")
                lines.append(f"- 包含過程: {', '.join(mod.get('procedures', []))}")
                
                # 顯示代碼片段
                code = mod.get('code', '')
                if code:
                    lines.append(f"\n```vb")
                    lines.append(code[:500])  # 只顯示前500字符
                    if len(code) > 500:
                        lines.append("...")
                    lines.append("```")
        
        return "\n".join(lines)
    
    def _get_named_ranges(self) -> str:
        """命名範圍"""
        named_ranges = self.auxiliary.get('named_ranges', {})
        
        if not named_ranges:
            return ""
        
        lines = ["# 命名範圍"]
        lines.append("\n這些命名範圍可能代表重要的業務變量：\n")
        
        for name, info in named_ranges.items():
            lines.append(f"- **{name}**: `{info.get('refers_to', 'N/A')}`")
        
        return "\n".join(lines)
    
    def _get_output_requirements(self, focus: str) -> str:
        """輸出要求"""
        lines = ["# 輸出要求"]
        
        if focus == "formulas":
            lines.append("""
## 代碼結構

生成一個 Python 類，包含：
1. `__init__` 方法：初始化參數
2. 每個公式對應一個方法
3. 主計算方法：按依賴順序調用各公式方法

## 變量命名

- 根據業務含義命名（不使用 I24, B3 等單元格地址）
- 使用 snake_case
- 添加類型註解

## 示例結構：

```python
class ExcelModel:
    def __init__(self, spot_price: float, strike_price: float, ...):
        self.spot_price = spot_price
        self.strike_price = strike_price
        # ...
    
    def calculate_d1(self) -> float:
        \"\"\"計算 d1 參數\"\"\"
        # 實現公式邏輯
        pass
    
    def calculate_option_price(self) -> float:
        \"\"\"計算期權價格\"\"\"
        d1 = self.calculate_d1()
        # ...
        return result
```
""")
        else:
            lines.append("""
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
""")
        
        return "\n".join(lines)
    
    def _get_reference_guide(self) -> str:
        """參考信息使用指南"""
        return """# 參考信息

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
只在必要時才查詢參考數據。"""
    
    def save_prompt(self, output_file: str, focus: str = "full", sheet_name: str = None) -> str:
        """
        構建並保存 Prompt
        
        Args:
            output_file: 輸出文件路徑
            focus: 焦點模式
            sheet_name: 指定工作表
            
        Returns:
            生成的 Prompt 字符串
        """
        prompt = self.build_prompt(focus, sheet_name)
        
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(prompt)
        
        return prompt


def main():
    """示例用法"""
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python optimized_prompt_builder.py <reorganized_context.json>")
        sys.exit(1)
    
    context_file = sys.argv[1]
    
    with open(context_file, 'r', encoding='utf-8') as f:
        context = json.load(f)
    
    builder = OptimizedPromptBuilder(context)
    prompt = builder.build_prompt(focus="full")
    
    print(prompt)


if __name__ == '__main__':
    main()
