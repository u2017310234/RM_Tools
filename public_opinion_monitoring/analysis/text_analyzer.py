"""
智能分析模块 - 文本分析、情感分析、实体识别
Intelligent Analysis Module - Text Analysis, Sentiment Analysis, NER
"""

import re
import jieba
import jieba.posseg as pseg
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import json
import logging
from collections import Counter, defaultdict
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity
import networkx as nx

@dataclass
class Entity:
    """实体信息结构"""
    text: str
    label: str
    start: int
    end: int
    confidence: float = 1.0

@dataclass
class Relation:
    """关系信息结构"""
    subject: str
    predicate: str
    object: str
    confidence: float = 1.0

@dataclass
class AnalysisResult:
    """分析结果结构"""
    article_id: str
    sentiment: Dict[str, float]  # {'positive': 0.1, 'neutral': 0.3, 'negative': 0.6}
    entities: List[Entity]
    relations: List[Relation]
    keywords: List[str]
    topics: List[str]
    risk_score: float
    summary: str

class SentimentAnalyzer:
    """情感分析器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.positive_words = self._load_sentiment_dict("positive")
        self.negative_words = self._load_sentiment_dict("negative")
        
    def _load_sentiment_dict(self, sentiment_type: str) -> set:
        """加载情感词典"""
        # 简化的情感词典，实际应用中应使用更完整的词典
        if sentiment_type == "positive":
            return {
                "好", "棒", "优秀", "成功", "增长", "提升", "改善", "盈利", "收益",
                "利好", "积极", "正面", "乐观", "强劲", "繁荣", "兴旺", "发展",
                "创新", "突破", "领先", "稳定", "可靠", "信任", "合作", "共赢"
            }
        else:
            return {
                "坏", "差", "失败", "下降", "减少", "亏损", "损失", "风险", "危机",
                "问题", "困难", "挑战", "负面", "消极", "悲观", "衰退", "萧条",
                "违规", "处罚", "罚款", "停产", "停牌", "退市", "破产", "倒闭",
                "欺诈", "造假", "腐败", "丑闻", "争议", "抗议", "投诉", "纠纷"
            }
    
    def analyze_sentiment(self, text: str) -> Dict[str, float]:
        """分析文本情感"""
        words = jieba.lcut(text)
        
        positive_count = sum(1 for word in words if word in self.positive_words)
        negative_count = sum(1 for word in words if word in self.negative_words)
        total_words = len(words)
        
        if total_words == 0:
            return {"positive": 0.0, "neutral": 1.0, "negative": 0.0}
        
        # 计算情感分数
        positive_score = positive_count / total_words
        negative_score = negative_count / total_words
        neutral_score = 1.0 - positive_score - negative_score
        
        # 归一化
        total_score = positive_score + negative_score + neutral_score
        if total_score > 0:
            positive_score /= total_score
            negative_score /= total_score
            neutral_score /= total_score
        
        return {
            "positive": positive_score,
            "neutral": neutral_score,
            "negative": negative_score
        }

class EntityRecognizer:
    """实体识别器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.company_patterns = self._load_company_patterns()
        self.person_patterns = self._load_person_patterns()
        self.location_patterns = self._load_location_patterns()
        
    def _load_company_patterns(self) -> List[str]:
        """加载公司名称模式"""
        return [
            r'[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*(?:\s+(?:Inc|Corp|Ltd|LLC|Co)\.?)?',
            r'[\u4e00-\u9fff]+(?:公司|集团|企业|有限公司|股份|控股|投资)',
            r'[\u4e00-\u9fff]{2,10}(?:银行|保险|证券|基金|信托)',
        ]
    
    def _load_person_patterns(self) -> List[str]:
        """加载人名模式"""
        return [
            r'[\u4e00-\u9fff]{2,4}(?:先生|女士|总裁|董事长|CEO|CFO|总经理)',
            r'(?:Mr\.|Ms\.|Dr\.)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?',
        ]
    
    def _load_location_patterns(self) -> List[str]:
        """加载地点模式"""
        return [
            r'[\u4e00-\u9fff]+(?:省|市|区|县|镇|街道)',
            r'[\u4e00-\u9fff]+(?:国|州)',
        ]
    
    def extract_entities(self, text: str) -> List[Entity]:
        """提取实体"""
        entities = []
        
        # 提取公司实体
        entities.extend(self._extract_by_patterns(text, self.company_patterns, "COMPANY"))
        
        # 提取人名实体
        entities.extend(self._extract_by_patterns(text, self.person_patterns, "PERSON"))
        
        # 提取地点实体
        entities.extend(self._extract_by_patterns(text, self.location_patterns, "LOCATION"))
        
        # 使用jieba分词提取其他实体
        entities.extend(self._extract_by_pos_tagging(text))
        
        return self._deduplicate_entities(entities)
    
    def _extract_by_patterns(self, text: str, patterns: List[str], label: str) -> List[Entity]:
        """基于正则模式提取实体"""
        entities = []
        for pattern in patterns:
            for match in re.finditer(pattern, text):
                entity = Entity(
                    text=match.group(),
                    label=label,
                    start=match.start(),
                    end=match.end(),
                    confidence=0.8
                )
                entities.append(entity)
        return entities
    
    def _extract_by_pos_tagging(self, text: str) -> List[Entity]:
        """基于词性标注提取实体"""
        entities = []
        words = pseg.cut(text)
        
        current_pos = 0
        for word, flag in words:
            if flag in ['nr', 'nrf', 'nrj']:  # 人名
                entity = Entity(
                    text=word,
                    label="PERSON",
                    start=current_pos,
                    end=current_pos + len(word),
                    confidence=0.6
                )
                entities.append(entity)
            elif flag in ['ns', 'nsf']:  # 地名
                entity = Entity(
                    text=word,
                    label="LOCATION",
                    start=current_pos,
                    end=current_pos + len(word),
                    confidence=0.6
                )
                entities.append(entity)
            elif flag in ['nt', 'nz']:  # 机构名
                entity = Entity(
                    text=word,
                    label="ORGANIZATION",
                    start=current_pos,
                    end=current_pos + len(word),
                    confidence=0.6
                )
                entities.append(entity)
            
            current_pos += len(word)
        
        return entities
    
    def _deduplicate_entities(self, entities: List[Entity]) -> List[Entity]:
        """实体去重"""
        unique_entities = []
        seen = set()
        
        for entity in entities:
            key = (entity.text, entity.label)
            if key not in seen:
                seen.add(key)
                unique_entities.append(entity)
        
        return unique_entities

