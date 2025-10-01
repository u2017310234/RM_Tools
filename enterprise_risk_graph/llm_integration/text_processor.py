"""
LLM集成模块 - 文本处理和关系抽取
LLM Integration Module for Text Processing and Relation Extraction
"""

import re
import json
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime
import logging

# 模拟LLM API调用 - 在实际项目中应该集成真实的LLM服务
class MockLLMClient:
    """模拟LLM客户端"""
    
    def __init__(self):
        self.model_name = "mock-llm"
    
    def generate_text(self, prompt: str, max_tokens: int = 1000) -> str:
        """生成文本响应"""
        # 这里是模拟响应，实际应该调用真实的LLM API
        if "风险分析" in prompt:
            return "该企业存在较高的财务风险，主要体现在：1. 现金流紧张 2. 负债率较高 3. 存在多起诉讼案件"
        elif "关系抽取" in prompt:
            return json.dumps({
                "relations": [
                    {"type": "equity", "source": "公司A", "target": "公司B", "confidence": 0.9},
                    {"type": "guarantee", "source": "张三", "target": "公司A", "confidence": 0.85}
                ]
            })
        else:
            return "这是一个模拟的LLM响应。"

logger = logging.getLogger(__name__)

class RelationExtractor:
    """基于LLM的关系抽取器"""
    
    def __init__(self, llm_client=None):
        self.llm_client = llm_client or MockLLMClient()
        self.relation_patterns = self._load_relation_patterns()
    
    def _load_relation_patterns(self) -> Dict[str, List[str]]:
        """加载关系识别模式"""
        return {
            "equity": [
                r"(.+?)持有(.+?)(\d+\.?\d*)%股权",
                r"(.+?)投资(.+?)(\d+\.?\d*)万元",
                r"(.+?)是(.+?)的股东",
                r"(.+?)控股(.+?)"
            ],
            "guarantee": [
                r"(.+?)为(.+?)提供担保",
                r"(.+?)担保(.+?)贷款",
                r"(.+?)承担(.+?)连带责任"
            ],
            "employment": [
                r"(.+?)担任(.+?)(.+?)职务",
                r"(.+?)是(.+?)的(.+?)",
                r"(.+?)任职于(.+?)"
            ],
            "judicial": [
                r"(.+?)起诉(.+?)",
                r"(.+?)与(.+?)存在纠纷",
                r"(.+?)败诉于(.+?)"
            ],
            "transaction": [
                r"(.+?)向(.+?)转账(\d+\.?\d*)万元",
                r"(.+?)与(.+?)发生交易",
                r"(.+?)采购(.+?)产品"
            ]
        }
    
    def extract_relations_from_text(self, text: str) -> List[Dict[str, Any]]:
        """从文本中抽取关系"""
        relations = []
        
        # 使用正则表达式进行初步抽取
        regex_relations = self._extract_with_regex(text)
        relations.extend(regex_relations)
        
        # 使用LLM进行深度抽取
        llm_relations = self._extract_with_llm(text)
        relations.extend(llm_relations)
        
        # 去重和验证
        relations = self._deduplicate_relations(relations)
        
        return relations
    
    def _extract_with_regex(self, text: str) -> List[Dict[str, Any]]:
        """使用正则表达式抽取关系"""
        relations = []
        
        for relation_type, patterns in self.relation_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text)
                for match in matches:
                    groups = match.groups()
                    if len(groups) >= 2:
                        relation = {
                            "type": relation_type,
                            "source": groups[0].strip(),
                            "target": groups[1].strip(),
                            "confidence": 0.7,  # 正则表达式抽取的置信度
                            "method": "regex",
                            "text_snippet": match.group(0)
                        }
                        
                        # 添加额外信息
                        if len(groups) > 2:
                            if relation_type == "equity":
                                relation["shareholding_ratio"] = groups[2]
                            elif relation_type == "transaction":
                                relation["amount"] = groups[2]
                        
                        relations.append(relation)
        
        return relations
    
    def _extract_with_llm(self, text: str) -> List[Dict[str, Any]]:
        """使用LLM抽取关系"""
        relations = []
        
        try:
            prompt = f"""
            请从以下文本中抽取企业、个人之间的关系，包括股权关系、担保关系、交易关系、任职关系、司法关系等。
            
            文本内容：
            {text}
            
            请以JSON格式返回结果，格式如下：
            {{
                "relations": [
                    {{
                        "type": "关系类型",
                        "source": "源实体",
                        "target": "目标实体",
                        "confidence": 置信度(0-1),
                        "details": "关系详情"
                    }}
                ]
            }}
            """
            
            response = self.llm_client.generate_text(prompt)
            
            # 解析LLM响应
            try:
                result = json.loads(response)
                if "relations" in result:
                    for rel in result["relations"]:
                        rel["method"] = "llm"
                        relations.append(rel)
            except json.JSONDecodeError:
                logger.warning("LLM响应格式不正确，无法解析JSON")
                
        except Exception as e:
            logger.error(f"LLM关系抽取失败: {e}")
        
        return relations
    
    def _deduplicate_relations(self, relations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """去重关系"""
        seen = set()
        unique_relations = []
        
        for relation in relations:
            key = (relation["type"], relation["source"], relation["target"])
            if key not in seen:
                seen.add(key)
                unique_relations.append(relation)
        
        return unique_relations

class DocumentAnalyzer:
    """文档分析器"""
    
    def __init__(self, llm_client=None):
        self.llm_client = llm_client or MockLLMClient()
        self.relation_extractor = RelationExtractor(llm_client)
    
    def analyze_news_article(self, article_text: str) -> Dict[str, Any]:
        """分析新闻文章"""
        analysis = {
            "document_type": "news_article",
            "processed_at": datetime.now().isoformat(),
            "sentiment": self._analyze_sentiment(article_text),
            "entities": self._extract_entities(article_text),
            "relations": self.relation_extractor.extract_relations_from_text(article_text),
            "risk_indicators": self._identify_risk_indicators(article_text),
            "summary": self._generate_summary(article_text)
        }
        
        return analysis
    
    def analyze_judicial_document(self, document_text: str) -> Dict[str, Any]:
        """分析司法文书"""
        analysis = {
            "document_type": "judicial_document",
            "processed_at": datetime.now().isoformat(),
            "case_info": self._extract_case_info(document_text),
            "parties": self._extract_parties(document_text),
            "relations": self.relation_extractor.extract_relations_from_text(document_text),
            "judgment_result": self._extract_judgment(document_text),
            "risk_level": self._assess_judicial_risk(document_text)
        }
        
        return analysis
    
    def analyze_company_announcement(self, announcement_text: str) -> Dict[str, Any]:
        """分析企业公告"""
        analysis = {
            "document_type": "company_announcement",
            "processed_at": datetime.now().isoformat(),
            "announcement_type": self._classify_announcement(announcement_text),
            "key_events": self._extract_key_events(announcement_text),
            "relations": self.relation_extractor.extract_relations_from_text(announcement_text),
            "financial_impact": self._assess_financial_impact(announcement_text),
            "compliance_issues": self._identify_compliance_issues(announcement_text)
        }
        
        return analysis
    
    def _analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """情感分析"""
        prompt = f"请分析以下文本的情感倾向，并给出0-1的情感分数（0为负面，1为正面）：\n{text[:500]}"
        
        try:
            response = self.llm_client.generate_text(prompt)
            # 这里应该解析LLM的响应来获取情感分数
            # 简化实现
            negative_keywords = ["风险", "亏损", "违规", "诉讼", "债务", "破产"]
            positive_keywords = ["盈利", "增长", "合规", "优秀", "创新", "发展"]
            
            negative_count = sum(1 for keyword in negative_keywords if keyword in text)
            positive_count = sum(1 for keyword in positive_keywords if keyword in text)
            
            if negative_count + positive_count == 0:
                sentiment_score = 0.5
            else:
                sentiment_score = positive_count / (negative_count + positive_count)
            
            return {
                "score": sentiment_score,
                "label": "positive" if sentiment_score > 0.6 else "negative" if sentiment_score < 0.4 else "neutral",
                "confidence": 0.8
            }
        except Exception as e:
            logger.error(f"情感分析失败: {e}")
            return {"score": 0.5, "label": "neutral", "confidence": 0.0}
    
    def _extract_entities(self, text: str) -> List[Dict[str, Any]]:
        """实体抽取"""
        entities = []
        
        # 企业名称模式
        company_pattern = r"([A-Z\u4e00-\u9fff]+(?:公司|集团|企业|有限责任公司|股份有限公司|科技|投资))"
        companies = re.findall(company_pattern, text)
        
        for company in companies:
            entities.append({
                "text": company,
                "type": "company",
                "confidence": 0.8
            })
        
        # 人名模式（简化）
        person_pattern = r"([A-Z\u4e00-\u9fff]{2,4}(?:先生|女士|董事长|总经理|CEO)?)"
        persons = re.findall(person_pattern, text)
        
        for person in persons:
            if len(person) <= 4 and not any(keyword in person for keyword in ["公司", "集团", "企业"]):
                entities.append({
                    "text": person,
                    "type": "person",
                    "confidence": 0.6
                })
        
        return entities
    
    def _identify_risk_indicators(self, text: str) -> List[Dict[str, Any]]:
        """识别风险指标"""
        risk_indicators = []
        
        risk_keywords = {
            "financial_risk": ["亏损", "债务", "资金链", "现金流", "违约"],
            "operational_risk": ["停产", "罢工", "事故", "质量问题"],
            "legal_risk": ["诉讼", "违规", "处罚", "调查"],
            "reputation_risk": ["丑闻", "负面", "抗议", "抵制"]
        }
        
        for risk_type, keywords in risk_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    risk_indicators.append({
                        "type": risk_type,
                        "keyword": keyword,
                        "severity": "medium",  # 可以进一步细化
                        "context": self._extract_context(text, keyword)
                    })
        
        return risk_indicators
    
    def _extract_context(self, text: str, keyword: str) -> str:
        """提取关键词上下文"""
        index = text.find(keyword)
        if index != -1:
            start = max(0, index - 50)
            end = min(len(text), index + 50)
            return text[start:end].strip()
        return ""
    
    def _generate_summary(self, text: str) -> str:
        """生成摘要"""
        prompt = f"请为以下文本生成100字以内的摘要：\n{text[:1000]}"
        
        try:
            response = self.llm_client.generate_text(prompt, max_tokens=200)
            return response.strip()
        except Exception as e:
            logger.error(f"摘要生成失败: {e}")
            return "摘要生成失败"
    
    def _extract_case_info(self, text: str) -> Dict[str, Any]:
        """提取案件信息"""
        case_info = {}
        
        # 案件号
        case_number_pattern = r"案件号[:：]\s*([^\s\n]+)"
        match = re.search(case_number_pattern, text)
        if match:
            case_info["case_number"] = match.group(1)
        
        # 案件类型
        case_type_pattern = r"(民事|刑事|行政|经济).*?案"
        match = re.search(case_type_pattern, text)
        if match:
            case_info["case_type"] = match.group(1) + "案"
        
        # 审理法院
        court_pattern = r"(.*?法院)"
        match = re.search(court_pattern, text)
        if match:
            case_info["court"] = match.group(1)
        
        return case_info
    
    def _extract_parties(self, text: str) -> Dict[str, List[str]]:
        """提取当事人信息"""
        parties = {"plaintiffs": [], "defendants": []}
        
        # 原告
        plaintiff_pattern = r"原告[:：]\s*([^\n]+)"
        matches = re.findall(plaintiff_pattern, text)
        parties["plaintiffs"].extend(matches)
        
        # 被告
        defendant_pattern = r"被告[:：]\s*([^\n]+)"
        matches = re.findall(defendant_pattern, text)
        parties["defendants"].extend(matches)
        
        return parties
    
    def _extract_judgment(self, text: str) -> str:
        """提取判决结果"""
        judgment_pattern = r"判决如下[:：]\s*([^。]+)"
        match = re.search(judgment_pattern, text)
        if match:
            return match.group(1)
        return ""
    
    def _assess_judicial_risk(self, text: str) -> str:
        """评估司法风险"""
        high_risk_keywords = ["败诉", "赔偿", "刑事", "欺诈"]
        medium_risk_keywords = ["纠纷", "争议", "调解"]
        
        for keyword in high_risk_keywords:
            if keyword in text:
                return "high"
        
        for keyword in medium_risk_keywords:
            if keyword in text:
                return "medium"
        
        return "low"
    
    def _classify_announcement(self, text: str) -> str:
        """分类公告类型"""
        if any(keyword in text for keyword in ["年报", "财务报告", "业绩"]):
            return "financial_report"
        elif any(keyword in text for keyword in ["重组", "并购", "收购"]):
            return "merger_acquisition"
        elif any(keyword in text for keyword in ["董事", "高管", "人事"]):
            return "personnel_change"
        else:
            return "other"
    
    def _extract_key_events(self, text: str) -> List[str]:
        """提取关键事件"""
        event_patterns = [
            r"决定.*?([^。]+)",
            r"宣布.*?([^。]+)",
            r"计划.*?([^。]+)"
        ]
        
        events = []
        for pattern in event_patterns:
            matches = re.findall(pattern, text)
            events.extend(matches)
        
        return events[:5]  # 限制返回数量
    
    def _assess_financial_impact(self, text: str) -> str:
        """评估财务影响"""
        positive_keywords = ["增长", "盈利", "收益", "改善"]
        negative_keywords = ["亏损", "下降", "减少", "损失"]
        
        positive_count = sum(1 for keyword in positive_keywords if keyword in text)
        negative_count = sum(1 for keyword in negative_keywords if keyword in text)
        
        if positive_count > negative_count:
            return "positive"
        elif negative_count > positive_count:
            return "negative"
        else:
            return "neutral"
    
    def _identify_compliance_issues(self, text: str) -> List[str]:
        """识别合规问题"""
        compliance_keywords = ["违规", "处罚", "整改", "警告", "暂停"]
        issues = []
        
        for keyword in compliance_keywords:
            if keyword in text:
                context = self._extract_context(text, keyword)
                issues.append(f"{keyword}: {context}")
        
        return issues

class RiskExplainer:
    """风险解释器"""
    
    def __init__(self, llm_client=None):
        self.llm_client = llm_client or MockLLMClient()
    
    def explain_risk_score(self, entity_id: str, risk_score: float, 
                          risk_factors: List[Dict[str, Any]]) -> str:
        """解释风险评分"""
        
        factors_text = "\n".join([
            f"- {factor.get('type', '未知')}: {factor.get('description', '无描述')}"
            for factor in risk_factors
        ])
        
        prompt = f"""
        请为以下实体的风险评分提供详细解释：
        
        实体ID: {entity_id}
        风险评分: {risk_score:.2f}
        
        风险因子:
        {factors_text}
        
        请用通俗易懂的语言解释为什么该实体具有这样的风险评分，并提供具体的风险点分析。
        """
        
        try:
            explanation = self.llm_client.generate_text(prompt)
            return explanation
        except Exception as e:
            logger.error(f"风险解释生成失败: {e}")
            return f"该实体风险评分为{risk_score:.2f}，存在{len(risk_factors)}个风险因子。"
    
    def explain_contagion_path(self, path_info: Dict[str, Any]) -> str:
        """解释风险传染路径"""
        
        prompt = f"""
        请解释以下风险传染路径：
        
        源实体: {path_info.get('source_id')}
        目标实体: {path_info.get('target_id')}
        传染概率: {path_info.get('contagion_probability', 0):.2f}
        影响严重程度: {path_info.get('impact_severity', '未知')}
        
        请解释这条传染路径的风险机制和可能的影响。
        """
        
        try:
            explanation = self.llm_client.generate_text(prompt)
            return explanation
        except Exception as e:
            logger.error(f"传染路径解释生成失败: {e}")
            return "传染路径解释生成失败。"
    
    def generate_risk_report(self, entity_info: Dict[str, Any]) -> str:
        """生成风险报告"""
        
        prompt = f"""
        请基于以下信息生成一份企业风险分析报告：
        
        {json.dumps(entity_info, ensure_ascii=False, indent=2)}
        
        报告应该包括：
        1. 风险概述
        2. 主要风险点
        3. 风险传染分析
        4. 建议措施
        """
        
        try:
            report = self.llm_client.generate_text(prompt, max_tokens=2000)
            return report
        except Exception as e:
            logger.error(f"风险报告生成失败: {e}")
            return "风险报告生成失败。"
