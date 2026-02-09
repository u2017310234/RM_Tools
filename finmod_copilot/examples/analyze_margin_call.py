#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Margin Call 表格解析腳本（不依賴 LLM）
使用 openpyxl 直接解析 Excel 檔案
"""

import sys
from pathlib import Path
from collections import defaultdict
import json
import re

def analyze_with_openpyxl():
    """使用 openpyxl 直接解析（不依賴 finmod_copilot 模組）"""
    workspace_root = Path('/workspaces/RM_Tools')
    margin_call_files = list(workspace_root.glob('Margin Call*.xls*'))
    
    if not margin_call_files:
        print("❌ 找不到 Margin Call 檔案")
        return
    
    excel_file = margin_call_files[0]
    print(f"📊 正在解析: {excel_file.name}\n")
    
    try:
        import openpyxl
        
        # 1. 基本資訊
        print("=" * 60)
        print("1️⃣  工作簿基本資訊")
        print("=" * 60)
        
        wb = openpyxl.load_workbook(excel_file, data_only=False, keep_vba=True)
        print(f"檔案路徑: {excel_file}")
        print(f"工作表數量: {len(wb.sheetnames)}")
        print(f"工作表列表: {', '.join(wb.sheetnames)}\n")
        
        # 2. 提取公式
        print("=" * 60)
        print("2️⃣  公式提取與分析")
        print("=" * 60)
        
        all_formulas = []
        formulas_by_sheet = defaultdict(list)
        
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            
            for row in ws.iter_rows():
                for cell in row:
                    if cell.value and isinstance(cell.value, str) and cell.value.startswith('='):
                        formula = cell.value
                        cell_addr = cell.coordinate
                        all_formulas.append((sheet_name, cell_addr, formula))
                        formulas_by_sheet[sheet_name].append((cell_addr, formula))
        
        print(f"總公式數量: {len(all_formulas)}\n")
        
        # 按工作表顯示
        for sheet, sheet_formulas in formulas_by_sheet.items():
            print(f"\n📄 工作表: {sheet} ({len(sheet_formulas)} 個公式)")
            print("-" * 60)
            for cell, formula in sheet_formulas[:10]:
                # 截斷過長的公式
                display_formula = formula if len(formula) <= 80 else formula[:77] + "..."
                print(f"  {cell}: {display_formula}")
            if len(sheet_formulas) > 10:
                print(f"  ... 還有 {len(sheet_formulas) - 10} 個公式")
        
        # 3. 函數統計
        print("\n" + "=" * 60)
        print("3️⃣  Excel 函數使用統計")
        print("=" * 60)
        
        function_usage = defaultdict(int)
        
        for _, _, formula in all_formulas:
            # 簡單的函數提取（匹配大寫字母後跟括號）
            functions = re.findall(r'\b([A-Z]+)\s*\(', formula)
            for func in functions:
                function_usage[func] += 1
        
        if function_usage:
            print("使用的 Excel 函數:")
            for func, count in sorted(function_usage.items(), key=lambda x: x[1], reverse=True)[:20]:
                print(f"  {func}: {count} 次")
        
        # 4. 儲存格引用分析
        print("\n" + "=" * 60)
        print("4️⃣  儲存格引用分析")
        print("=" * 60)
        
        # 統計不同類型的引用
        local_refs = 0  # A1, B2
        range_refs = 0  # A1:B10
        sheet_refs = 0  # Sheet1!A1
        
        for _, _, formula in all_formulas:
            if re.search(r'[A-Z]+\d+:[A-Z]+\d+', formula):
                range_refs += 1
            if '!' in formula:
                sheet_refs += 1
            if re.search(r'\b[A-Z]+\d+\b', formula):
                local_refs += 1
        
        print(f"本地儲存格引用: {local_refs} 次")
        print(f"範圍引用 (A1:B10): {range_refs} 次")
        print(f"跨工作表引用: {sheet_refs} 次")
        
        # 5. 命名範圍
        print("\n" + "=" * 60)
        print("5️⃣  命名範圍")
        print("=" * 60)
        
        defined_names = wb.defined_names
        if defined_names and len(defined_names.definedName) > 0:
            print(f"找到 {len(defined_names.definedName)} 個命名範圍:")
            for name in list(defined_names.definedName)[:20]:
                print(f"  {name.name}: {name.value}")
            if len(defined_names.definedName) > 20:
                print(f"  ... 還有 {len(defined_names.definedName) - 20} 個")
        else:
            print("此工作簿沒有定義命名範圍")
        
        # 6. VBA 巨集檢查
        print("\n" + "=" * 60)
        print("6️⃣  VBA 巨集檢查")
        print("=" * 60)
        
        if wb.vba_archive:
            print("✅ 此檔案包含 VBA 巨集")
            print("   (詳細 VBA 分析需要額外的 python-vba 庫)")
        else:
            print("ℹ️  此檔案不含 VBA 巨集")
        
        # 7. 匯出結果
        print("\n" + "=" * 60)
        print("7️⃣  匯出分析結果")
        print("=" * 60)
        
        output_dir = Path('/workspaces/RM_Tools/finmod_copilot/output')
        output_dir.mkdir(exist_ok=True)
        
        stats = {
            'filename': excel_file.name,
            'file_size_kb': round(excel_file.stat().st_size / 1024, 2),
            'sheets': wb.sheetnames,
            'total_formulas': len(all_formulas),
            'formulas_by_sheet': {k: len(v) for k, v in formulas_by_sheet.items()},
            'function_usage': dict(sorted(function_usage.items(), key=lambda x: x[1], reverse=True)[:20]),
            'reference_stats': {
                'local_references': local_refs,
                'range_references': range_refs,
                'cross_sheet_references': sheet_refs
            },
            'named_ranges': len(defined_names.definedName) if defined_names else 0,
            'has_vba': wb.vba_archive is not None
        }
        
        stats_file = output_dir / 'margin_call_stats.json'
        with open(stats_file, 'w', encoding='utf-8') as f:
            json.dump(stats, f, indent=2, ensure_ascii=False)
        print(f"✅ 統計資訊已匯出: {stats_file}")
        
        # 匯出所有公式清單
        formulas_file = output_dir / 'margin_call_formulas.txt'
        with open(formulas_file, 'w', encoding='utf-8') as f:
            f.write(f"Margin Call 表格公式清單\n")
            f.write(f"檔案: {excel_file.name}\n")
            f.write(f"總公式數: {len(all_formulas)}\n")
            f.write("=" * 80 + "\n\n")
            
            for sheet, cell, formula in all_formulas:
                f.write(f"{sheet}!{cell}\t{formula}\n")
        print(f"✅ 公式清單已匯出: {formulas_file}")
        
        # 匯出函數使用報告
        functions_file = output_dir / 'margin_call_functions.txt'
        with open(functions_file, 'w', encoding='utf-8') as f:
            f.write(f"Margin Call 表格函數使用報告\n")
            f.write("=" * 80 + "\n\n")
            for func, count in sorted(function_usage.items(), key=lambda x: x[1], reverse=True):
                f.write(f"{func:<20} {count:>5} 次\n")
        print(f"✅ 函數報告已匯出: {functions_file}")
        
        print("\n" + "=" * 60)
        print("✅ 解析完成! (完全不依賴 LLM)")
        print("=" * 60)
        print(f"\n📁 輸出目錄: {output_dir}")
        print(f"   - {stats_file.name}")
        print(f"   - {formulas_file.name}")
        print(f"   - {functions_file.name}")
        
        wb.close()
        
    except Exception as e:
        print(f"\n❌ 解析過程發生錯誤: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    print("🔍 Margin Call 表格解析工具 (無 LLM 版本)")
    print("=" * 60)
    print()
    analyze_with_openpyxl()
