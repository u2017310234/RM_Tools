"""
Gemini API 集成模块
用于语义分析、实体识别和风险评估
"""
import json
import logging
import asyncio
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import google.generativeai as genai
from datetime import datetime

@dataclass 
class SemanticAnalysisResult:
    """语义分析结果"""
    text: str
    language: str
    entities: List[Dict[str, Any]]
    sanctions_relevance_score: float
    risk_level: str
    key_topics: List[str]
    sentiment: str
    summary: str
    ofac_mentions: List[Dict[str, Any]]
    compliance_indicators: List[str]
    geographic_mentions: List[str]
    confidence_score: float

class GeminiAnalyzer:
    """Gemini 语义分析器"""
    
    def __init__(self, config_path: str = "config/mcp_config.json"):
        self.logger = self._setup_logger()
        self.config = self._load_config(config_path)
        self._initialize_gemini()
        
    def _setup_logger(self) -> logging.Logger:
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        return logger
        
    def _load_config(self, config_path: str) -> Dict:
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_content = f.read()
                
            # 替换环境变量
            import os
            import re
            def replace_env_var(match):
                env_var = match.group(1)
                return os.getenv(env_var, match.group(0))
                
            config_content = re.sub(r'\$\{([^}]+)\}', replace_env_var, config_content)
            
            return json.loads(config_content)
        except Exception as e:
            self.logger.error(f"Failed to load config: {e}")
            return {}
            
    def _initialize_gemini(self):
        """初始化 Gemini API"""
        api_config = self.config.get("apis", {}).get("gemini", {})
        import os
        api_key = os.getenv("GEMINI_API_KEY", "")

        if not api_key:
            self.logger.warning("Gemini API key not configured, using mock responses")
            self.model = None
            return

        try:
            genai.configure(api_key=api_key)
            model_name = api_config.get("model", "gemini-2.5-flash")
            self.model = genai.GenerativeModel(model_name)
            self.logger.info(f"✅ Initialized Gemini model: {model_name}")
        except Exception as e:
            self.logger.error(f"❌ Failed to initialize Gemini: {e}")
            self.model = None
            
    async def analyze_sanctions_content(self, text: str, source: str = "", url: str = "") -> SemanticAnalysisResult:
        """分析制裁相关内容"""
        if not text or len(text.strip()) < 10:
            return self._create_empty_result(text)
            
        if not self.model:
            return await self._mock_analysis(text, source, url)
            
        try:
            # 构建分析提示词
            prompt = self._build_analysis_prompt(text, source, url)
            
            # 调用 Gemini 进行分析
            response = await self._call_gemini_async(prompt)
            
            # 解析结果
            return self._parse_gemini_response(text, response, source, url)
            
        except Exception as e:
            self.logger.error(f"Gemini analysis failed: {e}")
            return await self._mock_analysis(text, source, url)
            
    def _build_analysis_prompt(self, text: str, source: str, url: str) -> str:
        """构建 Gemini 分析提示词"""
        return f"""
请对以下文本进行全面的制裁合规分析。请以 JSON 格式返回结果：

文本内容：
{text[:4000]}  # 限制长度避免超出token限制

数据源：{source}
URL：{url}

请分析并返回以下信息（JSON格式）：
{{
    "language": "检测到的语言(en/zh/other)",
    "sanctions_relevance_score": "0-1之间的相关性评分",
    "risk_level": "风险等级(low/medium/high/critical)",
    "entities": [
        {{
            "text": "实体文本",
            "type": "实体类型(PERSON/ORG/GPE/MONEY/DATE)",
            "relevance": "与制裁的相关性(0-1)"
        }}
    ],
    "key_topics": ["关键主题列表"],
    "sentiment": "情感倾向(positive/negative/neutral)",
    "summary": "简明摘要",
    "ofac_mentions": [
        {{
            "text": "OFAC相关提及",
            "context": "上下文",
            "relevance_score": "相关性评分(0-1)"
        }}
    ],
    "compliance_indicators": ["合规指标列表"],
    "geographic_mentions": ["地理位置提及"],
    "confidence_score": "整体分析置信度(0-1)"
}}

重点关注：
1. OFAC、制裁、禁运、合规等关键词
2. 人名、机构名、国家/地区名
3. 金融术语和合规风险指标
4. 时间敏感性和紧急程度
5. 政策变化和执法行动
"""

    async def _call_gemini_async(self, prompt: str) -> str:
        """异步调用 Gemini API"""
        try:
            # 在实际环境中，这里应该使用异步版本的 Gemini API
            # 目前 google-generativeai 库主要是同步的，所以我们在线程池中运行
            import concurrent.futures
            
            with concurrent.futures.ThreadPoolExecutor() as executor:
                loop = asyncio.get_event_loop()
                response = await loop.run_in_executor(
                    executor, 
                    self._call_gemini_sync, 
                    prompt
                )
                return response
                
        except Exception as e:
            self.logger.error(f"Gemini API call failed: {e}")
            raise
            
    def _call_gemini_sync(self, prompt: str) -> str:
        """同步调用 Gemini API"""
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            self.logger.error(f"Gemini sync call failed: {e}")
            raise
            
    def _parse_gemini_response(self, text: str, response: str, source: str, url: str) -> SemanticAnalysisResult:
        """解析 Gemini 响应"""
        try:
            # 尝试提取JSON部分
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                data = json.loads(json_str)
            else:
                # 如果无法提取JSON，使用默认值
                data = self._create_default_response(text)
                
            return SemanticAnalysisResult(
                text=text,
                language=data.get("language", "unknown"),
                entities=data.get("entities", []),
                sanctions_relevance_score=float(data.get("sanctions_relevance_score", 0.0)),
                risk_level=data.get("risk_level", "low"),
                key_topics=data.get("key_topics", []),
                sentiment=data.get("sentiment", "neutral"),
                summary=data.get("summary", text[:200] + "..."),
                ofac_mentions=data.get("ofac_mentions", []),
                compliance_indicators=data.get("compliance_indicators", []),
                geographic_mentions=data.get("geographic_mentions", []),
                confidence_score=float(data.get("confidence_score", 0.5))
            )
            
        except Exception as e:
            self.logger.error(f"Failed to parse Gemini response: {e}")
            return self._create_empty_result(text)
            
    async def _mock_analysis(self, text: str, source: str, url: str) -> SemanticAnalysisResult:
        """模拟分析（用于测试或API不可用时）"""
        text_lower = text.lower()
        
        # 简单的关键词检测
        sanctions_keywords = ["sanction", "ofac", "embargo", "compliance", "violation"]
        relevance_score = sum(1 for kw in sanctions_keywords if kw in text_lower) / len(sanctions_keywords)
        
        # 简单的风险评级
        risk_level = "high" if relevance_score > 0.6 else "medium" if relevance_score > 0.3 else "low"
        
        return SemanticAnalysisResult(
            text=text,
            language="en" if any(c.isascii() and c.isalpha() for c in text) else "zh",
            entities=[],
            sanctions_relevance_score=relevance_score,
            risk_level=risk_level,
            key_topics=["mock_analysis"],
            sentiment="neutral",
            summary=text[:200] + "..." if len(text) > 200 else text,
            ofac_mentions=[],
            compliance_indicators=[],
            geographic_mentions=[],
            confidence_score=0.5
        )
        
    def _create_empty_result(self, text: str) -> SemanticAnalysisResult:
        """创建空结果"""
        return SemanticAnalysisResult(
            text=text,
            language="unknown",
            entities=[],
            sanctions_relevance_score=0.0,
            risk_level="low",
            key_topics=[],
            sentiment="neutral",
            summary="",
            ofac_mentions=[],
            compliance_indicators=[],
            geographic_mentions=[],
            confidence_score=0.0
        )
        
    def _create_default_response(self, text: str) -> Dict:
        """创建默认响应"""
        return {
            "language": "unknown",
            "sanctions_relevance_score": 0.1,
            "risk_level": "low",
            "entities": [],
            "key_topics": ["general"],
            "sentiment": "neutral",
            "summary": text[:200] + "..." if len(text) > 200 else text,
            "ofac_mentions": [],
            "compliance_indicators": [],
            "geographic_mentions": [],
            "confidence_score": 0.3
        }
        
    async def batch_analyze(self, texts: List[Dict[str, Any]]) -> List[SemanticAnalysisResult]:
        """批量分析文本"""
        results = []
        
        for item in texts:
            text = item.get("content", "")
            source = item.get("source", "")
            url = item.get("url", "")
            
            try:
                result = await self.analyze_sanctions_content(text, source, url)
                results.append(result)
                
                # 添加延迟避免API限制
                await asyncio.sleep(0.5)
                
            except Exception as e:
                self.logger.error(f"Failed to analyze text from {source}: {e}")
                results.append(self._create_empty_result(text))
                
        return results