"""
AI替代风险评估模块
专门识别在人工智能时代容易被替代的项目和行业
"""

import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum

class AIDisruptionLevel(Enum):
    """AI颠覆风险等级"""
    MINIMAL = "minimal"      # 极低风险：AI难以替代
    LOW = "low"             # 低风险：AI影响有限
    MODERATE = "moderate"    # 中等风险：部分被AI替代
    HIGH = "high"           # 高风险：大部分被AI替代
    CRITICAL = "critical"   # 极高风险：几乎完全被AI替代

class AITechnology(Enum):
    """AI技术类型"""
    GENERATIVE_AI = "generative_ai"        # 生成式AI
    COMPUTER_VISION = "computer_vision"    # 计算机视觉
    NATURAL_LANGUAGE = "natural_language"  # 自然语言处理
    MACHINE_LEARNING = "machine_learning"  # 机器学习
    ROBOTICS = "robotics"                  # 机器人技术
    AUTOMATION = "automation"              # 自动化技术

@dataclass
class AIDisruptionFactor:
    """AI颠覆因子"""
    factor_name: str
    weight: float
    description: str
    ai_technologies: List[AITechnology]

@dataclass
class IndustryAIProfile:
    """行业AI画像"""
    industry_name: str
    disruption_level: AIDisruptionLevel
    key_vulnerabilities: List[str]
    ai_adoption_timeline: str
    defensive_strategies: List[str]
    replacement_probability: float  # 0-1之间

@dataclass
class AIRiskAssessment:
    """AI风险评估结果"""
    project_name: str
    industry: str
    overall_risk_score: float  # 0-10分
    disruption_level: AIDisruptionLevel
    time_horizon: str  # 预计被替代时间
    risk_factors: List[Dict[str, Any]]
    mitigation_strategies: List[str]
    investment_recommendation: str

