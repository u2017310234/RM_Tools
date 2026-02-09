#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
解析 Margin Call.xlsm 文件

使用 FinMod-Copilot 工具分析 Excel 文件结构
"""

import sys
import os
from pathlib import Path

# 添加项目路径
sys.path.insert(0, '/workspaces/RM_Tools')

def main():
    print("=" * 80)
    print(" " * 20 + "Margin Call.xlsm 文件分析")
    print("=" * 80)
    print()
    
    # 检查文件是否存在
    file_path = Path("/workspaces/RM_Tools/Margin Call.xlsm")
    if not file_path.exists():
        print(f"❌ 错误：文件不存在 - {file_path}")
        return
    
    print(f"✓ 找到文件: {file_path.name}")
    print(f"  文件大小: {file_path.stat().st_size / 1024:.2f} KB")
    print()
    
    # 导入模块
    try:
        from finmod_copilot.core.excel_parser import ExcelParser
        from finmod_copilot.core.formula_parser import FormulaParser
        from finmod_copilot.core.vba_extractor import VBAExtractor
        from finmod_copilot.core.dependency_graph import DependencyGraph
        print("✓ 成功导入 FinMod-Copilot 模块")
        print()
    except ImportError as e:
        print(f"❌ 导入错误: {e}")
        print("请先安装依赖: pip install -r finmod_copilot/requirements.txt")
        return
    
    # 步骤 1: 解析 Excel 文件结构
    print("-" * 80)
    print("步骤 1: 解析 Excel 文件结构")
    print("-" * 80)
    
    try:
        parser = ExcelParser()
        structure = parser.parse(str(file_path))
        
        print(f"\n📊 工作簿信息:")
        print(f"  • 文件名: {structure.filename}")
        print(f"  • 工作表数量: {len(structure.sheets)}")
        print(f"  • 命名范围数量: {len(structure.named_ranges)}")
        print(f"  • 包含 VBA 宏: {'是' if structure.has_vba else '否'}")
        
        # 显示工作表详情
        print(f"\n📑 工作表列表:")
        for idx, (sheet_name, sheet_info) in enumerate(structure.sheets.items(), 1):
            print(f"  {idx}. {sheet_name}")
            print(f"     - 可见: {'是' if sheet_info.visible else '否'}")
            print(f"     - 行数: {sheet_info.max_row}")
            print(f"     - 列数: {sheet_info.max_col}")
            print(f"     - 单元格数: {len(sheet_info.cells)}")
            
            # 统计公式
            formula_count = sum(1 for cell in sheet_info.cells.values() if cell.formula)
            print(f"     - 公式数: {formula_count}")
        
        # 显示命名范围
        if structure.named_ranges:
            print(f"\n📌 命名范围:")
            for name, nr in list(structure.named_ranges.items())[:10]:
                print(f"  • {name}: {nr.address}")
            if len(structure.named_ranges) > 10:
                print(f"  ... 还有 {len(structure.named_ranges) - 10} 个命名范围")
        
    except Exception as e:
        print(f"❌ 解析错误: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 步骤 2: 分析公式
    print("\n" + "-" * 80)
    print("步骤 2: 分析公式")
    print("-" * 80)
    
    try:
        formulas = parser.get_formulas()
        print(f"\n📐 公式统计:")
        print(f"  • 总公式数: {len(formulas)}")
        
        # 按工作表统计
        formula_by_sheet = {}
        for cell in formulas:
            formula_by_sheet[cell.sheet_name] = formula_by_sheet.get(cell.sheet_name, 0) + 1
        
        print(f"\n  按工作表分布:")
        for sheet, count in sorted(formula_by_sheet.items(), key=lambda x: x[1], reverse=True):
            print(f"    • {sheet}: {count} 个公式")
        
        # 分析前10个公式
        print(f"\n📋 前 10 个公式示例:")
        formula_parser = FormulaParser()
        
        for i, cell in enumerate(formulas[:10], 1):
            parsed = formula_parser.parse(cell.formula)
            print(f"\n  {i}. 位置: {cell.sheet_name}!{cell.address}")
            print(f"     公式: {cell.formula[:80]}{'...' if len(cell.formula) > 80 else ''}")
            print(f"     类型: {parsed.formula_type.value}")
            print(f"     函数: {', '.join(parsed.functions[:5]) if parsed.functions else '无'}")
            print(f"     复杂度: {parsed.complexity_score}/100")
            
    except Exception as e:
        print(f"❌ 公式分析错误: {e}")
        import traceback
        traceback.print_exc()
    
    # 步骤 3: 提取 VBA 代码
    if structure.has_vba:
        print("\n" + "-" * 80)
        print("步骤 3: 提取 VBA 代码")
        print("-" * 80)
        
        try:
            vba_extractor = VBAExtractor()
            vba_structure = vba_extractor.extract(str(file_path))
            
            if vba_structure:
                print(f"\n🔧 VBA 结构:")
                print(f"  • 模块数量: {len(vba_structure.modules)}")
                print(f"  • 函数/过程数量: {len(vba_structure.functions)}")
                print(f"  • 入口点数量: {len(vba_structure.entry_points)}")
                print(f"  • 包含用户窗体: {'是' if vba_structure.has_userforms else '否'}")
                
                # 显示模块
                print(f"\n📦 VBA 模块:")
                for module_name, module in vba_structure.modules.items():
                    print(f"  • {module_name} ({module.module_type})")
                    print(f"    - 函数数: {len(module.functions)}")
                    print(f"    - 子过程数: {len(module.subroutines)}")
                
                # 显示前5个函数
                print(f"\n⚙️  前 5 个 VBA 函数:")
                for i, (func_name, func) in enumerate(list(vba_structure.functions.items())[:5], 1):
                    print(f"\n  {i}. {func.name} ({func.function_type})")
                    print(f"     参数: {', '.join(func.parameters) if func.parameters else '无'}")
                    print(f"     返回类型: {func.return_type or 'N/A'}")
                    print(f"     调用的函数: {', '.join(func.calls_functions[:3]) if func.calls_functions else '无'}")
                    print(f"     访问的单元格: {len(func.accesses_ranges)} 处")
                    print(f"     修改的单元格: {len(func.modifies_cells)} 处")
                
                # 识别业务逻辑函数
                business_funcs = vba_extractor.get_business_logic_functions(vba_structure)
                print(f"\n💼 业务逻辑函数: {len(business_funcs)} 个")
                for func in business_funcs[:5]:
                    print(f"  • {func.name}")
                
        except Exception as e:
            print(f"❌ VBA 提取错误: {e}")
            import traceback
            traceback.print_exc()
    
    # 步骤 4: 构建依赖关系图
    print("\n" + "-" * 80)
    print("步骤 4: 分析单元格依赖关系")
    print("-" * 80)
    
    try:
        print("\n⏳ 构建依赖关系图...")
        dep_graph = DependencyGraph(structure)
        dep_graph.build()
        
        stats = dep_graph.export_stats()
        print(f"\n🔗 依赖图统计:")
        print(f"  • 总节点数: {stats['total_cells']}")
        print(f"  • 公式单元格: {stats['formula_cells']}")
        print(f"  • 输入单元格: {stats['input_cells']}")
        print(f"  • 输出单元格: {stats['output_cells']}")
        print(f"  • 最大依赖层级: {stats['max_level']}")
        print(f"  • 平均依赖数: {stats['avg_dependencies']:.2f}")
        print(f"  • 最大依赖数: {stats['max_dependencies']}")
        print(f"  • 是否为 DAG: {'是' if stats['is_dag'] else '否（有循环依赖）'}")
        
        # 显示各层级的单元格数
        print(f"\n📊 按计算层级分布:")
        for level, count in sorted(stats['cells_per_level'].items())[:10]:
            print(f"  层级 {level}: {count} 个单元格")
        
    except Exception as e:
        print(f"❌ 依赖图构建错误: {e}")
        if "Circular" in str(e):
            print("  ⚠️  检测到循环依赖！这需要特殊处理。")
        import traceback
        traceback.print_exc()
    
    # 总结
    print("\n" + "=" * 80)
    print("分析完成！")
    print("=" * 80)
    print(f"""
📊 快速摘要:
  • 工作表: {len(structure.sheets)} 个
  • 公式: {len(formulas)} 个
  • VBA 模块: {len(vba_structure.modules) if structure.has_vba and vba_structure else 0} 个
  • VBA 函数: {len(vba_structure.functions) if structure.has_vba and vba_structure else 0} 个
  • 依赖层级: {stats.get('max_level', 'N/A')}

💡 下一步:
  1. 查看详细文档: cat finmod_copilot/本地使用指南.md
  2. 使用 Gemini 翻译公式: python parse_margin_call.py --translate
  3. 导出分析报告: python parse_margin_call.py --export
""")

if __name__ == "__main__":
    main()
