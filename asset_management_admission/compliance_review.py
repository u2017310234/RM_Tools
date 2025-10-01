class ComplianceReview:
    """
    处理项目合规审查的类。
    """

    def __init__(self, project_info):
        """
        初始化合规审查。

        :param project_info: 包含项目信息的字典。
        """
        self.project_info = project_info
        self.compliance_checks = {}

    def check_regulatory_compliance(self):
        """
        检查监管合规性。
        :return: 监管合规检查结果。
        """
        print(f"对项目 '{self.project_info['ProjectName']}' 进行监管合规检查...")
        
        # 模拟监管合规检查
        regulatory_requirements = [
            "证监会投资管理规定",
            "银保监会资产管理规定", 
            "基金法相关条款",
            "反洗钱法规"
        ]
        
        compliance_status = {}
        for requirement in regulatory_requirements:
            # 简化的合规检查逻辑
            compliance_status[requirement] = "合规"
        
        self.compliance_checks['regulatory'] = compliance_status
        print("监管合规检查完成。")
        return compliance_status

    def check_internal_policy_compliance(self):
        """
        检查内部政策合规性。
        :return: 内部政策合规检查结果。
        """
        print(f"对项目 '{self.project_info['ProjectName']}' 进行内部政策合规检查...")
        
        # 模拟内部政策检查
        internal_policies = [
            "投资决策流程政策",
            "风险管理政策",
            "信息披露政策",
            "利益冲突管理政策"
        ]
        
        compliance_status = {}
        investment_amount = self.project_info.get('InvestmentAmount', 0)
        
        for policy in internal_policies:
            # 简化的内部政策检查逻辑
            if policy == "投资决策流程政策" and investment_amount > 5000000:
                compliance_status[policy] = "需要董事会批准"
            else:
                compliance_status[policy] = "合规"
        
        self.compliance_checks['internal_policy'] = compliance_status
        print("内部政策合规检查完成。")
        return compliance_status

    def check_esg_compliance(self):
        """
        检查ESG（环境、社会、治理）合规性。
        :return: ESG合规检查结果。
        """
        print(f"对项目 '{self.project_info['ProjectName']}' 进行ESG合规检查...")
        
        # 模拟ESG检查
        esg_criteria = [
            "环境影响评估",
            "社会责任标准",
            "公司治理结构",
            "可持续发展目标"
        ]
        
        compliance_status = {}
        industry = self.project_info.get('Industry', 'Unknown')
        
        for criteria in esg_criteria:
            # 简化的ESG检查逻辑
            if criteria == "环境影响评估" and industry in ['Energy', 'Manufacturing']:
                compliance_status[criteria] = "需要详细环评报告"
            else:
                compliance_status[criteria] = "符合标准"
        
        self.compliance_checks['esg'] = compliance_status
        print("ESG合规检查完成。")
        return compliance_status

    def check_aml_compliance(self):
        """
        检查反洗钱（AML）合规性。
        :return: 反洗钱合规检查结果。
        """
        print(f"对项目 '{self.project_info['ProjectName']}' 进行反洗钱合规检查...")
        
        # 模拟反洗钱检查
        aml_checks = [
            "客户身份识别",
            "可疑交易监控",
            "制裁名单筛查",
            "资金来源合法性"
        ]
        
        compliance_status = {}
        for check in aml_checks:
            # 简化的AML检查逻辑
            compliance_status[check] = "通过"
        
        self.compliance_checks['aml'] = compliance_status
        print("反洗钱合规检查完成。")
        return compliance_status

    def calculate_overall_compliance_score(self):
        """
        计算综合合规评分。
        :return: 综合合规评分和合规状态。
        """
        if not self.compliance_checks:
            # 如果尚未进行合规检查，先进行各项检查
            self.check_regulatory_compliance()
            self.check_internal_policy_compliance()
            self.check_esg_compliance()
            self.check_aml_compliance()
        
        total_checks = 0
        passed_checks = 0
        
        for category, checks in self.compliance_checks.items():
            for check, status in checks.items():
                total_checks += 1
                if status in ["合规", "符合标准", "通过"]:
                    passed_checks += 1
        
        compliance_score = (passed_checks / total_checks) * 100 if total_checks > 0 else 0
        
        # 确定合规状态
        if compliance_score >= 95:
            compliance_status = "完全合规"
        elif compliance_score >= 80:
            compliance_status = "基本合规"
        else:
            compliance_status = "不合规"
        
        print(f"\n综合合规评估完成:")
        print(f"合规评分: {compliance_score:.1f}%")
        print(f"合规状态: {compliance_status}")
        
        return compliance_score, compliance_status

    def generate_compliance_report(self):
        """
        生成完整的合规审查报告。
        :return: 合规审查报告字典。
        """
        compliance_score, compliance_status = self.calculate_overall_compliance_score()
        
        # 识别需要注意的事项
        attention_items = []
        for category, checks in self.compliance_checks.items():
            for check, status in checks.items():
                if status not in ["合规", "符合标准", "通过"]:
                    attention_items.append(f"{category}: {check} - {status}")
        
        compliance_report = {
            'project_name': self.project_info.get('ProjectName', 'Unknown'),
            'compliance_checks': self.compliance_checks.copy(),
            'overall_compliance_score': compliance_score,
            'compliance_status': compliance_status,
            'attention_items': attention_items,
            'recommendations': self._generate_compliance_recommendations(compliance_status, attention_items)
        }
        
        return compliance_report

    def _generate_compliance_recommendations(self, compliance_status, attention_items):
        """
        根据合规状态生成建议。
        :param compliance_status: 合规状态。
        :param attention_items: 需要注意的事项列表。
        :return: 建议列表。
        """
        recommendations = []
        
        if compliance_status == "完全合规":
            recommendations.append("项目合规状况良好，可以继续推进")
        elif compliance_status == "基本合规":
            recommendations.append("项目基本符合合规要求，建议完善以下事项:")
            recommendations.extend(attention_items)
        else:  # 不合规
            recommendations.append("项目存在合规风险，必须解决以下问题后方可继续:")
            recommendations.extend(attention_items)
            recommendations.append("建议暂停项目推进，待合规问题解决后重新评估")
        
        return recommendations

if __name__ == '__main__':
    # 示例用法
    example_project = {
        'ProjectName': 'Project B',
        'InvestmentAmount': 1200000,
        'Industry': 'Health'
    }
    
    compliance_reviewer = ComplianceReview(example_project)
    
    # 生成合规审查报告
    compliance_report = compliance_reviewer.generate_compliance_report()
    
    import json
    print("\n完整的合规审查报告:")
    print(json.dumps(compliance_report, indent=4, ensure_ascii=False))
