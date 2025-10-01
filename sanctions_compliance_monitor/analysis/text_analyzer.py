"""
Sanctions Text Analysis Module
专门用于制裁相关文本的NLP分析和实体识别
"""
import re
import json
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import logging
import spacy
from spacy.matcher import PhraseMatcher
from fuzzywuzzy import fuzz, process
import jieba
import jieba.posseg as pseg

@dataclass
class AnalysisResult:
    """文本分析结果"""
    text: str
    language: str
    entities: List[Dict[str, Any]]
    sanctions_keywords: List[Dict[str, Any]]
    risk_score: float
    sentiment: str
    geographic_mentions: List[str]
    compliance_terms: List[str]
    summary: str

class SanctionsTextAnalyzer:
    """制裁文本分析器"""
    
    def __init__(self, config_path: str = "config/risk_keywords.json"):
        self.logger = self._setup_logger()
        self.config = self._load_config(config_path)
        self.nlp_en = None
        self.nlp_zh = None
        self.phrase_matcher = None
        self._initialize_nlp()
        
    def _setup_logger(self) -> logging.Logger:
        """设置日志"""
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
        """加载关键词配置"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Failed to load config: {e}")
            return {}
            
    def _initialize_nlp(self):
        """初始化NLP模型"""
        try:
            # 加载英文模型
            self.nlp_en = spacy.load("en_core_web_sm")
            self.logger.info("Loaded English NLP model")
        except OSError:
            self.logger.warning("English NLP model not found, using basic tokenization")
            
        try:
            # 加载中文模型
            self.nlp_zh = spacy.load("zh_core_web_sm")
            self.logger.info("Loaded Chinese NLP model")
        except OSError:
            self.logger.warning("Chinese NLP model not found, using jieba for Chinese")
            
        # 初始化短语匹配器
        if self.nlp_en:
            self._setup_phrase_matcher()
            
    def _setup_phrase_matcher(self):
        """设置短语匹配器"""
        if not self.nlp_en:
            return
            
        self.phrase_matcher = PhraseMatcher(self.nlp_en.vocab, attr="LOWER")
        
        # 添加制裁关键词模式
        sanctions_keywords = []
        for category, keywords in self.config.get("sanctions_keywords", {}).get("english", {}).items():
            for keyword in keywords:
                sanctions_keywords.append(self.nlp_en(keyword))
                
        if sanctions_keywords:
            self.phrase_matcher.add("SANCTIONS", sanctions_keywords)
            
    def detect_language(self, text: str) -> str:
        """检测文本语言"""
        # 简单的语言检测
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        english_chars = len(re.findall(r'[a-zA-Z]', text))
        
        if chinese_chars > english_chars:
            return "zh"
        elif english_chars > 0:
            return "en"
        else:
            return "unknown"
            
    def analyze_text(self, text: str, source: str = "", url: str = "") -> AnalysisResult:
        """分析文本"""
        if not text or len(text.strip()) < 10:
            return self._empty_result(text)
            
        # 语言检测
        language = self.detect_language(text)
        
        # 实体识别
        entities = self._extract_entities(text, language)
        
        # 制裁关键词识别
        sanctions_keywords = self._extract_sanctions_keywords(text, language)
        
        # 地理位置识别
        geographic_mentions = self._extract_geographic_mentions(text, language)
        
        # 合规术语识别
        compliance_terms = self._extract_compliance_terms(text, language)
        
        # 风险评分
        risk_score = self._calculate_risk_score(text, sanctions_keywords, geographic_mentions, compliance_terms)
        
        # 情感分析
        sentiment = self._analyze_sentiment(text, language)
        
        # 生成摘要
        summary = self._generate_summary(text, sanctions_keywords, entities)
        
        return AnalysisResult(
            text=text[:1000] + "..." if len(text) > 1000 else text,
            language=language,
            entities=entities,
            sanctions_keywords=sanctions_keywords,
            risk_score=risk_score,
            sentiment=sentiment,
            geographic_mentions=geographic_mentions,
            compliance_terms=compliance_terms,
            summary=summary
        )
        
    def _extract_entities(self, text: str, language: str) -> List[Dict[str, Any]]:
        """提取实体"""
        entities = []
        
        if language == "en" and self.nlp_en:
            doc = self.nlp_en(text)
            for ent in doc.ents:
                if ent.label_ in ["PERSON", "ORG", "GPE", "NORP"]:
                    entities.append({
                        "text": ent.text,
                        "label": ent.label_,
                        "start": ent.start_char,
                        "end": ent.end_char,
                        "confidence": 0.8  # spaCy不直接提供置信度
                    })
                    
        elif language == "zh":
            if self.nlp_zh:
                doc = self.nlp_zh(text)
                for ent in doc.ents:
                    entities.append({
                        "text": ent.text,
                        "label": ent.label_,
                        "start": ent.start_char,
                        "end": ent.end_char,
                        "confidence": 0.8
                    })
            else:
                # 使用jieba进行中文实体识别
                entities.extend(self._extract_chinese_entities_jieba(text))
                
        return entities
        
    def _extract_chinese_entities_jieba(self, text: str) -> List[Dict[str, Any]]:
        """使用jieba提取中文实体"""
        entities = []
        words = pseg.cut(text)
        
        for word, flag in words:
            if flag in ['nr', 'ns', 'nt']:  # 人名、地名、机构名
                entities.append({
                    "text": word,
                    "label": self._map_jieba_flag(flag),
                    "start": 0,  # jieba不提供位置信息
                    "end": 0,
                    "confidence": 0.7
                })
                
        return entities
        
    def _map_jieba_flag(self, flag: str) -> str:
        """映射jieba词性标注到spaCy标签"""
        mapping = {
            'nr': 'PERSON',
            'ns': 'GPE',
            'nt': 'ORG'
        }
        return mapping.get(flag, 'MISC')
        
    def _extract_sanctions_keywords(self, text: str, language: str) -> List[Dict[str, Any]]:
        """提取制裁关键词"""
        keywords = []
        text_lower = text.lower()
        
        # 获取相应语言的关键词
        lang_key = "english" if language == "en" else "chinese"
        sanctions_config = self.config.get("sanctions_keywords", {}).get(lang_key, {})
        
        for category, keyword_list in sanctions_config.items():
            for keyword in keyword_list:
                keyword_lower = keyword.lower()
                if keyword_lower in text_lower:
                    # 找到所有匹配位置
                    positions = self._find_all_positions(text_lower, keyword_lower)
                    for pos in positions:
                        keywords.append({
                            "keyword": keyword,
                            "category": category,
                            "position": pos,
                            "length": len(keyword),
                            "weight": self.config.get("keyword_weights", {}).get("sanctions_keywords", {}).get(category, 1.0)
                        })
                        
        # 风险指标关键词
        risk_indicators = self.config.get("risk_indicators", {})
        for risk_level, indicator_list in risk_indicators.items():
            for indicator in indicator_list:
                if indicator.lower() in text_lower:
                    positions = self._find_all_positions(text_lower, indicator.lower())
                    for pos in positions:
                        keywords.append({
                            "keyword": indicator,
                            "category": "risk_indicator",
                            "risk_level": risk_level,
                            "position": pos,
                            "length": len(indicator),
                            "weight": self.config.get("keyword_weights", {}).get("risk_indicators", {}).get(risk_level, 1.0)
                        })
                        
        return keywords
        
    def _extract_geographic_mentions(self, text: str, language: str) -> List[str]:
        """提取地理位置提及"""
        geographic_mentions = []
        text_lower = text.lower()
        
        # 高风险国家
        high_risk_countries = self.config.get("geographic_indicators", {}).get("high_risk_countries", [])
        for country in high_risk_countries:
            if country.lower() in text_lower:
                geographic_mentions.append(country)
                
        # 高风险地区
        high_risk_regions = self.config.get("geographic_indicators", {}).get("high_risk_regions", [])
        for region in high_risk_regions:
            if region.lower() in text_lower:
                geographic_mentions.append(region)
                
        # 监控国家
        monitoring_countries = self.config.get("geographic_indicators", {}).get("monitoring_countries", [])
        for country in monitoring_countries:
            if country.lower() in text_lower:
                geographic_mentions.append(country)
                
        return list(set(geographic_mentions))  # 去重
        
    def _extract_compliance_terms(self, text: str, language: str) -> List[str]:
        """提取合规术语"""
        compliance_terms = []
        text_lower = text.lower()
        
        # AML/KYC术语
        aml_terms = self.config.get("compliance_terms", {}).get("aml_kyc", [])
        for term in aml_terms:
            if term.lower() in text_lower:
                compliance_terms.append(term)
                
        # 贸易合规术语
        trade_terms = self.config.get("compliance_terms", {}).get("trade_compliance", [])
        for term in trade_terms:
            if term.lower() in text_lower:
                compliance_terms.append(term)
                
        return list(set(compliance_terms))  # 去重
        
    def _calculate_risk_score(self, text: str, sanctions_keywords: List[Dict], 
                            geographic_mentions: List[str], compliance_terms: List[str]) -> float:
        """计算风险评分"""
        risk_score = 0.0
        
        # 基于关键词的评分
        for keyword_info in sanctions_keywords:
            weight = keyword_info.get("weight", 1.0)
            if keyword_info.get("category") == "risk_indicator":
                risk_level = keyword_info.get("risk_level", "medium")
                if risk_level == "high_risk":
                    risk_score += 0.3 * weight
                elif risk_level == "medium_risk":
                    risk_score += 0.2 * weight
                else:
                    risk_score += 0.1 * weight
            else:
                risk_score += 0.2 * weight
                
        # 基于地理位置的评分
        geo_config = self.config.get("geographic_indicators", {})
        high_risk_countries = geo_config.get("high_risk_countries", [])
        high_risk_regions = geo_config.get("high_risk_regions", [])
        
        for mention in geographic_mentions:
            if mention in high_risk_countries:
                risk_score += 0.4
            elif mention in high_risk_regions:
                risk_score += 0.3
            else:
                risk_score += 0.1
                
        # 基于合规术语的评分
        risk_score += len(compliance_terms) * 0.1
        
        # 基于情感修饰词的评分
        escalation_terms = self.config.get("sentiment_modifiers", {}).get("escalation", [])
        urgency_terms = self.config.get("sentiment_modifiers", {}).get("urgency", [])
        
        text_lower = text.lower()
        for term in escalation_terms:
            if term.lower() in text_lower:
                risk_score += 0.15
                
        for term in urgency_terms:
            if term.lower() in text_lower:
                risk_score += 0.1
                
        # 标准化评分到0-1范围
        return min(risk_score, 1.0)
        
    def _analyze_sentiment(self, text: str, language: str) -> str:
        """分析情感倾向"""
        text_lower = text.lower()
        
        escalation_terms = self.config.get("sentiment_modifiers", {}).get("escalation", [])
        de_escalation_terms = self.config.get("sentiment_modifiers", {}).get("de_escalation", [])
        urgency_terms = self.config.get("sentiment_modifiers", {}).get("urgency", [])
        
        escalation_count = sum(1 for term in escalation_terms if term.lower() in text_lower)
        de_escalation_count = sum(1 for term in de_escalation_terms if term.lower() in text_lower)
        urgency_count = sum(1 for term in urgency_terms if term.lower() in text_lower)
        
        if escalation_count > de_escalation_count and urgency_count > 0:
            return "negative"
        elif de_escalation_count > escalation_count:
            return "positive"
        else:
            return "neutral"
            
    def _generate_summary(self, text: str, sanctions_keywords: List[Dict], entities: List[Dict]) -> str:
        """生成文本摘要"""
        # 简单的摘要生成
        key_points = []
        
        # 添加关键制裁术语
        sanctions_terms = [kw["keyword"] for kw in sanctions_keywords[:3]]
        if sanctions_terms:
            key_points.append(f"提及制裁相关术语: {', '.join(sanctions_terms)}")
            
        # 添加重要实体
        important_entities = [ent["text"] for ent in entities if ent["label"] in ["PERSON", "ORG", "GPE"]][:3]
        if important_entities:
            key_points.append(f"涉及实体: {', '.join(important_entities)}")
            
        # 添加文本开头
        text_preview = text[:200] + "..." if len(text) > 200 else text
        key_points.append(f"内容概要: {text_preview}")
        
        return " | ".join(key_points)
        
    def _find_all_positions(self, text: str, keyword: str) -> List[int]:
        """找到关键词在文本中的所有位置"""
        positions = []
        start = 0
        while True:
            pos = text.find(keyword, start)
            if pos == -1:
                break
            positions.append(pos)
            start = pos + 1
        return positions
        
    def _empty_result(self, text: str) -> AnalysisResult:
        """返回空结果"""
        return AnalysisResult(
            text=text,
            language="unknown",
            entities=[],
            sanctions_keywords=[],
            risk_score=0.0,
            sentiment="neutral",
            geographic_mentions=[],
            compliance_terms=[],
            summary="文本过短或为空"
        )
        
    def batch_analyze(self, texts: List[Dict[str, Any]]) -> List[AnalysisResult]:
        """批量分析文本"""
        results = []
        for text_info in texts:
            text = text_info.get("content", "")
            source = text_info.get("source", "")
            url = text_info.get("url", "")
            
            result = self.analyze_text(text, source, url)
            results.append(result)
            
        self.logger.info(f"Analyzed {len(results)} texts")
        return results
        
    def search_entities(self, entity_name: str, sanctions_data: List[Dict]) -> List[Dict]:
        """在制裁数据中搜索实体"""
        matches = []
        
        for entry in sanctions_data:
            name = entry.get("name", "")
            aliases = entry.get("aliases", []) or []
            
            # 精确匹配
            if entity_name.lower() == name.lower():
                matches.append({
                    "entry": entry,
                    "match_type": "exact",
                    "match_score": 100,
                    "matched_field": "name"
                })
                continue
                
            # 别名匹配
            for alias in aliases:
                if entity_name.lower() == alias.lower():
                    matches.append({
                        "entry": entry,
                        "match_type": "alias",
                        "match_score": 95,
                        "matched_field": "alias",
                        "matched_value": alias
                    })
                    break
                    
            # 模糊匹配
            name_score = fuzz.ratio(entity_name.lower(), name.lower())
            if name_score > 80:
                matches.append({
                    "entry": entry,
                    "match_type": "fuzzy",
                    "match_score": name_score,
                    "matched_field": "name"
                })
                
        # 按匹配分数排序
        matches.sort(key=lambda x: x["match_score"], reverse=True)
        return matches[:10]  # 返回前10个匹配结果

def main():
    """测试函数"""
    analyzer = SanctionsTextAnalyzer()
    
    # 测试英文文本
    en_text = """
    The U.S. Treasury Department announced new sanctions against Russian oligarchs 
    involved in supporting the invasion of Ukraine. The Office of Foreign Assets Control (OFAC) 
    has designated several individuals and entities for asset freezing and prohibited transactions.
    """
    
    result_en = analyzer.analyze_text(en_text)
    print("English Analysis:")
    print(f"Risk Score: {result_en.risk_score}")
    print(f"Keywords: {[kw['keyword'] for kw in result_en.sanctions_keywords]}")
    print(f"Geographic: {result_en.geographic_mentions}")
    print()
    
    # 测试中文文本
    zh_text = """
    美国财政部宣布对参与支持乌克兰入侵的俄罗斯寡头实施新制裁。
    外国资产控制办公室已指定多个个人和实体进行资产冻结和禁止交易。
    """
    
    result_zh = analyzer.analyze_text(zh_text)
    print("Chinese Analysis:")
    print(f"Risk Score: {result_zh.risk_score}")
    print(f"Keywords: {[kw['keyword'] for kw in result_zh.sanctions_keywords]}")

if __name__ == "__main__":
    main()
