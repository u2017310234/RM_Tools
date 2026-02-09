#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
上下文重组器 - 将 excel_parser 的输出重组为适合 LLM 的格式
"""

from typing import Dict, Any


class ContextReorganizer:
    """
    重組上下文：以優化格式為主，原格式為輔
    
    設計理念:
    - formulas_by_column 作為主要數據源（用於邏輯提取）
    - compact_view 提供快速概覽
    - tables_by_row 提供數據樣本
    - 原格式作為備用參考（僅在需要時查詢）
    """
    
    @staticmethod
    def reorganize(full_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        重組上下文數據
        
        Args:
            full_context: excel_parser 的完整輸出
            
        Returns:
            重組後的上下文，分為三個層級：
            - primary: 主要數據源（LLM 優先使用）
            - auxiliary: 輔助數據源
            - reference: 原始數據（僅供參考）
        """
        reorganized = {
            # ===== 第一層：主要數據源（LLM 優先使用）=====
            "primary": {
                # 公式按列組織 - 用於邏輯提取和模式識別
                "formulas_by_column": full_context.get('formulas_by_column', {}),
                
                # 緊湊視圖 - 快速理解表格結構
                "compact_view": full_context.get('compact_view', {}),
            },
            
            # ===== 第二層：輔助數據源 =====
            "auxiliary": {
                # 數據按行組織 - 用於理解數據內容
                "tables_by_row": full_context.get('tables_by_row', {}),
                
                # 元數據
                "metadata": full_context.get('metadata', {}),
                
                # 工作簿結構
                "workbook_structure": full_context.get('workbook_structure', {}),
                
                # 命名範圍
                "named_ranges": full_context.get('named_ranges', {}),
                
                # VBA 代碼
                "vba_code": full_context.get('vba_code', {}),
                
                # 檢測到的模式
                "patterns": full_context.get('patterns', []),
                
                # 數據流分析
                "data_flow": full_context.get('data_flow', []),
            },
            
            # ===== 第三層：原始數據（僅供參考）=====
            # 當 LLM 對優化格式的理解有困難或有歧義時，才查詢這些數據
            "reference": {
                "cell_values": full_context.get('cell_values', {}),
                "cell_formulas": full_context.get('cell_formulas', {}),
                "dependencies": full_context.get('dependencies', {}),
                "calculation_order": full_context.get('calculation_order', []),
                "table_structure": full_context.get('table_structure', {}),
            },
            
            # ===== 其他信息 =====
            "external_links": full_context.get('external_links', []),
            "conditional_formatting": full_context.get('conditional_formatting', []),
            "data_validation": full_context.get('data_validation', []),
        }
        
        return reorganized
    
    @staticmethod
    def extract_statistics(reorganized_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        提取統計信息
        
        Args:
            reorganized_context: 重組後的上下文
            
        Returns:
            統計信息字典
        """
        stats = {
            "sheets": {},
            "total_formulas": 0,
            "total_cells": 0,
            "formula_density": 0.0,
        }
        
        # 從 compact_view 提取統計
        compact = reorganized_context['primary']['compact_view']
        for sheet, info in compact.items():
            dims = info['dimensions']
            formula_summary = info['formula_summary']
            
            total_cells = dims['rows'] * dims['cols']
            formula_count = formula_summary['total']
            
            stats['sheets'][sheet] = {
                "rows": dims['rows'],
                "cols": dims['cols'],
                "total_cells": total_cells,
                "formulas": formula_count,
                "formula_density": (formula_count / total_cells * 100) if total_cells > 0 else 0,
                "unique_patterns": formula_summary['unique_patterns'],
            }
            
            stats['total_formulas'] += formula_count
            stats['total_cells'] += total_cells
        
        if stats['total_cells'] > 0:
            stats['formula_density'] = stats['total_formulas'] / stats['total_cells'] * 100
        
        return stats
    
    @staticmethod
    def get_formula_patterns(reorganized_context: Dict[str, Any], sheet_name: str = None) -> Dict[str, Any]:
        """
        從 formulas_by_column 提取公式模式
        
        Args:
            reorganized_context: 重組後的上下文
            sheet_name: 工作表名稱（None 表示所有工作表）
            
        Returns:
            公式模式字典
        """
        import re
        from collections import defaultdict
        
        formulas_by_col = reorganized_context['primary']['formulas_by_column']
        
        if sheet_name:
            sheets_to_process = {sheet_name: formulas_by_col.get(sheet_name, {})}
        else:
            sheets_to_process = formulas_by_col
        
        patterns = defaultdict(list)
        
        for sheet, columns in sheets_to_process.items():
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
        
        return dict(patterns)
    
    @staticmethod
    def needs_reference_data(issue_type: str) -> bool:
        """
        判斷是否需要查詢原始數據
        
        Args:
            issue_type: 問題類型
            
        Returns:
            是否需要原始數據
        """
        # 需要原始數據的場景
        reference_scenarios = {
            "ambiguous_formula",      # 公式含義不明確
            "complex_dependency",      # 復雜依賴關係
            "circular_reference",      # 循環引用
            "cross_sheet_reference",   # 跨表引用
            "detailed_calculation",    # 需要詳細計算過程
        }
        
        return issue_type in reference_scenarios


def demo():
    """演示用法"""
    import json
    
    # 加載完整上下文
    with open('output/margin_call_new.json', 'r', encoding='utf-8') as f:
        full_context = json.load(f)
    
    # 重組上下文
    reorganizer = ContextReorganizer()
    reorganized = reorganizer.reorganize(full_context)
    
    # 提取統計
    stats = reorganizer.extract_statistics(reorganized)
    
    print("=" * 70)
    print("上下文重組示例")
    print("=" * 70)
    
    print("\n主要數據源:")
    print(f"  - formulas_by_column: {len(reorganized['primary']['formulas_by_column'])} 個工作表")
    print(f"  - compact_view: {len(reorganized['primary']['compact_view'])} 個工作表")
    
    print("\n統計信息:")
    for sheet, info in stats['sheets'].items():
        print(f"  工作表 '{sheet}':")
        print(f"    - 規模: {info['rows']} 行 x {info['cols']} 列")
        print(f"    - 公式數: {info['formulas']}")
        print(f"    - 公式密度: {info['formula_density']:.2f}%")
    
    # 提取公式模式
    patterns = reorganizer.get_formula_patterns(reorganized)
    print(f"\n公式模式: {len(patterns)} 種")
    for pattern, locations in list(patterns.items())[:3]:
        print(f"  {pattern}: {len(locations)} 次")


if __name__ == '__main__':
    demo()
