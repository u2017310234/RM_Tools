#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置文件
"""

from pathlib import Path

# 項目根目錄
PROJECT_ROOT = Path(__file__).parent

# 輸出目錄
OUTPUT_DIR = PROJECT_ROOT / "output"
CONTEXTS_DIR = OUTPUT_DIR / "contexts"
PROMPTS_DIR = OUTPUT_DIR / "prompts"
CODE_DIR = OUTPUT_DIR / "generated_code"

# 創建必要的目錄
for dir_path in [OUTPUT_DIR, CONTEXTS_DIR, PROMPTS_DIR, CODE_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# LLM 配置
LLM_PROVIDER = "gemini"  # 可選: "gemini", "anthropic", "openai", "local"

# API Keys（可選）
OPENAI_API_KEY = None
ANTHROPIC_API_KEY = None
GOOGLE_API_KEY = None
