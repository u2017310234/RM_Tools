#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工作簿对比核心引擎
"""

import openpyxl
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional

class WorkbookComparator:
    """工作簿对比器"""
    
    def __init__(self, old_file: str, new_file: str):
        """
        初始化对比器
        
        Args:
            old_file: 旧工作簿文件路径
            new_file: 新工作簿文件路径
        """
        self.old_file = Path(old_file)
        self.new_file = Path(new_file)
        self.old_wb = None
        self.new_wb = None
        
    def load_workbooks(self) -> bool:
        """
        加载工作簿
        
        Returns:
            bool: 加载成功返回True，失败返回False
        """
        try:
            print("加载旧工作簿...")
            self.old_wb = openpyxl.load_workbook(self.old_file, data_only=False)
            
            print("加载新工作簿...")
            self.new_wb = openpyxl.load_workbook(self.new_file, data_only=False)
            
            return True
        except Exception as e:
            print(f"加载工作簿失败: {str(e)}")
            return False
    
    def compare(self) -> List[Dict[str, Any]]:
        """
        执行工作簿对比
        
        Returns:
            List[Dict]: 差异列表
        """
        if not self.load_workbooks():
            return []
        
        differences = []
        
        # 获取工作表数量
        old_sheet_count = len(self.old_wb.sheetnames)
        new_sheet_count = len(self.new_wb.sheetnames)
        
        # 对比共有的工作表
        sheet_count = min(old_sheet_count, new_sheet_count)
        
        print(f"对比 {sheet_count} 个工作表...")
        
        for sheet_index in range(sheet_count):
            old_sheet_name = self.old_wb.sheetnames[sheet_index]
            new_sheet_name = self.new_wb.sheetnames[sheet_index]
            
            print(f"正在对比第 {sheet_index + 1} 个工作表: {old_sheet_name} vs {new_sheet_name}")
            
            old_sheet = self.old_wb[old_sheet_name]
            new_sheet = self.new_wb[new_sheet_name]
            
            # 对比工作表
            sheet_diffs = self._compare_sheets(old_sheet, new_sheet, sheet_index + 1)
            differences.extend(sheet_diffs)
        
        # 如果工作表数量不同，记录信息
        if old_sheet_count != new_sheet_count:
            print(f"注意: 工作表数量不同 (旧:{old_sheet_count}, 新:{new_sheet_count})")
        
        return differences
    
    def _compare_sheets(self, old_sheet, new_sheet, sheet_number: int) -> List[Dict[str, Any]]:
        """
        对比两个工作表
        
        Args:
            old_sheet: 旧工作表
            new_sheet: 新工作表
            sheet_number: 工作表序号
            
        Returns:
            List[Dict]: 差异列表
        """
        differences = []
        
        # 获取已使用区域
        old_used_range = self._get_used_range(old_sheet)
        new_used_range = self._get_used_range(new_sheet)
        
        # 合并两个区域，确保对比所有可能的单元格
        all_cells = set()
        
        if old_used_range:
            for row in range(old_used_range[0], old_used_range[2] + 1):
                for col in range(old_used_range[1], old_used_range[3] + 1):
                    all_cells.add((row, col))
        
        if new_used_range:
            for row in range(new_used_range[0], new_used_range[2] + 1):
                for col in range(new_used_range[1], new_used_range[3] + 1):
                    all_cells.add((row, col))
        
        # 对比每个单元格
        for row, col in all_cells:
            old_cell = old_sheet.cell(row=row, column=col)
            new_cell = new_sheet.cell(row=row, column=col)
            
            # 对比单元格内容
            cell_diff = self._compare_cells(old_cell, new_cell, sheet_number)
            if cell_diff:
                differences.append(cell_diff)
        
        return differences
    
    def _get_used_range(self, sheet) -> Optional[Tuple[int, int, int, int]]:
        """
        获取工作表的已使用区域
        
        Args:
            sheet: 工作表对象
            
        Returns:
            Tuple: (min_row, min_col, max_row, max_col) 或 None
        """
        try:
            if sheet.max_row == 1 and sheet.max_column == 1:
                # 检查是否真的有内容
                cell = sheet.cell(1, 1)
                if cell.value is None and cell.data_type == 'n':
                    return None
            
            return (sheet.min_row, sheet.min_column, sheet.max_row, sheet.max_column)
        except:
            return None
    
    def _compare_cells(self, old_cell, new_cell, sheet_number: int) -> Optional[Dict[str, Any]]:
        """
        对比两个单元格
        
        Args:
            old_cell: 旧单元格
            new_cell: 新单元格
            sheet_number: 工作表序号
            
        Returns:
            Dict: 差异信息，如果没有差异则返回None
        """
        # 获取单元格位置
        cell_address = old_cell.coordinate
        
        # 获取值和公式
        old_value = old_cell.value
        new_value = new_cell.value
        
        old_formula = None
        new_formula = None
        
        # 检查是否为公式
        if hasattr(old_cell, 'data_type') and old_cell.data_type == 'f':
            old_formula = old_cell.value if isinstance(old_cell.value, str) and old_cell.value.startswith('=') else None
        if hasattr(new_cell, 'data_type') and new_cell.data_type == 'f':
            new_formula = new_cell.value if isinstance(new_cell.value, str) and new_cell.value.startswith('=') else None
        
        # 处理空值
        old_display = self._format_cell_value(old_value) if old_value is not None else ""
        new_display = self._format_cell_value(new_value) if new_value is not None else ""
        
        # 如果都为空，不记录差异
        if not old_display and not new_display:
            return None
        
        # 检查公式差异
        if old_formula != new_formula:
            if old_formula or new_formula:
                return {
                    'sheet_number': sheet_number,
                    'sheet_name': old_cell.parent.title,
                    'cell_address': cell_address,
                    'old_value': old_formula or old_display,
                    'new_value': new_formula or new_display,
                    'type': '公式'
                }
        
        # 检查数值差异
        if old_display != new_display:
            return {
                'sheet_number': sheet_number,
                'sheet_name': old_cell.parent.title,
                'cell_address': cell_address,
                'old_value': old_display,
                'new_value': new_display,
                'type': '数值'
            }
        
        return None
    
    def _format_cell_value(self, value) -> str:
        """
        格式化单元格值
        
        Args:
            value: 单元格值
            
        Returns:
            str: 格式化后的字符串
        """
        if value is None:
            return ""
        elif isinstance(value, (int, float)):
            # 保持数字精度
            if isinstance(value, float) and value.is_integer():
                return str(int(value))
            return str(value)
        else:
            return str(value)
    
    def close(self):
        """关闭工作簿"""
        if self.old_wb:
            self.old_wb.close()
        if self.new_wb:
            self.new_wb.close()
