#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建示例Excel文件用于测试
"""

import openpyxl
from pathlib import Path

def create_old_workbook():
    """创建旧版本工作簿"""
    wb = openpyxl.Workbook()
    
    # 第一个工作表 - 销售数据
    ws1 = wb.active
    ws1.title = "销售数据"
    
    # 表头
    ws1['A1'] = "产品名称"
    ws1['B1'] = "销售额"
    ws1['C1'] = "数量"
    ws1['D1'] = "单价"
    ws1['E1'] = "利润率"
    
    # 数据
    data = [
        ["产品A", 10000, 100, 100, "=B2*0.2"],
        ["产品B", 15000, 150, 100, "=B3*0.25"],
        ["产品C", 8000, 80, 100, "=B4*0.15"],
        ["产品D", 12000, 120, 100, "=B5*0.3"]
    ]
    
    for i, row in enumerate(data, 2):
        ws1[f'A{i}'] = row[0]
        ws1[f'B{i}'] = row[1]
        ws1[f'C{i}'] = row[2]
        ws1[f'D{i}'] = row[3]
        ws1[f'E{i}'] = row[4]
    
    # 总计行
    ws1['A6'] = "总计"
    ws1['B6'] = "=SUM(B2:B5)"
    ws1['C6'] = "=SUM(C2:C5)"
    
    # 第二个工作表 - 成本数据
    ws2 = wb.create_sheet("成本数据")
    
    ws2['A1'] = "项目"
    ws2['B1'] = "成本"
    ws2['C1'] = "预算"
    ws2['D1'] = "差异"
    
    cost_data = [
        ["原材料", 5000, 5500, "=C2-B2"],
        ["人工", 3000, 3200, "=C3-B3"],
        ["制造费用", 2000, 2100, "=C4-B4"]
    ]
    
    for i, row in enumerate(cost_data, 2):
        ws2[f'A{i}'] = row[0]
        ws2[f'B{i}'] = row[1]
        ws2[f'C{i}'] = row[2]
        ws2[f'D{i}'] = row[3]
    
    # 保存文件
    file_path = Path(__file__).parent / "old_workbook.xlsx"
    wb.save(file_path)
    wb.close()
    return file_path

def create_new_workbook():
    """创建新版本工作簿（包含一些差异）"""
    wb = openpyxl.Workbook()
    
    # 第一个工作表 - 销售数据
    ws1 = wb.active
    ws1.title = "销售数据"
    
    # 表头
    ws1['A1'] = "产品名称"
    ws1['B1'] = "销售额"
    ws1['C1'] = "数量"
    ws1['D1'] = "单价"
    ws1['E1'] = "利润率"
    
    # 数据（包含一些变化）
    data = [
        ["产品A", 12000, 120, 100, "=B2*0.2"],  # 销售额和数量变化
        ["产品B", 15000, 150, 100, "=B3*0.3"],   # 利润率公式变化
        ["产品C", 8500, 85, 100, "=B4*0.15"],    # 销售额和数量变化
        ["产品D", 12000, 120, 100, "=B5*0.3"]
    ]
    
    for i, row in enumerate(data, 2):
        ws1[f'A{i}'] = row[0]
        ws1[f'B{i}'] = row[1]
        ws1[f'C{i}'] = row[2]
        ws1[f'D{i}'] = row[3]
        ws1[f'E{i}'] = row[4]
    
    # 总计行 - 公式变化
    ws1['A6'] = "总计"
    ws1['B6'] = "=AVERAGE(B2:B5)"  # 从SUM改为AVERAGE
    ws1['C6'] = "=SUM(C2:C5)"
    
    # 第二个工作表 - 成本数据
    ws2 = wb.create_sheet("成本数据")
    
    ws2['A1'] = "项目"
    ws2['B1'] = "成本"
    ws2['C1'] = "预算"
    ws2['D1'] = "差异"
    
    cost_data = [
        ["原材料", 5200, 5500, "=C2-B2"],  # 成本变化
        ["人工", 3100, 3200, "=C3-B3"],    # 成本变化
        ["制造费用", 2000, 2100, "=C4-B4"],
        ["运输费用", 500, 600, "=C5-B5"]   # 新增行
    ]
    
    for i, row in enumerate(cost_data, 2):
        ws2[f'A{i}'] = row[0]
        ws2[f'B{i}'] = row[1]
        ws2[f'C{i}'] = row[2]
        ws2[f'D{i}'] = row[3]
    
    # 保存文件
    file_path = Path(__file__).parent / "new_workbook.xlsx"
    wb.save(file_path)
    wb.close()
    return file_path

def main():
    """创建示例文件"""
    print("创建示例Excel文件...")
    
    # 确保目录存在
    Path(__file__).parent.mkdir(exist_ok=True)
    
    old_file = create_old_workbook()
    new_file = create_new_workbook()
    
    print(f"已创建旧工作簿: {old_file}")
    print(f"已创建新工作簿: {new_file}")
    print()
    print("预期差异:")
    print("1. 第1表 B2: 10000 -> 12000 (数值差异)")
    print("2. 第1表 C2: 100 -> 120 (数值差异)")
    print("3. 第1表 E3: =B3*0.25 -> =B3*0.3 (公式差异)")
    print("4. 第1表 B4: 8000 -> 8500 (数值差异)")
    print("5. 第1表 C4: 80 -> 85 (数值差异)")
    print("6. 第1表 B6: =SUM(B2:B5) -> =AVERAGE(B2:B5) (公式差异)")
    print("7. 第2表 B2: 5000 -> 5200 (数值差异)")
    print("8. 第2表 B3: 3000 -> 3100 (数值差异)")
    print("9. 第2表新增一行数据 (运输费用)")

if __name__ == "__main__":
    main()
