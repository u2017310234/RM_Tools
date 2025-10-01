import numpy as np
from .ai_disruption_risk import AIDisruptionRiskAnalyzer

class RiskAssessment:
    """
    处理项目风险评估的类。
    """

    def __init__(self, project_info):
        """
        初始化风险评估。

        :param project_info: 包含项目信息的字典。
        """
        self.project_info = project_info
        self.risk_factors = {}
        self.ai_risk_analyzer = AIDisruptionRiskAnalyzer()

    def assess_market_risk(self):
        """
        评估市场风险。
        :return: 市场风险评分（1-10，10为最高风险）。
        """
        # 根据行业、市场环境等因素评估市场风险
        industry = self.project_info.get('Industry', 'Unknown')
        
        # 简化的风险评分逻辑
        industry_risk_map = {
            'Tech': 6,
            'Finance': 5,
            'Health': 4,
            'Energy': 7,
            'Real Estate': 6,
            'Unknown': 8
        }
        
        market_risk_score = industry_risk_map.get(industry, 8)
        self.risk_factors['market_risk'] = market_risk_score
        
        print(f"市场风险评估完成，评分: {market_risk_score}/10")
        return market_risk_score

    def assess_credit_risk(self):
        """
        评估信用风险。
        :return: 信用风险评分（1-10，10为最高风险）。
        """
        # 根据财务状况、历史记录等评估信用风险
        investment_amount = self.project_info.get('InvestmentAmount', 0)
        
        # 简化的信用风险评分逻辑
        if investment_amount > 2000000:
            credit_risk_score = 3  # 大型项目通常风险较低
        elif investment_amount > 1000000:
            credit_risk_score = 5  # 中型项目风险中等
        else:
            credit_risk_score = 7  # 小型项目风险较高
            
        self.risk_factors['credit_risk'] = credit_risk_score
        
        print(f"信用风险评估完成，评分: {credit_risk_score}/10")
        return credit_risk_score

    def assess_operational_risk(self):
        """
        评估运营风险。
        :return: 运营风险评分（1-10，10为最高风险）。
        """
        # 根据管理团队经验、运营模式等评估运营风险
        
        # 简化的运营风险评分逻辑
        operational_risk_score = np.random.randint(3, 8)  # 模拟评分
        self.risk_factors['operational_risk'] = operational_risk_score
        
        print(f"运营风险评估完成，评分: {operational_risk_score}/10")
        return operational_risk_score

    def assess_liquidity_risk(self):
        """
        评估流动性风险。
        :return: 流动性风险评分（1-10，10为最高风险）。
        """
        # 根据项目类型、退出机制等评估流动性风险
        
        # 简化的流动性风险评分逻辑
        liquidity_risk_score = np.random.randint(4, 9)  # 模拟评分
        self.risk_factors['liquidity_risk'] = liquidity_risk_score
        
        print(f"流动性风险评估完成，评分: {liquidity_risk_score}/10")
        return liquidity_risk_score

    def assess_ai_disruption_risk(self):
        """
        评估AI替代风险。
        :return: AI替代风险评分（1-10，10为最高风险）。
        """
        print("开始AI替代风险评估...")
        
        # 准备项目数据，映射现有字段到AI风险评估所需格式
        ai_project_data = {
            'project_name': self.project_info.get('ProjectName', '未知项目'),
            'industry': self._map_industry_to_standard(self.project_info.get('Industry', '其他')),
            'business_model': self.project_info.get('BusinessModel', ''),
            'target_market': self.project_info.get('TargetMarket', 'B2B'),
            'technology_stack': self.project_info.get('TechnologyStack', []),
            'investment_amount': self.project_info.get('InvestmentAmount', 0)
        }
        
        # 执行AI风险评估
        try:
            ai_assessment = self.ai_risk_analyzer.assess_project_ai_risk(ai_project_data)
            ai_risk_score = ai_assessment.overall_risk_score
            
            # 存储AI风险评估结果
            self.risk_factors['ai_disruption_risk'] = ai_risk_score
            self.ai_assessment_result = ai_assessment
            
            print(f"AI替代风险评估完成，评分: {ai_risk_score}/10")
            print(f"风险等级: {ai_assessment.disruption_level.value}")
            print(f"预计时间范围: {ai_assessment.time_horizon}")
            
            return ai_risk_score
            
        except Exception as e:
            print(f"AI风险评估出错: {e}")
            # 返回默认中等风险评分
            default_score = 5.0
            self.risk_factors['ai_disruption_risk'] = default_score
            return default_score
    
    def _map_industry_to_standard(self, industry):
        """将现有行业分类映射到标准分类"""
        industry_mapping = {
            'Tech': '媒体娱乐',  # 科技行业可能涉及软件开发，容易被AI替代
            'Finance': '金融服务',
            'Health': '医疗健康',
            'Energy': '能源',
            'Real Estate': '房地产',
            'Manufacturing': '制造业',
            'Retail': '零售业',
            'Education': '教育',
            'Transportation': '交通运输',
            'Agriculture': '农业'
        }
        
        return industry_mapping.get(industry, industry)

    def calculate_overall_risk_score(self):
        """
        计算综合风险评分。
        :return: 综合风险评分和风险等级。
        """
        if not self.risk_factors:
            # 如果尚未进行风险评估，先进行各项评估
            self.assess_market_risk()
            self.assess_credit_risk()
            self.assess_operational_risk()
            self.assess_liquidity_risk()
            self.assess_ai_disruption_risk()  # 新增AI替代风险评估
        
        # 更新权重设置，包含AI替代风险
        weights = {
            'market_risk': 0.25,
            'credit_risk': 0.25,
            'operational_risk': 0.15,
            'liquidity_risk': 0.15,
            'ai_disruption_risk': 0.20  # AI替代风险权重20%
        }
        
        # 计算加权平均风险评分
        overall_score = sum(self.risk_factors[risk] * weights[risk] for risk in self.risk_factors)
        
        # 确定风险等级
        if overall_score <= 3:
            risk_level = "低风险"
        elif overall_score <= 6:
            risk_level = "中等风险"
        else:
            risk_level = "高风险"
        
        print(f"\n综合风险评估完成:")
        print(f"综合风险评分: {overall_score:.2f}/10")
        print(f"风险等级: {risk_level}")
        
        # 如果AI替代风险很高，特别提醒
        ai_risk = self.risk_factors.get('ai_disruption_risk', 0)
        if ai_risk >= 8.0:
            print(f"⚠️  警告：该项目面临极高的AI替代风险 ({ai_risk}/10)")
        elif ai_risk >= 6.5:
            print(f"⚠️  注意：该项目存在较高的AI替代风险 ({ai_risk}/10)")
        
        return overall_score, risk_level

    def generate_risk_report(self):
        """
        生成完整的风险评估报告。
        :return: 风险评估报告字典。
        """
        overall_score, risk_level = self.calculate_overall_risk_score()
        
        risk_report = {
            'project_name': self.project_info.get('ProjectName', 'Unknown'),
            'individual_risks': self.risk_factors.copy(),
            'overall_risk_score': overall_score,
            'risk_level': risk_level,
            'recommendations': self._generate_recommendations(risk_level),
            'ai_disruption_analysis': self._get_ai_risk_summary()
        }
        
        return risk_report
    
    def _get_ai_risk_summary(self):
        """获取AI风险评估摘要"""
        if hasattr(self, 'ai_assessment_result'):
            return {
                'ai_risk_score': self.ai_assessment_result.overall_risk_score,
                'disruption_level': self.ai_assessment_result.disruption_level.value,
                'time_horizon': self.ai_assessment_result.time_horizon,
                'key_vulnerabilities': [
                    factor['factor'] for factor in self.ai_assessment_result.risk_factors[:3]
                ],
                'mitigation_strategies': self.ai_assessment_result.mitigation_strategies[:3],
                'investment_recommendation': self.ai_assessment_result.investment_recommendation
            }
        else:
            return {
                'ai_risk_score': self.risk_factors.get('ai_disruption_risk', 5.0),
                'disruption_level': 'moderate',
                'note': 'AI风险评估数据不完整'
            }

    def _generate_recommendations(self, risk_level):
        """
        根据风险等级生成建议。
        :param risk_level: 风险等级。
        :return: 建议列表。
        """
        base_recommendations = []
        
        if risk_level == "低风险":
            base_recommendations = ["项目风险可控，建议继续推进", "定期监控关键风险指标"]
        elif risk_level == "中等风险":
            base_recommendations = ["建议加强风险监控", "制定风险缓解措施", "考虑调整投资规模"]
        else:  # 高风险
            base_recommendations = ["建议谨慎投资", "需要详细的风险缓解计划", "考虑降低投资比例或寻找风险分担方"]
        
        # 基于AI风险添加特定建议
        ai_risk = self.risk_factors.get('ai_disruption_risk', 0)
        if ai_risk >= 8.0:
            base_recommendations.extend([
                "🤖 极高AI替代风险：强烈建议重新评估投资决策",
                "🤖 要求项目方提供详细的AI应对策略和转型计划",
                "🤖 考虑投资具有AI防御能力的项目"
            ])
        elif ai_risk >= 6.5:
            base_recommendations.extend([
                "🤖 高AI替代风险：建议要求项目方制定AI应对措施",
                "🤖 投资条款应包含AI风险对冲条款",
                "🤖 建议3-5年内的退出时间表"
            ])
        elif ai_risk >= 4.0:
            base_recommendations.extend([
                "🤖 中等AI替代风险：建议监控AI技术发展",
                "🤖 鼓励项目方积极拥抱AI技术提升效率"
            ])
        else:
            base_recommendations.append("🤖 AI替代风险较低，项目可能受益于AI技术发展")
        
        return base_recommendations

    def generate_detailed_ai_report(self):
        """
        生成详细的AI风险评估报告
        :return: 详细AI风险报告
        """
        if hasattr(self, 'ai_assessment_result'):
            return self.ai_risk_analyzer.generate_ai_risk_report(self.ai_assessment_result)
        else:
            return {"error": "AI风险评估尚未完成"}

if __name__ == '__main__':
    # 示例用法
    example_project = {
        'ProjectName': 'Project B',
        'InvestmentAmount': 1200000,
        'Industry': 'Health'
    }
    
    risk_assessor = RiskAssessment(example_project)
    
    # 生成风险评估报告
    risk_report = risk_assessor.generate_risk_report()
    
    import json
    print("\n完整的风险评估报告:")
    print(json.dumps(risk_report, indent=4, ensure_ascii=False))