class AIDisruptionRiskAnalyzer:
    """
    AI替代风险分析器
    """
    
    def __init__(self):
        """初始化AI替代风险分析器"""
        self.industry_profiles = {}
        self.disruption_factors = {}
        self.ai_capability_matrix = {}
        
        # 初始化行业AI画像
        self._initialize_industry_profiles()
        
        # 初始化颠覆因子
        self._initialize_disruption_factors()
        
        # 初始化AI能力矩阵
        self._initialize_ai_capability_matrix()
    
    def _initialize_industry_profiles(self):
        """初始化行业AI画像"""
        self.industry_profiles = {
            "制造业": IndustryAIProfile(
                industry_name="制造业",
                disruption_level=AIDisruptionLevel.HIGH,
                key_vulnerabilities=[
                    "重复性生产工作", "质量检测", "库存管理", "生产计划优化"
                ],
                ai_adoption_timeline="2-5年",
                defensive_strategies=[
                    "向高端制造转型", "增强人机协作", "开发独特工艺",
                    "投资智能制造", "培养AI运维人才"
                ],
                replacement_probability=0.75
            ),
            "金融服务": IndustryAIProfile(
                industry_name="金融服务",
                disruption_level=AIDisruptionLevel.HIGH,
                key_vulnerabilities=[
                    "数据分析", "风险评估", "客户服务", "交易执行", "合规检查"
                ],
                ai_adoption_timeline="1-3年",
                defensive_strategies=[
                    "专注复杂决策", "加强客户关系", "开发AI工具",
                    "监管科技创新", "个性化服务"
                ],
                replacement_probability=0.70
            ),
            "零售业": IndustryAIProfile(
                industry_name="零售业",
                disruption_level=AIDisruptionLevel.MODERATE,
                key_vulnerabilities=[
                    "库存管理", "价格优化", "客户推荐", "供应链管理"
                ],
                ai_adoption_timeline="3-5年",
                defensive_strategies=[
                    "体验式零售", "本地化服务", "社群营销",
                    "线上线下融合", "个性化定制"
                ],
                replacement_probability=0.55
            ),
            "医疗健康": IndustryAIProfile(
                industry_name="医疗健康",
                disruption_level=AIDisruptionLevel.MODERATE,
                key_vulnerabilities=[
                    "影像诊断", "药物发现", "病例分析", "健康监测"
                ],
                ai_adoption_timeline="5-10年",
                defensive_strategies=[
                    "人文关怀", "复杂手术", "心理治疗",
                    "AI辅助诊疗", "精准医疗"
                ],
                replacement_probability=0.45
            ),
            "教育": IndustryAIProfile(
                industry_name="教育",
                disruption_level=AIDisruptionLevel.MODERATE,
                key_vulnerabilities=[
                    "标准化教学", "作业批改", "学习评估", "内容生成"
                ],
                ai_adoption_timeline="3-7年",
                defensive_strategies=[
                    "个性化指导", "创意培养", "情感教育",
                    "实践教学", "师生互动"
                ],
                replacement_probability=0.50
            ),
            "媒体娱乐": IndustryAIProfile(
                industry_name="媒体娱乐",
                disruption_level=AIDisruptionLevel.HIGH,
                key_vulnerabilities=[
                    "内容创作", "新闻写作", "视频制作", "音乐创作"
                ],
                ai_adoption_timeline="1-3年",
                defensive_strategies=[
                    "原创IP开发", "真人表演", "互动娱乐",
                    "情感内容", "文化价值"
                ],
                replacement_probability=0.65
            ),
            "交通运输": IndustryAIProfile(
                industry_name="交通运输",
                disruption_level=AIDisruptionLevel.HIGH,
                key_vulnerabilities=[
                    "驾驶操作", "路线规划", "调度管理", "维护检测"
                ],
                ai_adoption_timeline="5-10年",
                defensive_strategies=[
                    "复杂路况驾驶", "客户服务", "安全监管",
                    "基础设施维护", "应急处理"
                ],
                replacement_probability=0.80
            ),
            "房地产": IndustryAIProfile(
                industry_name="房地产",
                disruption_level=AIDisruptionLevel.LOW,
                key_vulnerabilities=[
                    "市场分析", "价格评估", "客户匹配", "物业管理"
                ],
                ai_adoption_timeline="5-10年",
                defensive_strategies=[
                    "地段价值", "建筑设计", "客户关系",
                    "项目管理", "政策理解"
                ],
                replacement_probability=0.30
            ),
            "能源": IndustryAIProfile(
                industry_name="能源",
                disruption_level=AIDisruptionLevel.MODERATE,
                key_vulnerabilities=[
                    "需求预测", "设备维护", "电网管理", "资源勘探"
                ],
                ai_adoption_timeline="3-7年",
                defensive_strategies=[
                    "新能源开发", "复杂工程", "安全管理",
                    "政策合规", "环境保护"
                ],
                replacement_probability=0.40
            ),
            "农业": IndustryAIProfile(
                industry_name="农业",
                disruption_level=AIDisruptionLevel.MODERATE,
                key_vulnerabilities=[
                    "作物监测", "病虫害识别", "收获时机", "资源配置"
                ],
                ai_adoption_timeline="5-10年",
                defensive_strategies=[
                    "精准农业", "生态种植", "品牌农产品",
                    "直播销售", "乡村旅游"
                ],
                replacement_probability=0.45
            )
        }
    
    def _initialize_disruption_factors(self):
        """初始化颠覆因子"""
        self.disruption_factors = {
            "工作标准化程度": AIDisruptionFactor(
                factor_name="工作标准化程度",
                weight=0.25,
                description="工作流程越标准化，越容易被AI替代",
                ai_technologies=[AITechnology.MACHINE_LEARNING, AITechnology.AUTOMATION]
            ),
            "数据依赖程度": AIDisruptionFactor(
                factor_name="数据依赖程度",
                weight=0.20,
                description="依赖数据分析的工作更容易被AI取代",
                ai_technologies=[AITechnology.MACHINE_LEARNING, AITechnology.NATURAL_LANGUAGE]
            ),
            "创意需求": AIDisruptionFactor(
                factor_name="创意需求",
                weight=0.15,
                description="需要高度创意的工作相对安全",
                ai_technologies=[AITechnology.GENERATIVE_AI]
            ),
            "人际互动": AIDisruptionFactor(
                factor_name="人际互动",
                weight=0.15,
                description="需要复杂人际交往的工作较难被替代",
                ai_technologies=[AITechnology.NATURAL_LANGUAGE]
            ),
            "物理操作": AIDisruptionFactor(
                factor_name="物理操作",
                weight=0.10,
                description="需要精细物理操作的工作",
                ai_technologies=[AITechnology.ROBOTICS, AITechnology.COMPUTER_VISION]
            ),
            "决策复杂性": AIDisruptionFactor(
                factor_name="决策复杂性",
                weight=0.15,
                description="复杂决策工作的AI替代难度",
                ai_technologies=[AITechnology.MACHINE_LEARNING]
            )
        }
    
    def _initialize_ai_capability_matrix(self):
        """初始化AI能力矩阵"""
        self.ai_capability_matrix = {
            "数据处理能力": {
                "当前水平": 0.95,
                "发展速度": 0.05,  # 年增长率
                "应用领域": ["金融分析", "市场研究", "风险评估"]
            },
            "模式识别能力": {
                "当前水平": 0.90,
                "发展速度": 0.08,
                "应用领域": ["图像识别", "语音识别", "异常检测"]
            },
            "自然语言处理": {
                "当前水平": 0.85,
                "发展速度": 0.12,
                "应用领域": ["内容生成", "翻译", "客服"]
            },
            "决策优化": {
                "当前水平": 0.75,
                "发展速度": 0.10,
                "应用领域": ["资源配置", "路径规划", "投资决策"]
            },
            "创意生成": {
                "当前水平": 0.60,
                "发展速度": 0.15,
                "应用领域": ["内容创作", "设计", "营销"]
            },
            "情感理解": {
                "当前水平": 0.40,
                "发展速度": 0.08,
                "应用领域": ["心理咨询", "教育", "娱乐"]
            },
            "物理操作": {
                "当前水平": 0.70,
                "发展速度": 0.06,
                "应用领域": ["制造业", "物流", "农业"]
            }
        }
    
    def assess_project_ai_risk(self, project_data: Dict[str, Any]) -> AIRiskAssessment:
        """
        评估项目的AI替代风险
        
        :param project_data: 项目数据
        :return: AI风险评估结果
        """
        print(f"开始评估项目 '{project_data.get('project_name', '未知')}' 的AI替代风险...")
        
        # 获取项目基本信息
        project_name = project_data.get('project_name', '未知项目')
        industry = project_data.get('industry', '其他')
        business_model = project_data.get('business_model', '')
        target_market = project_data.get('target_market', '')
        technology_stack = project_data.get('technology_stack', [])
        
        # 行业基础风险评估
        industry_risk = self._assess_industry_risk(industry)
        
        # 业务模式风险评估
        business_risk = self._assess_business_model_risk(business_model, technology_stack)
        
        # 市场环境风险评估
        market_risk = self._assess_market_environment_risk(target_market, industry)
        
        # 技术准备度评估
        tech_risk = self._assess_technology_readiness(industry, technology_stack)
        
        # 综合风险评分
        overall_score = self._calculate_overall_risk_score(
            industry_risk, business_risk, market_risk, tech_risk
        )
        
        # 确定颠覆等级
        disruption_level = self._determine_disruption_level(overall_score)
        
        # 预测时间范围
        time_horizon = self._predict_disruption_timeline(industry, overall_score)
        
        # 识别具体风险因子
        risk_factors = self._identify_risk_factors(project_data, industry_risk)
        
        # 生成缓解策略
        mitigation_strategies = self._generate_mitigation_strategies(
            industry, disruption_level, risk_factors
        )
        
        # 投资建议
        investment_recommendation = self._generate_investment_recommendation(
            overall_score, disruption_level, industry
        )
        
        assessment = AIRiskAssessment(
            project_name=project_name,
            industry=industry,
            overall_risk_score=overall_score,
            disruption_level=disruption_level,
            time_horizon=time_horizon,
            risk_factors=risk_factors,
            mitigation_strategies=mitigation_strategies,
            investment_recommendation=investment_recommendation
        )
        
        print(f"AI替代风险评估完成，风险等级: {disruption_level.value}")
        return assessment
    
    def _assess_industry_risk(self, industry: str) -> Dict[str, Any]:
        """评估行业基础风险"""
        profile = self.industry_profiles.get(industry)
        
        if profile:
            return {
                'base_score': profile.replacement_probability * 10,
                'disruption_level': profile.disruption_level,
                'vulnerabilities': profile.key_vulnerabilities,
                'timeline': profile.ai_adoption_timeline
            }
        else:
            # 默认中等风险
            return {
                'base_score': 5.0,
                'disruption_level': AIDisruptionLevel.MODERATE,
                'vulnerabilities': ['数据处理', '重复性工作'],
                'timeline': '5-10年'
            }
    
    def _assess_business_model_risk(self, business_model: str, technology_stack: List[str]) -> Dict[str, Any]:
        """评估业务模式风险"""
        risk_score = 5.0  # 基础分数
        risk_factors = []
        
        # 基于业务模式的风险评估
        high_risk_models = ['数据分析服务', '标准化软件', '重复性服务', '中介平台']
        low_risk_models = ['创意设计', '咨询服务', '定制化产品', '人际服务']
        
        if any(model in business_model for model in high_risk_models):
            risk_score += 2.0
            risk_factors.append('业务模式易于标准化')
        
        if any(model in business_model for model in low_risk_models):
            risk_score -= 1.5
            risk_factors.append('业务模式需要人工创意')
        
        # 基于技术栈的风险评估
        ai_ready_tech = ['机器学习', '人工智能', '大数据', '自动化']
        if any(tech in str(technology_stack) for tech in ai_ready_tech):
            risk_score += 1.0
            risk_factors.append('技术栈已经AI化')
        
        return {
            'score': min(max(risk_score, 0), 10),
            'factors': risk_factors
        }
    
    def _assess_market_environment_risk(self, target_market: str, industry: str) -> Dict[str, Any]:
        """评估市场环境风险"""
        risk_score = 5.0
        market_factors = []
        
        # 市场成熟度评估
        mature_markets = ['金融', '制造', '零售']
        emerging_markets = ['生物技术', '新能源', '航空航天']
        
        if industry in mature_markets:
            risk_score += 1.0
            market_factors.append('成熟市场，AI投入充足')
        
        if industry in emerging_markets:
            risk_score -= 0.5
            market_factors.append('新兴市场，AI应用相对滞后')
        
        # 竞争环境评估
        if 'B2B' in target_market:
            risk_score += 0.5
            market_factors.append('B2B市场，标准化程度高')
        
        if 'B2C' in target_market:
            risk_score -= 0.5
            market_factors.append('B2C市场，个性化需求高')
        
        return {
            'score': min(max(risk_score, 0), 10),
            'factors': market_factors
        }
    
    def _assess_technology_readiness(self, industry: str, technology_stack: List[str]) -> Dict[str, Any]:
        """评估技术成熟度风险"""
        risk_score = 5.0
        tech_factors = []
        
        # 获取行业相关的AI能力
        relevant_capabilities = []
        
        if industry in ['金融服务', '咨询']:
            relevant_capabilities = ['数据处理能力', '决策优化']
        elif industry in ['媒体娱乐', '广告']:
            relevant_capabilities = ['创意生成', '自然语言处理']
        elif industry in ['制造业', '物流']:
            relevant_capabilities = ['物理操作', '模式识别能力']
        elif industry in ['医疗健康', '教育']:
            relevant_capabilities = ['模式识别能力', '情感理解']
        else:
            relevant_capabilities = ['数据处理能力', '模式识别能力']
        
        # 计算技术成熟度影响
        for capability in relevant_capabilities:
            if capability in self.ai_capability_matrix:
                capability_level = self.ai_capability_matrix[capability]['当前水平']
                risk_score += capability_level * 2  # 技术越成熟，风险越高
                tech_factors.append(f'{capability}技术成熟度: {capability_level:.0%}')
        
        return {
            'score': min(max(risk_score, 0), 10),
            'factors': tech_factors
        }
    
    def _calculate_overall_risk_score(self, industry_risk: Dict, business_risk: Dict,
                                    market_risk: Dict, tech_risk: Dict) -> float:
        """计算综合风险评分"""
        # 权重分配
        weights = {
            'industry': 0.35,
            'business': 0.25,
            'market': 0.20,
            'technology': 0.20
        }
        
        overall_score = (
            industry_risk['base_score'] * weights['industry'] +
            business_risk['score'] * weights['business'] +
            market_risk['score'] * weights['market'] +
            tech_risk['score'] * weights['technology']
        )
        
        return round(min(max(overall_score, 0), 10), 2)
    
    def _determine_disruption_level(self, overall_score: float) -> AIDisruptionLevel:
        """确定颠覆等级"""
        if overall_score >= 8.5:
            return AIDisruptionLevel.CRITICAL
        elif overall_score >= 7.0:
            return AIDisruptionLevel.HIGH
        elif overall_score >= 5.0:
            return AIDisruptionLevel.MODERATE
        elif overall_score >= 3.0:
            return AIDisruptionLevel.LOW
        else:
            return AIDisruptionLevel.MINIMAL
    
    def _predict_disruption_timeline(self, industry: str, risk_score: float) -> str:
        """预测颠覆时间线"""
        profile = self.industry_profiles.get(industry)
        base_timeline = profile.ai_adoption_timeline if profile else "5-10年"
        
        # 根据风险评分调整时间线
        if risk_score >= 8.0:
            return "1-2年"
        elif risk_score >= 6.5:
            return "2-3年"
        elif risk_score >= 5.0:
            return "3-5年"
        else:
            return base_timeline
    
    def _identify_risk_factors(self, project_data: Dict, industry_risk: Dict) -> List[Dict[str, Any]]:
        """识别具体风险因子"""
        risk_factors = []
        
        # 行业风险因子
        for vulnerability in industry_risk.get('vulnerabilities', []):
            risk_factors.append({
                'category': '行业风险',
                'factor': vulnerability,
                'impact': 'high',
                'ai_technology': self._map_vulnerability_to_ai(vulnerability)
            })
        
        # 业务模式风险因子
        business_model = project_data.get('business_model', '')
        if '数据' in business_model or '分析' in business_model:
            risk_factors.append({
                'category': '业务模式风险',
                'factor': '数据驱动业务模式',
                'impact': 'high',
                'ai_technology': 'machine_learning'
            })
        
        # 技术栈风险因子
        technology_stack = project_data.get('technology_stack', [])
        if any('传统' in tech for tech in technology_stack):
            risk_factors.append({
                'category': '技术风险',
                'factor': '传统技术栈',
                'impact': 'medium',
                'ai_technology': 'automation'
            })
        
        return risk_factors
    
    def _map_vulnerability_to_ai(self, vulnerability: str) -> str:
        """映射漏洞到AI技术"""
        mapping = {
            '数据分析': 'machine_learning',
            '质量检测': 'computer_vision',
            '客户服务': 'natural_language',
            '内容创作': 'generative_ai',
            '重复性生产工作': 'robotics',
            '库存管理': 'automation'
        }
        
        for key, value in mapping.items():
            if key in vulnerability:
                return value
        
        return 'machine_learning'  # 默认
    
    def _generate_mitigation_strategies(self, industry: str, disruption_level: AIDisruptionLevel,
                                      risk_factors: List[Dict]) -> List[str]:
        """生成缓解策略"""
        strategies = []
        
        # 获取行业防御策略
        profile = self.industry_profiles.get(industry)
        if profile:
            strategies.extend(profile.defensive_strategies)
        
        # 基于颠覆等级的通用策略
        if disruption_level in [AIDisruptionLevel.HIGH, AIDisruptionLevel.CRITICAL]:
            strategies.extend([
                "立即启动数字化转型",
                "投资AI技术成为使用者而非被替代者",
                "重新定位到AI难以替代的领域",
                "建立人机协作模式"
            ])
        elif disruption_level == AIDisruptionLevel.MODERATE:
            strategies.extend([
                "监控AI技术发展",
                "逐步提升业务复杂度",
                "加强客户关系维护",
                "开发差异化服务"
            ])
        else:
            strategies.extend([
                "保持技术领先优势",
                "关注AI应用机会",
                "维持核心竞争力"
            ])
        
        # 基于具体风险因子的策略
        for factor in risk_factors:
            if factor['category'] == '数据风险':
                strategies.append("建立专有数据护城河")
            elif factor['category'] == '技术风险':
                strategies.append("升级技术架构")
        
        return list(set(strategies))  # 去重
    
    def _generate_investment_recommendation(self, risk_score: float, 
                                          disruption_level: AIDisruptionLevel, 
                                          industry: str) -> str:
        """生成投资建议"""
        if disruption_level == AIDisruptionLevel.CRITICAL:
            return "强烈建议谨慎投资：该项目面临极高的AI替代风险，建议寻找其他投资机会或要求项目方提供详细的AI应对策略"
        
        elif disruption_level == AIDisruptionLevel.HIGH:
            return "建议谨慎投资：项目存在较高AI替代风险，建议要求项目方制定明确的转型计划，投资条款应包含风险对冲条款"
        
        elif disruption_level == AIDisruptionLevel.MODERATE:
            return "可考虑投资：项目存在中等AI替代风险，建议密切关注AI技术发展，投资决策应考虑3-5年的退出时间表"
        
        elif disruption_level == AIDisruptionLevel.LOW:
            return "推荐投资：项目AI替代风险较低，但仍建议项目方积极拥抱AI技术，将其作为提升效率的工具"
        
        else:
            return "强烈推荐投资：项目AI替代风险极低，该领域可能受益于AI技术发展，建议长期投资"
    
    def generate_ai_risk_report(self, assessment: AIRiskAssessment) -> Dict[str, Any]:
        """生成AI风险评估报告"""
        report = {
            'report_id': f"AI_RISK_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'generation_time': datetime.now().isoformat(),
            'project_summary': {
                'project_name': assessment.project_name,
                'industry': assessment.industry,
                'overall_risk_score': assessment.overall_risk_score,
                'disruption_level': assessment.disruption_level.value
            },
            'risk_analysis': {
                'time_horizon': assessment.time_horizon,
                'key_risk_factors': assessment.risk_factors,
                'industry_vulnerabilities': self.industry_profiles.get(
                    assessment.industry, 
                    IndustryAIProfile("其他", AIDisruptionLevel.MODERATE, [], "5-10年", [], 0.5)
                ).key_vulnerabilities
            },
            'mitigation_plan': {
                'strategies': assessment.mitigation_strategies,
                'priority_actions': self._prioritize_mitigation_actions(assessment),
                'investment_conditions': self._generate_investment_conditions(assessment)
            },
            'investment_recommendation': {
                'recommendation': assessment.investment_recommendation,
                'confidence_level': self._calculate_confidence_level(assessment),
                'monitoring_indicators': self._generate_monitoring_indicators(assessment)
            }
        }
        
        return report
    
    def _prioritize_mitigation_actions(self, assessment: AIRiskAssessment) -> List[Dict[str, str]]:
        """优先级排序的缓解行动"""
        actions = []
        
        if assessment.disruption_level in [AIDisruptionLevel.HIGH, AIDisruptionLevel.CRITICAL]:
            actions.append({
                'priority': 'high',
                'action': '立即制定AI应对策略',
                'timeline': '1-3个月'
            })
            actions.append({
                'priority': 'high', 
                'action': '评估业务模式转型可能性',
                'timeline': '3-6个月'
            })
        
        actions.append({
            'priority': 'medium',
            'action': '建立AI技术监控机制',
            'timeline': '6-12个月'
        })
        
        return actions
    
    def _generate_investment_conditions(self, assessment: AIRiskAssessment) -> List[str]:
        """生成投资条件"""
        conditions = []
        
        if assessment.disruption_level == AIDisruptionLevel.CRITICAL:
            conditions.extend([
                "项目方必须提供详细的AI风险应对计划",
                "设置18-24个月的强制退出条款",
                "要求定期AI风险评估报告"
            ])
        elif assessment.disruption_level == AIDisruptionLevel.HIGH:
            conditions.extend([
                "项目方需制定AI技术采用路线图",
                "设置36个月的业绩保护条款",
                "要求建立AI技术合作关系"
            ])
        
        return conditions
    
    def _calculate_confidence_level(self, assessment: AIRiskAssessment) -> str:
        """计算评估置信度"""
        # 基于行业数据完整性和评估因子数量
        if len(assessment.risk_factors) >= 5:
            return "高"
        elif len(assessment.risk_factors) >= 3:
            return "中"
        else:
            return "低"
    
    def _generate_monitoring_indicators(self, assessment: AIRiskAssessment) -> List[str]:
        """生成监控指标"""
        indicators = [
            "AI技术在该行业的应用突破",
            "竞争对手的AI技术采用情况",
            "项目业务核心流程的自动化程度",
            "相关AI工具的成本下降趋势"
        ]
        
        # 基于具体行业添加指标
        if assessment.industry == "金融服务":
            indicators.extend([
                "算法交易比例变化",
                "智能投顾用户增长率",
                "监管对AI应用的政策变化"
            ])
        elif assessment.industry == "制造业":
            indicators.extend([
                "工业机器人部署密度",
                "智能制造标准发布",
                "人工成本vs自动化成本比较"
            ])
        
        return indicators