class RelationExtractor:
    """关系抽取器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.relation_patterns = self._load_relation_patterns()
    
    def _load_relation_patterns(self) -> Dict[str, List[str]]:
        """加载关系模式"""
        return {
            "投资": [
                r'(.+?)(?:投资|收购|并购|参股)(.+?)',
                r'(.+?)(?:向|对)(.+?)投资',
            ],
            "合作": [
                r'(.+?)(?:与|和)(.+?)(?:合作|联手|携手)',
                r'(.+?)(?:签署|达成)(.+?)(?:协议|合同)',
            ],
            "竞争": [
                r'(.+?)(?:竞争对手|竞争)(.+?)',
                r'(.+?)(?:对抗|挑战)(.+?)',
            ],
            "管理": [
                r'(.+?)(?:担任|出任|被任命为)(.+?)(?:董事长|总裁|CEO)',
                r'(.+?)(?:领导|管理|负责)(.+?)',
            ],
            "违规": [
                r'(.+?)(?:违反|违规|触犯)(.+?)',
                r'(.+?)(?:被|遭到)(.+?)(?:处罚|罚款|调查)',
            ]
        }
    
    def extract_relations(self, text: str, entities: List[Entity]) -> List[Relation]:
        """提取关系"""
        relations = []
        
        # 基于模式的关系抽取
        for relation_type, patterns in self.relation_patterns.items():
            for pattern in patterns:
                for match in re.finditer(pattern, text):
                    if len(match.groups()) >= 2:
                        relation = Relation(
                            subject=match.group(1).strip(),
                            predicate=relation_type,
                            object=match.group(2).strip(),
                            confidence=0.7
                        )
                        relations.append(relation)
        
        # 基于实体共现的关系抽取
        relations.extend(self._extract_co_occurrence_relations(text, entities))
        
        return relations
    
    def _extract_co_occurrence_relations(self, text: str, entities: List[Entity]) -> List[Relation]:
        """基于实体共现抽取关系"""
        relations = []
        
        # 检查实体间的距离，如果在同一句子中出现，可能存在关系
        sentences = re.split(r'[。！？]', text)
        
        for sentence in sentences:
            sentence_entities = []
            for entity in entities:
                if entity.text in sentence:
                    sentence_entities.append(entity)
            
            # 为同一句子中的实体对生成潜在关系
            for i in range(len(sentence_entities)):
                for j in range(i + 1, len(sentence_entities)):
                    entity1 = sentence_entities[i]
                    entity2 = sentence_entities[j]
                    
                    # 基于实体类型推断关系类型
                    relation_type = self._infer_relation_type(entity1, entity2, sentence)
                    
                    if relation_type:
                        relation = Relation(
                            subject=entity1.text,
                            predicate=relation_type,
                            object=entity2.text,
                            confidence=0.5
                        )
                        relations.append(relation)
        
        return relations
    
    def _infer_relation_type(self, entity1: Entity, entity2: Entity, context: str) -> Optional[str]:
        """基于实体类型和上下文推断关系类型"""
        # 简化的关系推断逻辑
        if entity1.label == "COMPANY" and entity2.label == "COMPANY":
            if any(word in context for word in ["合作", "投资", "收购"]):
                return "商业关系"
        elif entity1.label == "PERSON" and entity2.label == "COMPANY":
            if any(word in context for word in ["董事长", "总裁", "CEO", "管理"]):
                return "任职关系"
        elif entity1.label == "COMPANY" and entity2.label == "LOCATION":
            return "地理关系"
        
        return None

class TopicClusterer:
    """话题聚类器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words=self._get_chinese_stopwords(),
            tokenizer=jieba.lcut
        )
    
    def _get_chinese_stopwords(self) -> List[str]:
        """获取中文停用词"""
        return [
            "的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都", "一",
            "个", "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有",
            "看", "好", "自己", "这", "那", "里", "所", "以", "时候", "可以", "能",
            "这个", "什么", "现在", "知道", "这样", "来", "因为", "还是", "比较"
        ]
    
    def cluster_articles(self, articles: List[Dict], n_clusters: int = 5) -> Dict[int, List[str]]:
        """对文章进行话题聚类"""
        if len(articles) < n_clusters:
            n_clusters = len(articles)
        
        # 提取文本内容
        texts = [article.get('content', '') for article in articles]
        
        # TF-IDF向量化
        tfidf_matrix = self.vectorizer.fit_transform(texts)
        
        # K-means聚类
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        cluster_labels = kmeans.fit_predict(tfidf_matrix)
        
        # 生成话题关键词
        clusters = defaultdict(list)
        feature_names = self.vectorizer.get_feature_names_out()
        
        for i, label in enumerate(cluster_labels):
            clusters[label].append(i)
        
        # 为每个聚类生成代表性关键词
        topic_keywords = {}
        for cluster_id, article_indices in clusters.items():
            cluster_center = kmeans.cluster_centers_[cluster_id]
            top_indices = cluster_center.argsort()[-10:][::-1]
            keywords = [feature_names[i] for i in top_indices]
            topic_keywords[cluster_id] = keywords
        
        return topic_keywords

