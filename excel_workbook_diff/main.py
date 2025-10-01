#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Excel/WPS 工作簿差异对比工具
主程序入口
"""

import os
import sys
from datetime import datetime
from pathlib import Path
from workbook_comparator import WorkbookComparator
from report_generator import ReportGenerator
from utils import validate_files, create_backup
from platform_adapter import PlatformAdapter

def main():
    """主程序入口"""
    # 初始化平台适配器
    adapter = PlatformAdapter()
    adapter.setup_environment()
    
    print("=== Excel/WPS 工作簿差异对比工具 ===")
    print()
    
    # 显示平台兼容性信息
    if '--check-platform' in sys.argv:
        adapter.print_compatibility_report()
        return True
    
    # 获取输入文件路径
    if len(sys.argv) >= 3:
        old_file = adapter.normalize_file_path(sys.argv[1])
        new_file = adapter.normalize_file_path(sys.argv[2])
    else:
        print("请输入要对比的文件路径:")
        old_file = adapter.normalize_file_path(input("旧工作簿路径: ").strip())
        new_file = adapter.normalize_file_path(input("新工作簿路径: ").strip())
    
    # 验证文件权限
    if not adapter.validate_file_permissions(old_file):
        print(f"错误: 无法访问旧工作簿文件: {old_file}")
        return False
    
    if not adapter.validate_file_permissions(new_file):
        print(f"错误: 无法访问新工作簿文件: {new_file}")
        return False
    
    # 验证文件
    if not validate_files(old_file, new_file):
        print("文件验证失败，程序退出")
        return False
    
    try:
        print(f"开始对比工作簿...")
        print(f"旧工作簿: {old_file}")
        print(f"新工作簿: {new_file}")
        print("-" * 50)
        
        # 初始化对比器
        comparator = WorkbookComparator(old_file, new_file)
        
        # 执行对比
        differences = comparator.compare()
        
        # 生成报告
        report_gen = ReportGenerator(old_file, new_file, differences)
        
        # 创建输出目录
        output_dir = Path(new_file).parent / "diff_reports"
        output_dir.mkdir(exist_ok=True)
        
        # 生成各种格式的报告
        report_files = report_gen.generate_all_reports(output_dir)
        
        # 在新工作簿中添加高亮和报告表
        highlighted_file = report_gen.create_highlighted_workbook(output_dir)
        
        # 显示结果
        print("\n" + "=" * 50)
        print("对比完成！")
        print(f"总计发现 {len(differences)} 个差异")
        
        # 按类型统计
        value_diffs = sum(1 for d in differences if d['type'] == '数值')
        formula_diffs = sum(1 for d in differences if d['type'] == '公式')
        
        print(f"  数值差异: {value_diffs} 个")
        print(f"  公式差异: {formula_diffs} 个")
        print()
        
        print("生成的报告文件:")
        for file_path in report_files:
            print(f"  - {file_path}")
        if highlighted_file:
            print(f"  - {highlighted_file} (带高亮的新工作簿)")
        
        print(f"\n报告存储在: {output_dir}")
        
        return True
        
    except Exception as e:
        print(f"对比过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
