#!/bin/bash

# Enhanced Sanctions Compliance Monitor Setup Script
# 增强制裁合规监控系统安装脚本

echo "🚀 Setting up Enhanced Sanctions Compliance Monitor with Gemini + Firecrawl MCP..."

# 创建虚拟环境（可选）
echo "📦 Creating virtual environment..."
python3 -m venv venv_enhanced
source venv_enhanced/bin/activate

# 安装基础依赖
echo "📥 Installing base dependencies..."
pip install -r requirements.txt

# 安装增强功能依赖
echo "🔧 Installing enhanced dependencies..."
pip install google-generativeai>=0.3.0
pip install aiohttp>=3.8.0
pip install beautifulsoup4>=4.12.0
pip install feedparser>=6.0.0
pip install python-dateutil>=2.8.0

# 检查配置文件
echo "⚙️ Checking configuration files..."

if [ ! -f "config/mcp_config.json" ]; then
    echo "❌ Missing config/mcp_config.json"
    echo "Please copy config/mcp_config.json.example and configure your API keys"
    exit 1
fi

# 验证API密钥配置
echo "🔑 Verifying API key configuration..."
python3 -c "
import json
try:
    with open('config/mcp_config.json', 'r') as f:
        config = json.load(f)
    
    gemini_key = config.get('apis', {}).get('gemini', {}).get('api_key', '')
    firecrawl_key = config.get('apis', {}).get('firecrawl', {}).get('api_key', '')
    
    if gemini_key == 'your_gemini_api_key_here':
        print('⚠️  Warning: Gemini API key not configured - will use mock responses')
    else:
        print('✅ Gemini API key configured')
        
    if firecrawl_key == 'your_firecrawl_api_key_here':
        print('⚠️  Warning: Firecrawl API key not configured - will use fallback crawling')
    else:
        print('✅ Firecrawl API key configured')
        
except Exception as e:
    print(f'❌ Configuration check failed: {e}')
    exit(1)
"

# 创建必要的目录
echo "📁 Creating necessary directories..."
mkdir -p output
mkdir -p reports
mkdir -p logs

# 运行测试
echo "🧪 Running enhanced system test..."
python3 enhanced_main.py --help

echo ""
echo "🎉 Enhanced Sanctions Compliance Monitor setup completed!"
echo ""
echo "📋 Next steps:"
echo "1. Configure your API keys in config/mcp_config.json"
echo "2. Run the enhanced system: python3 enhanced_main.py"
echo "3. For targeted OFAC collection: python3 enhanced_main.py --target-ofac"
echo "4. Check logs in enhanced_sanctions_monitor.log"
echo ""
echo "🔍 Key enhancements:"
echo "- Firecrawl MCP for intelligent web crawling"
echo "- Gemini AI for semantic analysis and entity recognition"
echo "- Intelligent risk scoring and assessment"
echo "- Enhanced OFAC news detection"
echo "- Smart alerting with confidence scoring"