class RiskScorer:
    """风险评分器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.risk_keywords = self._load_risk_keywords()
        self.risk_weights = self._load_risk_weights()
    
    def _load_risk_keywords(self) -> Dict[str, List[str]]:
        """加载风险关键词"""
        return {
            "财务风险": ["亏损", "债务", "破产", "资金链", "现金流", "违约", "坏账"],
            "法律风险": ["诉讼", "起诉", "违法", "处罚", "罚款", "调查", "涉嫌"],
            "运营风险": ["停产", "事故", "质量", "召回", "安全", "环保", "污染"],
            "市场风险": ["下跌", "暴跌", "抛售", "做空", "退市", "停牌", "波动"],
            "声誉风险": ["丑闻", "欺诈", "造假", "腐败", "舞弊", "内幕", "操纵"]
        }
    
    def _load_risk_weights(self) -> Dict[str, float]:
        """加载风险权重"""
        return {
            "财务风险": 0.3,
            "法律风险": 0.25,
            "运营风险": 0.2,
            "市场风险": 0.15,
            "声誉风险": 0.1
        }
    
    def calculate_risk_score(self, text: str, sentiment: Dict[str, float]) -> float:
        """计算风险评分"""
        words = jieba.lcut(text)
        total_score = 0.0
        
        # 基于关键词的风险评分
        for risk_type, keywords in self.risk_keywords.items():
            keyword_count = sum(1 for word in words if word in keywords)
            if keyword_count > 0:
                risk_score = min(keyword_count / len(words) * 10, 1.0)
                weighted_score = risk_score * self.risk_weights[risk_type]
                total_score += weighted_score
        
        # 基于情感的风险调整
        negative_sentiment = sentiment.get("negative", 0.0)
        sentiment_multiplier = 1.0 + negative_sentiment
        
        total_score *= sentiment_multiplier
        
        # 确保分数在0-1之间
        return min(max(total_score, 0.0), 1.0)

class TextAnalyzer:
    """文本分析器主类"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.sentiment_analyzer = SentimentAnalyzer()
        self.entity_recognizer = EntityRecognizer()
        self.relation_extractor = RelationExtractor()
        self.topic_clusterer = TopicClusterer()
        self.risk_scorer = RiskScorer()
    
    def analyze_article(self, article: Dict) -> AnalysisResult:
        """分析单篇文章"""
        text = article.get('content', '')
        title = article.get('title', '')
        full_text = title + ' ' + text
        
        # 情感分析
        sentiment = self.sentiment_analyzer.analyze_sentiment(full_text)
        
        # 实体识别
        entities = self.entity_recognizer.extract_entities(full_text)
        
        # 关系抽取
        relations = self.relation_extractor.extract_relations(full_text, entities)
        
        # 关键词提取
        keywords = self._extract_keywords(full_text)
        
        # 风险评分
        risk_score = self.risk_scorer.calculate_risk_score(full_text, sentiment)
        
        # 生成摘要
        summary = self._generate_summary(full_text)
        
        return AnalysisResult(
            article_id=article.get('id', ''),
            sentiment=sentiment,
            entities=entities,
            relations=relations,
            keywords=keywords,
            topics=[],  # 单篇文章暂不做话题分类
            risk_score=risk_score,
            summary=summary
        )
    
    def analyze_batch(self, articles: List[Dict]) -> List[AnalysisResult]:
        """批量分析文章"""
        results = []
        
        # 单篇分析
        for article in articles:
            result = self.analyze_article(article)
            results.append(result)
        
        # 话题聚类
        if len(articles) > 1:
            topic_keywords = self.topic_clusterer.cluster_articles(articles)
            
            # 为每篇文章分配话题
            for i, result in enumerate(results):
                # 简化的话题分配逻辑
                best_topic = 0
                best_score = 0
                
                for topic_id, keywords in topic_keywords.items():
                    score = sum(1 for keyword in keywords 
                              if keyword in result.keywords)
                    if score > best_score:
                        best_score = score
                        best_topic = topic_id
                
                result.topics = topic_keywords.get(best_topic, [])
        
        return results
    
    def _extract_keywords(self, text: str, top_k: int = 10) -> List[str]:
        """提取关键词"""
        words = jieba.lcut(text)
        
        # 过滤停用词和标点
        stopwords = self.topic_clusterer._get_chinese_stopwords()
        filtered_words = [
            word for word in words 
            if len(word) > 1 and word not in stopwords and word.isalnum()
        ]
        
        # 统计词频
        word_counts = Counter(filtered_words)
        
        # 返回top_k个关键词
        return [word for word, count in word_counts.most_common(top_k)]
    
    def _generate_summary(self, text: str, max_length: int = 100) -> str:
        """生成文章摘要"""
        # 简化的摘要生成：取前max_length个字符
        summary = text[:max_length]
        if len(text) > max_length:
            summary += "..."
        return summary.strip()

# 使用示例
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # 示例文章
    sample_article = {
        'id': 'test_001',
        'title': '某大型企业Q3财报超预期，股价大涨15%',
        'content': '''
        某大型制造企业昨日发布第三季度财报，营收达到500亿元，同比增长15%，
        超出市场预期。公司CEO张先生表示，得益于产品创新和市场拓展，
        公司业绩持续向好。受此消息影响，公司股价今日大涨15%，
        创近一年来新高。分析师认为，该公司未来发展前景乐观。
        '''
    }
    
    # 创建分析器
    analyzer = TextAnalyzer()
    
    # 分析文章
    result = analyzer.analyze_article(sample_article)
    
    print("分析结果:")
    print(f"情感分析: {result.sentiment}")
    print(f"实体识别: {[e.text + '(' + e.label + ')' for e in result.entities]}")
    print(f"关系抽取: {[(r.subject, r.predicate, r.object) for r in result.relations]}")
    print(f"关键词: {result.keywords}")
    print(f"风险评分: {result.risk_score:.2f}")
    print(f"摘要: {result.summary}")
