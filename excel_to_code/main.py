#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Excel to Code - 第二阶段：AI 智能语义化
从 excel_parser 生成的 JSON 进行智能分析，生成 Python 代码
"""

import argparse
from pathlib import Path
import sys
import json

# 添加當前目錄到路徑
sys.path.insert(0, str(Path(__file__).parent))

# from extractors.enhanced_extractor import EnhancedContextExtractor  # 暫時不用
from extractors.context_reorganizer import ContextReorganizer
from formatters.optimized_prompt_builder import OptimizedPromptBuilder
# from formatters.code_generator import CodeGenerator  # 待實現
import config


class ExcelToCodeConverter:
    """第二阶段：从 JSON 到 Python 代碼的智能轉換器"""
    
    def __init__(self, llm_provider: str = None):
        """
        初始化轉換器
        
        Args:
            llm_provider: LLM 提供商 (gemini, anthropic, openai)
        """
        self.llm_provider = llm_provider or config.LLM_PROVIDER
        self.context = None
        self.enhanced_context = None
        self.prompt = None
        self.generated_code = None
        
    def convert_from_json(self, json_file: str, output_file: str = None, 
                          generate_code: bool = False) -> dict:
        """
        從 excel_parser 生成的 JSON 進行轉換
        
        Args:
            json_file: excel_parser 輸出的 JSON 文件路徑
            output_file: 輸出的 Python 文件路徑
            generate_code: 是否調用 LLM 生成代碼（需要 API key）
        
        Returns:
            包含所有結果的字典
        """
        print("=" * 80)
        print("🤖 Excel to Code - 第二階段：AI 智能語義化")
        print("=" * 80)
        print()
        
        # Step 1: 加載第一階段的 JSON
        print("📂 步驟 1/4: 加載並重組 JSON 數據...")
        json_path = Path(json_file)
        if not json_path.exists():
            raise FileNotFoundError(f"JSON 文件不存在: {json_file}")
        
        with open(json_path, 'r', encoding='utf-8') as f:
            full_context = json.load(f)
        
        json_name = json_path.stem
        print(f"   ✓ 加載成功: {json_name}")
        
        # 重組上下文：以 formulas_by_column 為主，原格式為輔
        reorganizer = ContextReorganizer()
        self.context = reorganizer.reorganize(full_context)
        
        # 顯示數據統計
        stats = reorganizer.extract_statistics(self.context)
        print(f"\n   📊 數據統計:")
        print(f"      • 總單元格: {stats['total_cells']}")
        print(f"      • 總公式數: {stats['total_formulas']}")
        print(f"      • 公式密度: {stats['formula_density']:.2f}%")
        
        for sheet, info in stats['sheets'].items():
            print(f"      • 工作表 '{sheet}': {info['rows']} x {info['cols']} ({info['formulas']} 公式)")
        
        print(f"\n   ✓ 上下文重組完成（優先使用 formulas_by_column）")
        print()
        
        # Step 2: 智能分析（暫時跳過，使用重組後的上下文）
        print("🧠 步驟 2/4: 準備增強上下文...")
        # TODO: 將來可以添加額外的智能分析
        self.enhanced_context = self.context
        print(f"   ✓ 使用重組後的上下文（primary/auxiliary/reference 結構）")
        
        # 保存重組後的上下文
        reorganized_file = f"{config.CONTEXTS_DIR}/{json_name}_reorganized.json"
        with open(reorganized_file, 'w', encoding='utf-8') as f:
            json.dump(self.context, f, ensure_ascii=False, indent=2)
        print(f"   ✓ 重組上下文保存: {reorganized_file}")
        print()
        
        # Step 3: 構建 LLM Prompt（使用優化的 Prompt Builder）
        print("📝 步驟 3/4: 構建優化的 LLM Prompt...")
        builder = OptimizedPromptBuilder(self.context)  # 使用重組後的上下文
        prompt_file = f"{config.PROMPTS_DIR}/{json_name}_prompt.md"
        Path(prompt_file).parent.mkdir(parents=True, exist_ok=True)
        
        # 選擇焦點模式和工作表
        focus = "full"  # 可選: "full", "formulas", "data", "vba"
        sheet_name = None  # 可選: 指定某個工作表
        
        self.prompt = builder.save_prompt(prompt_file, focus=focus, sheet_name=sheet_name)
        print(f"   ✓ Prompt 保存: {prompt_file}")
        print(f"   ✓ Prompt 長度: {len(self.prompt)} 字符")
        print(f"   ✓ 焦點模式: {focus}")
        print()
        
        # Step 4: 生成代碼（可選）
        if generate_code:
            print("🤖 步驟 4/4: 調用 LLM 生成代碼...")
            print("⚠️  此功能需要配置 API key")
            print("提示: 你可以手動將 prompt 複製給 LLM，或配置 config.py 中的 API key")
            print()
            # TODO: 實現 LLM 調用
            self.generated_code = None
        else:
            print("⏭️  步驟 4/4: 跳過代碼生成（使用 --generate 啟用）")
            print()
        
        print()
        print("=" * 80)
        print("✅ 智能分析完成!")
        print("=" * 80)
        print()
        print("📁 輸出文件:")
        print(f"  - 重組上下文: {reorganized_file}")
        print(f"  - LLM Prompt: {prompt_file}")
        if output_file:
            print(f"  - 代碼: {output_file}")
        print()
        print("💡 下一步:")
        print("  1. 查看生成的 Prompt: ", prompt_file)
        print("  2. 複製 Prompt 內容到 LLM (Gemini, Claude, ChatGPT)")
        print("  3. 或配置 config.py 中的 API key 使用 --generate 自動生成")
        print("=" * 80)
        
        return {
            "context": self.context,
            "prompt": self.prompt,
            "generated_code": self.generated_code,
            "context_file": reorganized_file,
            "prompt_file": prompt_file,
            "output_file": output_file,
        }


def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(
        description="第二階段：從 JSON 進行 AI 智能分析並生成 Python 代碼",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 基本用法（從 excel_parser 的 JSON 進行智能分析）
  python main.py --input ../excel_parser/output/margin_call.json
  
  # 指定輸出文件
  python main.py --input ../excel_parser/output/margin_call.json --output generated_code/margin_call.py
  
  # 自動生成代碼（需要配置 API key）
  python main.py --input ../excel_parser/output/margin_call.json --generate
  
  # 指定 LLM 提供商
  python main.py --input ../excel_parser/output/margin_call.json --llm gemini --generate

完整工作流:
  1. 第一階段（excel_parser）：提取結構化 JSON
     cd ../excel_parser
     python main.py --input ../Margin_Call.xlsm --output output/margin_call.json
     
  2. 第二階段（excel_to_code）：智能分析 + 生成代碼
     cd ../excel_to_code
     python main.py --input ../excel_parser/output/margin_call.json --generate
        """
    )
    
    parser.add_argument(
        '--input', '-i',
        required=True,
        help='第一階段生成的 JSON 文件路徑'
    )
    
    parser.add_argument(
        '--output', '-o',
        help='Python 輸出文件路徑（可選）'
    )
    
    parser.add_argument(
        '--generate', '-g',
        action='store_true',
        help='自動調用 LLM 生成代碼（需要配置 API key）'
    )
    
    parser.add_argument(
        '--llm',
        choices=['gemini', 'anthropic', 'openai', 'local'],
        default=config.LLM_PROVIDER,
        help=f'LLM 提供商（默認: {config.LLM_PROVIDER}）'
    )
    
    parser.add_argument(
        '--focus',
        choices=['full', 'formulas', 'vba', 'optimization'],
        default='full',
        help='轉換焦點（默認: full）'
    )
    
    args = parser.parse_args()
    
    # 檢查輸入文件
    input_file = Path(args.input)
    if not input_file.exists():
        print(f"❌ 錯誤: JSON 文件不存在: {input_file}")
        print(f"💡 提示: 請先運行第一階段 (excel_parser) 生成 JSON")
        sys.exit(1)
    
    if not str(input_file).endswith('.json'):
        print(f"❌ 錯誤: 輸入必須是 JSON 文件，當前是: {input_file.suffix}")
        print(f"💡 提示: 請使用 excel_parser 生成的 JSON 文件")
        sys.exit(1)
    
    # 執行轉換
    converter = ExcelToCodeConverter(llm_provider=args.llm)
    result = converter.convert_from_json(
        json_file=str(input_file),
        output_file=args.output,
        generate_code=args.generate
    )
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
