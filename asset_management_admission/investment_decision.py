from datetime import datetime

class InvestmentDecision:
    """
    处理投资决策的类。
    """

    def __init__(self, project_info, due_diligence_report=None, risk_report=None, compliance_report=None):
        """
        初始化投资决策。

        :param project_info: 包含项目信息的字典。
        :param due_diligence_report: 尽职调查报告。
        :param risk_report: 风险评估报告。
        :param compliance_report: 合规审查报告。
        """
        self.project_info = project_info
        self.due_diligence_report = due_diligence_report or {}
        self.risk_report = risk_report or {}
        self.compliance_report = compliance_report or {}
        self.decision_criteria = self._initialize_decision_criteria()

    def _initialize_decision_criteria(self):
        """
        初始化决策标准。
        :return: 决策标准字典。
        """
        return {
            'min_investment_threshold': 500000,  # 最小投资门槛
            'max_risk_score': 7.0,  # 最大风险评分
            'min_compliance_score': 80.0,  # 最小合规评分
            'required_approvals': self._get_required_approvals(),
            'investment_committee_members': [
                "投资总监",
                "风险管理总监", 
                "合规总监",
                "财务总监",
                "CEO"
            ]
        }

    def _get_required_approvals(self):
        """
        根据投资金额确定所需的批准级别。
        :return: 所需批准级别列表。
        """
        investment_amount = self.project_info.get('InvestmentAmount', 0)
        
        if investment_amount > 10000000:  # 1000万以上
            return ["投资委员会", "董事会"]
        elif investment_amount > 5000000:  # 500万以上
            return ["投资委员会"]
        elif investment_amount > 1000000:  # 100万以上
            return ["投资总监", "CEO"]
        else:
            return ["投资总监"]

    def evaluate_financial_metrics(self):
        """
        评估财务指标。
        :return: 财务指标评估结果。
        """
        print("评估项目财务指标...")
        
        # 从尽职调查报告中获取财务信息
        financial_dd = self.due_diligence_report.get('financial_due_diligence', {})
        
        # 简化的财务指标评估
        financial_evaluation = {
            'revenue_growth': self._evaluate_metric(financial_dd.get('revenue_trend', 'Unknown')),
            'profitability': self._evaluate_metric(financial_dd.get('profit_margin', 'Unknown')),
            'cash_flow': self._evaluate_metric(financial_dd.get('cash_flow', 'Unknown')),
            'overall_financial_score': 0
        }
        
        # 计算综合财务评分
        scores = [v for k, v in financial_evaluation.items() if k != 'overall_financial_score']
        financial_evaluation['overall_financial_score'] = sum(scores) / len(scores) if scores else 0
        
        print(f"财务指标评估完成，综合评分: {financial_evaluation['overall_financial_score']:.1f}/10")
        return financial_evaluation

    def _evaluate_metric(self, metric_value):
        """
        评估单个指标。
        :param metric_value: 指标值。
        :return: 评分（1-10）。
        """
        if metric_value in ['Positive', 'Stable', 'Strong']:
            return 8
        elif metric_value in ['Moderate', 'Average']:
            return 6
        elif metric_value in ['Negative', 'Weak', 'Poor']:
            return 3
        else:
            return 5  # Unknown

    def evaluate_strategic_fit(self):
        """
        评估战略匹配度。
        :return: 战略匹配度评估结果。
        """
        print("评估项目战略匹配度...")
        
        industry = self.project_info.get('Industry', 'Unknown')
        investment_amount = self.project_info.get('InvestmentAmount', 0)
        
        # 简化的战略匹配度评估
        strategic_factors = {
            'industry_alignment': self._evaluate_industry_alignment(industry),
            'portfolio_diversification': self._evaluate_diversification(industry),
            'investment_size_fit': self._evaluate_investment_size(investment_amount),
            'market_opportunity': 7  # 假设的市场机会评分
        }
        
        # 计算综合战略匹配度
        strategic_score = sum(strategic_factors.values()) / len(strategic_factors)
        strategic_factors['overall_strategic_score'] = strategic_score
        
        print(f"战略匹配度评估完成，综合评分: {strategic_score:.1f}/10")
        return strategic_factors

    def _evaluate_industry_alignment(self, industry):
        """评估行业匹配度"""
        preferred_industries = ['Tech', 'Health', 'Finance']
        return 8 if industry in preferred_industries else 5

    def _evaluate_diversification(self, industry):
        """评估组合多样化贡献"""
        # 简化逻辑：假设所有行业都有助于多样化
        return 7

    def _evaluate_investment_size(self, amount):
        """评估投资规模适配性"""
        if 1000000 <= amount <= 5000000:
            return 8  # 理想投资规模
        elif 500000 <= amount < 1000000 or 5000000 < amount <= 10000000:
            return 6  # 可接受规模
        else:
            return 4  # 不理想规模

    def make_investment_decision(self):
        """
        做出投资决策。
        :return: 投资决策结果。
        """
        print(f"\n开始对项目 '{self.project_info['ProjectName']}' 进行投资决策...")
        
        # 收集各项评估结果
        financial_eval = self.evaluate_financial_metrics()
        strategic_eval = self.evaluate_strategic_fit()
        
        # 获取风险和合规评分
        risk_score = self.risk_report.get('overall_risk_score', 5.0)
        compliance_score = self.compliance_report.get('overall_compliance_score', 80.0)
        
        # 决策逻辑
        decision_factors = {
            'financial_score': financial_eval['overall_financial_score'],
            'strategic_score': strategic_eval['overall_strategic_score'],
            'risk_score': risk_score,
            'compliance_score': compliance_score,
            'investment_amount': self.project_info.get('InvestmentAmount', 0)
        }
        
        # 计算综合决策评分
        decision_score = self._calculate_decision_score(decision_factors)
        
        # 做出决策
        decision_result = self._determine_decision(decision_factors, decision_score)
        
        return decision_result

    def _calculate_decision_score(self, factors):
        """
        计算综合决策评分。
        :param factors: 决策因子字典。
        :return: 综合决策评分。
        """
        # 权重设置
        weights = {
            'financial': 0.3,
            'strategic': 0.25,
            'risk': 0.25,  # 风险评分越低越好，需要转换
            'compliance': 0.2
        }
        
        # 计算加权评分（风险评分需要转换：10-risk_score）
        weighted_score = (
            factors['financial_score'] * weights['financial'] +
            factors['strategic_score'] * weights['strategic'] +
            (10 - factors['risk_score']) * weights['risk'] +
            (factors['compliance_score'] / 10) * weights['compliance']
        )
        
        return weighted_score

    def _determine_decision(self, factors, decision_score):
        """
        确定最终决策。
        :param factors: 决策因子。
        :param decision_score: 决策评分。
        :return: 决策结果字典。
        """
        # 检查硬性条件
        hard_constraints_passed = (
            factors['investment_amount'] >= self.decision_criteria['min_investment_threshold'] and
            factors['risk_score'] <= self.decision_criteria['max_risk_score'] and
            factors['compliance_score'] >= self.decision_criteria['min_compliance_score']
        )
        
        # 确定决策
        if not hard_constraints_passed:
            decision = "拒绝"
            reason = "不满足基本投资条件"
        elif decision_score >= 7.5:
            decision = "批准"
            reason = "项目综合评价优秀"
        elif decision_score >= 6.0:
            decision = "有条件批准"
            reason = "项目基本符合要求，需满足特定条件"
        else:
            decision = "拒绝"
            reason = "项目综合评价不足"
        
        # 生成决策结果
        decision_result = {
            'project_name': self.project_info.get('ProjectName', 'Unknown'),
            'decision': decision,
            'decision_score': decision_score,
            'decision_date': datetime.now().strftime('%Y-%m-%d'),
            'reason': reason,
            'decision_factors': factors,
            'required_approvals': self.decision_criteria['required_approvals'],
            'conditions': self._generate_conditions(decision, factors) if decision == "有条件批准" else [],
            'committee_members': self.decision_criteria['investment_committee_members']
        }
        
        print(f"\n投资决策完成:")
        print(f"决策结果: {decision}")
        print(f"决策评分: {decision_score:.2f}/10")
        print(f"决策理由: {reason}")
        
        return decision_result

    def _generate_conditions(self, decision, factors):
        """
        为有条件批准生成具体条件。
        :param decision: 决策结果。
        :param factors: 决策因子。
        :return: 条件列表。
        """
        conditions = []
        
        if factors['risk_score'] > 6:
            conditions.append("制定详细的风险缓解计划")
        
        if factors['compliance_score'] < 95:
            conditions.append("完善合规措施")
        
        if factors['financial_score'] < 7:
            conditions.append("提供更详细的财务预测和保障措施")
        
        return conditions

if __name__ == '__main__':
    # 示例用法
    example_project = {
        'ProjectName': 'Project B',
        'InvestmentAmount': 1200000,
        'Industry': 'Health'
    }
    
    # 模拟其他报告
    example_risk_report = {
        'overall_risk_score': 5.2,
        'risk_level': '中等风险'
    }
    
    example_compliance_report = {
        'overall_compliance_score': 85.0,
        'compliance_status': '基本合规'
    }
    
    decision_maker = InvestmentDecision(
        example_project,
        risk_report=example_risk_report,
        compliance_report=example_compliance_report
    )
    
    # 做出投资决策
    decision_result = decision_maker.make_investment_decision()
    
    import json
    print("\n完整的投资决策报告:")
    print(json.dumps(decision_result, indent=4, ensure_ascii=False))
