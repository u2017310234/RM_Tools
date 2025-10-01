#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报告生成器
"""

import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import shutil

class ReportGenerator:
    """报告生成器"""
    
    def __init__(self, old_file: str, new_file: str, differences: List[Dict[str, Any]]):
        """
        初始化报告生成器
        
        Args:
            old_file: 旧工作簿文件路径
            new_file: 新工作簿文件路径
            differences: 差异列表
        """
        self.old_file = Path(old_file)
        self.new_file = Path(new_file)
        self.differences = differences
        self.timestamp = datetime.now()
        
    def generate_all_reports(self, output_dir: Path) -> List[Path]:
        """
        生成所有格式的报告
        
        Args:
            output_dir: 输出目录
            
        Returns:
            List[Path]: 生成的报告文件路径列表
        """
        report_files = []
        
        # 生成TXT报告
        txt_report = self.generate_txt_report(output_dir)
        if txt_report:
            report_files.append(txt_report)
        
        return report_files
    
    def generate_txt_report(self, output_dir: Path) -> Path:
        """
        生成TXT格式报告
        
        Args:
            output_dir: 输出目录
            
        Returns:
            Path: 生成的TXT文件路径
        """
        # 统计差异
        value_diffs = [d for d in self.differences if d['type'] == '数值']
        formula_diffs = [d for d in self.differences if d['type'] == '公式']
        
        # 生成报告内容
        report_content = []
        report_content.append("=" * 60)
        report_content.append("Excel/WPS 工作簿差异对比报告")
        report_content.append("=" * 60)
        report_content.append("")
        
        # 基本信息
        report_content.append("基本信息:")
        report_content.append(f"  旧工作簿: {self.old_file.name}")
        report_content.append(f"  新工作簿: {self.new_file.name}")
        report_content.append(f"  生成时间: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        report_content.append("")
        
        # 汇总统计
        report_content.append("汇总统计:")
        report_content.append(f"  总差异数量: {len(self.differences)}")
        report_content.append(f"  数值差异: {len(value_diffs)}")
        report_content.append(f"  公式差异: {len(formula_diffs)}")
        report_content.append("")
        
        # 数值差异详情
        if value_diffs:
            report_content.append("=" * 30 + " 数值差异 " + "=" * 30)
            for diff in value_diffs:
                sheet_info = f"第{diff['sheet_number']}表"
                report_content.append(f"{sheet_info} {diff['cell_address']}: [{diff['old_value']}] -> [{diff['new_value']}]")
            report_content.append("")
        
        # 公式差异详情
        if formula_diffs:
            report_content.append("=" * 30 + " 公式差异 " + "=" * 30)
            for diff in formula_diffs:
                sheet_info = f"第{diff['sheet_number']}表"
                report_content.append(f"{sheet_info} {diff['cell_address']}: [{diff['old_value']}] -> [{diff['new_value']}]")
            report_content.append("")
        
        # 如果没有差异
        if not self.differences:
            report_content.append("未发现任何差异。")
            report_content.append("")
        
        report_content.append("=" * 60)
        report_content.append("报告结束")
        
        # 保存到文件
        txt_file = output_dir / f"diff_report_{self.timestamp.strftime('%Y%m%d_%H%M%S')}.txt"
        with open(txt_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_content))
        
        return txt_file
    
    def create_highlighted_workbook(self, output_dir: Path) -> Path:
        """
        创建带高亮和报告表的新工作簿
        
        Args:
            output_dir: 输出目录
            
        Returns:
            Path: 生成的工作簿文件路径
        """
        try:
            # 复制新工作簿
            highlighted_file = output_dir / f"highlighted_{self.new_file.name}"
            shutil.copy2(self.new_file, highlighted_file)
            
            # 打开复制的工作簿
            wb = openpyxl.load_workbook(highlighted_file)
            
            # 添加高亮
            self._add_highlighting(wb)
            
            # 添加Diff表
            self._add_diff_sheet(wb)
            
            # 添加Report表
            self._add_report_sheet(wb)
            
            # 保存
            wb.save(highlighted_file)
            wb.close()
            
            return highlighted_file
            
        except Exception as e:
            print(f"创建高亮工作簿失败: {str(e)}")
            return None
    
    def _add_highlighting(self, wb):
        """
        在工作簿中添加高亮
        
        Args:
            wb: 工作簿对象
        """
        # 定义样式
        value_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")  # 浅绿色
        formula_fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")  # 黄色
        
        # 按工作表分组差异
        sheet_diffs = {}
        for diff in self.differences:
            sheet_num = diff['sheet_number']
            if sheet_num not in sheet_diffs:
                sheet_diffs[sheet_num] = []
            sheet_diffs[sheet_num].append(diff)
        
        # 为每个工作表添加高亮
        for sheet_num, diffs in sheet_diffs.items():
            if sheet_num <= len(wb.sheetnames):
                sheet = wb.worksheets[sheet_num - 1]
                
                for diff in diffs:
                    try:
                        cell = sheet[diff['cell_address']]
                        if diff['type'] == '数值':
                            cell.fill = value_fill
                        elif diff['type'] == '公式':
                            cell.fill = formula_fill
                    except:
                        continue
    
    def _add_diff_sheet(self, wb):
        """
        添加Diff表（差异明细表）
        
        Args:
            wb: 工作簿对象
        """
        # 创建新工作表
        diff_sheet = wb.create_sheet("Diff表", 0)
        
        # 设置表头
        headers = ["工作表序号", "工作表名称", "单元格位置", "旧值", "新值", "差异类型"]
        for col, header in enumerate(headers, 1):
            cell = diff_sheet.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal="center")
            cell.fill = PatternFill(start_color="D9D9D9", end_color="D9D9D9", fill_type="solid")
        
        # 填入数据
        for row, diff in enumerate(self.differences, 2):
            diff_sheet.cell(row=row, column=1, value=diff['sheet_number'])
            diff_sheet.cell(row=row, column=2, value=diff['sheet_name'])
            diff_sheet.cell(row=row, column=3, value=diff['cell_address'])
            diff_sheet.cell(row=row, column=4, value=diff['old_value'])
            diff_sheet.cell(row=row, column=5, value=diff['new_value'])
            diff_sheet.cell(row=row, column=6, value=diff['type'])
        
        # 自动调整列宽
        for col in range(1, len(headers) + 1):
            column_letter = get_column_letter(col)
            max_length = 0
            for row in diff_sheet[column_letter]:
                if row.value:
                    max_length = max(max_length, len(str(row.value)))
            diff_sheet.column_dimensions[column_letter].width = min(max_length + 2, 50)
    
    def _add_report_sheet(self, wb):
        """
        添加Report表（差异汇总表）
        
        Args:
            wb: 工作簿对象
        """
        # 创建新工作表
        report_sheet = wb.create_sheet("Report表", 1)
        
        # 统计数据
        value_diffs = len([d for d in self.differences if d['type'] == '数值'])
        formula_diffs = len([d for d in self.differences if d['type'] == '公式'])
        
        # 按工作表统计
        sheet_stats = {}
        for diff in self.differences:
            sheet_num = diff['sheet_number']
            sheet_name = diff['sheet_name']
            if sheet_num not in sheet_stats:
                sheet_stats[sheet_num] = {
                    'name': sheet_name,
                    'value_count': 0,
                    'formula_count': 0
                }
            
            if diff['type'] == '数值':
                sheet_stats[sheet_num]['value_count'] += 1
            elif diff['type'] == '公式':
                sheet_stats[sheet_num]['formula_count'] += 1
        
        # 基本信息
        row = 1
        report_sheet.cell(row=row, column=1, value="对比报告汇总").font = Font(size=16, bold=True)
        
        row += 2
        report_sheet.cell(row=row, column=1, value="文件信息:")
        report_sheet.cell(row=row, column=1).font = Font(bold=True)
        
        row += 1
        report_sheet.cell(row=row, column=1, value="旧工作簿:")
        report_sheet.cell(row=row, column=2, value=self.old_file.name)
        
        row += 1
        report_sheet.cell(row=row, column=1, value="新工作簿:")
        report_sheet.cell(row=row, column=2, value=self.new_file.name)
        
        row += 1
        report_sheet.cell(row=row, column=1, value="生成时间:")
        report_sheet.cell(row=row, column=2, value=self.timestamp.strftime('%Y-%m-%d %H:%M:%S'))
        
        # 总体统计
        row += 2
        report_sheet.cell(row=row, column=1, value="总体统计:")
        report_sheet.cell(row=row, column=1).font = Font(bold=True)
        
        row += 1
        report_sheet.cell(row=row, column=1, value="总数值差异:")
        report_sheet.cell(row=row, column=2, value=value_diffs)
        
        row += 1
        report_sheet.cell(row=row, column=1, value="总公式差异:")
        report_sheet.cell(row=row, column=2, value=formula_diffs)
        
        row += 1
        report_sheet.cell(row=row, column=1, value="总差异数:")
        report_sheet.cell(row=row, column=2, value=len(self.differences))
        
        # 工作表统计
        if sheet_stats:
            row += 2
            report_sheet.cell(row=row, column=1, value="各工作表统计:")
            report_sheet.cell(row=row, column=1).font = Font(bold=True)
            
            # 表头
            row += 1
            headers = ["工作表序号", "工作表名称", "数值差异", "公式差异", "小计"]
            for col, header in enumerate(headers, 1):
                cell = report_sheet.cell(row=row, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="D9D9D9", end_color="D9D9D9", fill_type="solid")
            
            # 数据
            for sheet_num in sorted(sheet_stats.keys()):
                row += 1
                stats = sheet_stats[sheet_num]
                report_sheet.cell(row=row, column=1, value=sheet_num)
                report_sheet.cell(row=row, column=2, value=stats['name'])
                report_sheet.cell(row=row, column=3, value=stats['value_count'])
                report_sheet.cell(row=row, column=4, value=stats['formula_count'])
                report_sheet.cell(row=row, column=5, value=stats['value_count'] + stats['formula_count'])
        
        # 自动调整列宽
        for col in range(1, 6):
            column_letter = get_column_letter(col)
            max_length = 0
            for row in report_sheet[column_letter]:
                if row.value:
                    max_length = max(max_length, len(str(row.value)))
            report_sheet.column_dimensions[column_letter].width = min(max_length + 2, 30)