# 示例用法
if __name__ == '__main__':
    print("=== AI替代风险评估演示 ===")
    
    # 创建AI替代风险分析器
    analyzer = AIDisruptionRiskAnalyzer()
    
    # 模拟项目数据
    test_projects = [
        {
            'project_name': '智能客服平台',
            'industry': '金融服务',
            'business_model': '为银行提供AI客服解决方案',
            'target_market': 'B2B金融机构',
            'technology_stack': ['自然语言处理', '机器学习', '云计算'],
            'investment_amount': 5000000
        },
        {
            'project_name': '手工艺品电商平台',
            'industry': '零售业',
            'business_model': '连接手工艺人和消费者的创意产品平台',
            'target_market': 'B2C个性化消费',
            'technology_stack': ['传统电商技术', '社交媒体集成'],
            'investment_amount': 2000000
        },
        {
            'project_name': '自动化生产线',
            'industry': '制造业',
            'business_model': '标准化制造产品的自动化生产',
            'target_market': 'B2B制造企业',
            'technology_stack': ['工业机器人', '传感器', '数据分析'],
            'investment_amount': 10000000
        }
    ]
    
    # 评估每个项目
    for project in test_projects:
        print(f"\n{'='*50}")
        print(f"评估项目: {project['project_name']}")
        print(f"{'='*50}")
        
        # 执行AI风险评估
        assessment = analyzer.assess_project_ai_risk(project)
        
        # 显示评估结果
        print(f"\n项目: {assessment.project_name}")
        print(f"行业: {assessment.industry}")
        print(f"AI替代风险评分: {assessment.overall_risk_score}/10")
        print(f"风险等级: {assessment.disruption_level.value}")
        print(f"预计时间范围: {assessment.time_horizon}")
        
        print(f"\n主要风险因子:")
        for factor in assessment.risk_factors[:3]:  # 显示前3个
            print(f"- {factor['factor']} ({factor['category']})")
        
        print(f"\n缓解策略:")
        for strategy in assessment.mitigation_strategies[:3]:  # 显示前3个
            print(f"- {strategy}")
        
        print(f"\n投资建议:")
        print(f"{assessment.investment_recommendation}")
        
        # 生成详细报告
        report = analyzer.generate_ai_risk_report(assessment)
        print(f"\n报告ID: {report['report_id']}")
        print(f"置信度: {report['investment_recommendation']['confidence_level']}")
