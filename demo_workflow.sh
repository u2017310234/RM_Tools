#!/bin/bash
# 完整工作流演示脚本
# 展示如何使用两阶段架构处理 Excel 文件

set -e  # 遇到错误立即退出

echo "========================================"
echo "🚀 Excel 智能转换系统 - 完整工作流演示"
echo "========================================"
echo ""

# 颜色定义
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查输入文件
INPUT_FILE="${1:-Margin Call.xlsm}"

if [ ! -f "$INPUT_FILE" ]; then
    echo "❌ 错误: 找不到文件 $INPUT_FILE"
    echo ""
    echo "用法:"
    echo "  ./demo_workflow.sh [Excel文件路径]"
    echo ""
    echo "示例:"
    echo "  ./demo_workflow.sh \"Margin Call.xlsm\""
    echo "  ./demo_workflow.sh examples/risk_model.xlsx"
    exit 1
fi

# 提取文件名（不含扩展名）
FILENAME=$(basename "$INPUT_FILE")
BASENAME="${FILENAME%.*}"

echo "📂 输入文件: $INPUT_FILE"
echo "📝 文件名: $BASENAME"
echo ""

# ==========================================
# 第一阶段: 机械化提取
# ==========================================
echo -e "${BLUE}┌────────────────────────────────────────┐${NC}"
echo -e "${BLUE}│  第一阶段: excel_parser (机械化提取)   │${NC}"
echo -e "${BLUE}└────────────────────────────────────────┘${NC}"
echo ""

cd excel_parser

echo "🔍 正在提取 Excel 结构..."
python main.py --input "../$INPUT_FILE" --output "output/${BASENAME}.json"

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ 第一阶段完成${NC}"
    echo ""
    echo "输出文件:"
    ls -lh "output/${BASENAME}.json"
    echo ""
else
    echo "❌ 第一阶段失败"
    exit 1
fi

cd ..

# ==========================================
# 第二阶段: AI 智能语义化
# ==========================================
echo -e "${BLUE}┌────────────────────────────────────────┐${NC}"
echo -e "${BLUE}│  第二阶段: excel_to_code (AI 分析)     │${NC}"
echo -e "${BLUE}└────────────────────────────────────────┘${NC}"
echo ""

cd excel_to_code

echo "🧠 正在进行三层 Agent 智能分析..."
python main.py --input "../excel_parser/output/${BASENAME}.json"

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ 第二阶段完成${NC}"
    echo ""
    echo "输出文件:"
    ls -lh "output/contexts/${BASENAME}_enhanced.json" 2>/dev/null || true
    ls -lh "output/prompts/${BASENAME}_prompt.md" 2>/dev/null || true
    echo ""
else
    echo "❌ 第二阶段失败"
    exit 1
fi

cd ..

# ==========================================
# 总结
# ==========================================
echo ""
echo "========================================"
echo "✅ 工作流完成！"
echo "========================================"
echo ""
echo -e "${GREEN}第一阶段输出:${NC}"
echo "  📄 excel_parser/output/${BASENAME}.json"
echo "     └─ 结构化的 Excel 数据（元数据、公式、依赖等）"
echo ""
echo -e "${GREEN}第二阶段输出:${NC}"
echo "  📄 excel_to_code/output/contexts/${BASENAME}_enhanced.json"
echo "     └─ 增强的语义上下文（Agent 分析结果）"
echo "  📄 excel_to_code/output/prompts/${BASENAME}_prompt.md"
echo "     └─ 优化的 LLM Prompt"
echo ""
echo -e "${YELLOW}💡 下一步:${NC}"
echo "  1. 查看生成的 Prompt:"
echo "     ${BLUE}cat excel_to_code/output/prompts/${BASENAME}_prompt.md${NC}"
echo ""
echo "  2. 复制 Prompt 到 LLM (Gemini/Claude/ChatGPT) 生成代码"
echo ""
echo "  3. 或配置 API key 后自动生成:"
echo "     ${BLUE}cd excel_to_code${NC}"
echo "     ${BLUE}python main.py --input ../excel_parser/output/${BASENAME}.json --generate --llm gemini${NC}"
echo ""
echo "========================================"
