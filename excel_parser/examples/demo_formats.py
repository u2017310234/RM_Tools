#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
演示如何使用 Excel Parser 的多种输出格式
"""

import json
import pandas as pd
from collections import defaultdict
import re


def demo_tables_by_row(json_file, sheet_name='Sheet1'):
    """演示 tables_by_row 格式的使用"""
    print("=" * 70)
    print("📊 示例 1: 使用 tables_by_row 进行数据分析")
    print("=" * 70)
    
    # 加载数据
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    tables = data['tables_by_row'][sheet_name]
    
    # 转换为 DataFrame
    sorted_rows = sorted(tables.items(), key=lambda x: int(x[0].split('_')[1]))
    df_data = [row[1] for row in sorted_rows]
    df = pd.DataFrame(df_data)
    
    print(f"\n✓ 成功加载 DataFrame: {df.shape[0]} 行 x {df.shape[1]} 列")
    print(f"\n前5行数据:")
    print(df.head())
    
    print(f"\n数据类型:")
    print(df.dtypes)
    
    print(f"\n非空值统计:")
    print(df.count())
    
    return df


def demo_formulas_by_column(json_file, sheet_name='Sheet1'):
    """演示 formulas_by_column 格式的使用"""
    print("\n" + "=" * 70)
    print("🔍 示例 2: 使用 formulas_by_column 提取公式逻辑")
    print("=" * 70)
    
    # 加载数据
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    formulas = data['formulas_by_column'][sheet_name]
    
    # 统计每列的公式数量
    print("\n列公式统计:")
    for col, items in sorted(formulas.items()):
        formula_count = sum(1 for item in items if item['type'] == 'formula')
        value_count = len(items) - formula_count
        if formula_count > 0:
            print(f"  列 {col}: {formula_count} 个公式, {value_count} 个值")
    
    # 提取公式模式
    print("\n公式模式分析:")
    patterns = defaultdict(list)
    
    for col, items in formulas.items():
        for item in items:
            if item['type'] == 'formula':
                # 提取模式（数字替换为 N）
                pattern = re.sub(r'\d+', 'N', item['value'])
                patterns[pattern].append((col, item['row']))
    
    # 显示重复模式
    for pattern, locations in patterns.items():
        if len(locations) > 1:  # 至少出现2次
            print(f"\n  模式: {pattern}")
            print(f"  出现次数: {len(locations)}")
            print(f"  位置: {locations[:5]}{'...' if len(locations) > 5 else ''}")
    
    # 提取表头
    print("\n表头识别:")
    headers = {}
    for col, items in formulas.items():
        if items and items[0]['type'] == 'string':
            headers[col] = items[0]['value']
    
    if headers:
        print(f"  {headers}")
    else:
        print("  (未检测到表头)")
    
    return patterns


def demo_compact_view(json_file, sheet_name='Sheet1'):
    """演示 compact_view 格式的使用"""
    print("\n" + "=" * 70)
    print("⚡ 示例 3: 使用 compact_view 快速预览")
    print("=" * 70)
    
    # 加载数据
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    compact = data['compact_view'][sheet_name]
    
    # 基本信息
    print(f"\n表格规模:")
    print(f"  行数: {compact['dimensions']['rows']}")
    print(f"  列数: {compact['dimensions']['cols']}")
    print(f"  总单元格: {compact['dimensions']['rows'] * compact['dimensions']['cols']}")
    
    # 表头
    print(f"\n表头:")
    print(f"  {compact['header'][:10]}{'...' if len(compact['header']) > 10 else ''}")
    
    # 样本数据
    print(f"\n前3行数据样本:")
    for idx, row in enumerate(compact['sample_rows'][:3], 1):
        display_row = row[:8] + ['...'] if len(row) > 8 else row
        print(f"  行{idx}: {display_row}")
    
    # 公式统计
    summary = compact['formula_summary']
    print(f"\n公式统计:")
    print(f"  总公式数: {summary['total']}")
    print(f"  唯一模式数: {summary['unique_patterns']}")
    
    if summary['by_column']:
        # 找出公式最多的列
        max_col = max(summary['by_column'].items(), key=lambda x: x[1])
        print(f"  公式最多的列: {max_col[0]} ({max_col[1]} 个)")
        
        # 公式密度
        total_cells = compact['dimensions']['rows'] * compact['dimensions']['cols']
        formula_density = (summary['total'] / total_cells) * 100
        print(f"  公式密度: {formula_density:.2f}%")
        
        # 判断表格类型
        if formula_density > 10:
            table_type = "计算密集型"
        elif formula_density > 5:
            table_type = "混合型"
        else:
            table_type = "数据存储型"
        
        print(f"  表格类型: {table_type}")
    
    return compact


def demo_combined_usage(json_file, sheet_name='Sheet1'):
    """演示组合使用多种格式"""
    print("\n" + "=" * 70)
    print("🎯 示例 4: 组合使用（智能决策）")
    print("=" * 70)
    
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 第一步：用 compact_view 快速判断表格类型
    compact = data['compact_view'][sheet_name]
    formula_count = compact['formula_summary']['total']
    total_cells = compact['dimensions']['rows'] * compact['dimensions']['cols']
    formula_ratio = formula_count / total_cells if total_cells > 0 else 0
    
    print(f"\n步骤 1: 快速分析（compact_view）")
    print(f"  表格有 {formula_count} 个公式，占比 {formula_ratio*100:.1f}%")
    
    # 第二步：根据类型选择合适的处理方式
    if formula_ratio > 0.1:
        print(f"\n步骤 2: 检测到计算密集型表格，提取公式逻辑...")
        formulas = data['formulas_by_column'][sheet_name]
        
        # 统计公式
        formula_list = []
        for col, items in formulas.items():
            for item in items:
                if item['type'] == 'formula':
                    formula_list.append(item['value'])
        
        print(f"  提取到 {len(formula_list)} 个公式")
        print(f"  示例公式:")
        for f in formula_list[:3]:
            print(f"    {f}")
        
        print(f"\n  建议: 使用 formulas_by_column 进行逻辑分析和代码生成")
        
    else:
        print(f"\n步骤 2: 检测到数据存储型表格，加载数据...")
        tables = data['tables_by_row'][sheet_name]
        row_count = len(tables)
        
        print(f"  加载 {row_count} 行数据")
        print(f"\n  建议: 使用 tables_by_row 进行数据分析")
    
    # 第三步：生成处理建议
    print(f"\n步骤 3: 处理建议")
    
    if formula_ratio > 0.1:
        print("""
  推荐工作流:
  1. 使用 compact_view 了解整体结构
  2. 使用 formulas_by_column 提取公式模式
  3. 分析公式依赖关系（dependencies）
  4. 生成 Python 函数（第二阶段）
        """)
    else:
        print("""
  推荐工作流:
  1. 使用 tables_by_row 转换为 DataFrame
  2. 进行数据清洗和转换
  3. 统计分析或数据可视化
  4. 导出到数据库或其他格式
        """)


def main():
    """主函数"""
    import sys
    
    # 检查命令行参数
    if len(sys.argv) < 2:
        json_file = 'output/margin_call_new.json'
        print(f"使用默认文件: {json_file}")
    else:
        json_file = sys.argv[1]
    
    sheet_name = sys.argv[2] if len(sys.argv) > 2 else 'Sheet1'
    
    try:
        # 运行所有示例
        demo_tables_by_row(json_file, sheet_name)
        demo_formulas_by_column(json_file, sheet_name)
        demo_compact_view(json_file, sheet_name)
        demo_combined_usage(json_file, sheet_name)
        
        print("\n" + "=" * 70)
        print("✅ 所有示例运行完成！")
        print("=" * 70)
        print("\n💡 提示:")
        print("  - 查看 FORMAT_GUIDE.md 了解更多用法")
        print("  - 根据实际需求选择合适的格式")
        print("  - 可以组合使用多种格式获得最佳效果")
        print()
        
    except FileNotFoundError:
        print(f"❌ 错误: 找不到文件 {json_file}")
        print("\n用法:")
        print(f"  python {sys.argv[0]} <json_file> [sheet_name]")
        print("\n示例:")
        print(f"  python {sys.argv[0]} output/margin_call_new.json Sheet1")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
