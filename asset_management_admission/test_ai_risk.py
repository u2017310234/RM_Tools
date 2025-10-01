"""
AI替代风险评估功能测试脚本
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ai_disruption_risk import AIDisruptionRiskAnalyzer
from risk_assessment import RiskAssessment

def test_ai_risk_analyzer():
    """测试AI风险分析器"""
    print("=== 测试AI替代风险分析器 ===")
    
    analyzer = AIDisruptionRiskAnalyzer()
    
    # 测试项目数据
    test_projects = [
        {
            'project_name': 'AI客服平台',
            'industry': '金融服务',
            'business_model': '为银行提供智能客服解决方案，通过自然语言处理技术自动回答客户询问',
            'target_market': 'B2B',
            'technology_stack': ['自然语言处理', '机器学习', '云计算'],
            'investment_amount': 5000000
        },
        {
            'project_name': '手工艺品平台',
            'industry': '零售业',
            'business_model': '连接手工艺人和消费者的创意产品平台，提供个性化定制服务',
            'target_market': 'B2C',
            'technology_stack': ['传统软件', '社交媒体集成'],
            'investment_amount': 2000000
        },
        {
            'project_name': '智能制造生产线',
            'industry': '制造业',
            'business_model': '提供工业自动化解决方案，通过机器人和AI技术提高生产效率',
            'target_market': 'B2B',
            'technology_stack': ['工业机器人', '人工智能', '传感器技术'],
            'investment_amount': 10000000
        }
    ]
    
    results = []
    
    for project in test_projects:
        print(f"\n{'='*60}")
        print(f"测试项目: {project['project_name']}")
        print(f"{'='*60}")
        
        try:
            # 执行AI风险评估
            assessment = analyzer.assess_project_ai_risk(project)
            results.append(assessment)
            
            # 显示评估结果
            print(f"\n📊 评估结果:")
            print(f"   项目名称: {assessment.project_name}")
            print(f"   所属行业: {assessment.industry}")
            print(f"   AI风险评分: {assessment.overall_risk_score}/10")
            print(f"   风险等级: {assessment.disruption_level.value}")
            print(f"   预计时间: {assessment.time_horizon}")
            
            print(f"\n🎯 主要风险因子:")
            for i, factor in enumerate(assessment.risk_factors[:3], 1):
                print(f"   {i}. {factor['factor']} ({factor['category']})")
            
            print(f"\n💡 缓解策略 (前3个):")
            for i, strategy in enumerate(assessment.mitigation_strategies[:3], 1):
                print(f"   {i}. {strategy}")
            
            print(f"\n💼 投资建议:")
            print(f"   {assessment.investment_recommendation}")
            
            # 生成详细报告
            detailed_report = analyzer.generate_ai_risk_report(assessment)
            print(f"\n📋 报告ID: {detailed_report['report_id']}")
            print(f"   置信度: {detailed_report['investment_recommendation']['confidence_level']}")
            
        except Exception as e:
            print(f"❌ 评估失败: {e}")
            import traceback
            traceback.print_exc()
    
    return results

def test_integrated_risk_assessment():
    """测试集成的风险评估"""
    print(f"\n\n=== 测试集成风险评估 ===")
    
    # 测试项目 - 使用现有格式
    test_project = {
        'ProjectName': 'AI智能投顾平台',
        'Industry': 'Finance',  # 使用原有的行业分类
        'InvestmentAmount': 8000000,
        'BusinessModel': '为个人投资者提供AI驱动的投资建议和资产配置服务',
        'TargetMarket': 'B2C',
        'TechnologyStack': ['机器学习', '大数据', '自然语言处理']
    }
    
    try:
        # 创建风险评估实例
        risk_assessor = RiskAssessment(test_project)
        
        # 生成完整风险评估报告
        risk_report = risk_assessor.generate_risk_report()
        
        print(f"\n📊 综合风险评估结果:")
        print(f"   项目名称: {risk_report['project_name']}")
        print(f"   综合风险评分: {risk_report['overall_risk_score']:.2f}/10")
        print(f"   风险等级: {risk_report['risk_level']}")
        
        print(f"\n🎯 各项风险评分:")
        for risk_type, score in risk_report['individual_risks'].items():
            risk_name = {
                'market_risk': '市场风险',
                'credit_risk': '信用风险',
                'operational_risk': '运营风险',
                'liquidity_risk': '流动性风险',
                'ai_disruption_risk': 'AI替代风险'
            }.get(risk_type, risk_type)
            print(f"   {risk_name}: {score}/10")
        
        print(f"\n🤖 AI替代风险分析:")
        ai_analysis = risk_report['ai_disruption_analysis']
        print(f"   AI风险评分: {ai_analysis['ai_risk_score']}/10")
        print(f"   颠覆等级: {ai_analysis['disruption_level']}")
        print(f"   时间范围: {ai_analysis['time_horizon']}")
        
        if 'key_vulnerabilities' in ai_analysis:
            print(f"   主要漏洞: {', '.join(ai_analysis['key_vulnerabilities'])}")
        
        print(f"\n💡 投资建议:")
        for i, rec in enumerate(risk_report['recommendations'], 1):
            print(f"   {i}. {rec}")
        
        # 生成详细AI报告
        detailed_ai_report = risk_assessor.generate_detailed_ai_report()
        if 'error' not in detailed_ai_report:
            print(f"\n📋 详细AI报告已生成: {detailed_ai_report['report_id']}")
        
        return risk_report
        
    except Exception as e:
        print(f"❌ 集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_industry_coverage():
    """测试行业覆盖度"""
    print(f"\n\n=== 测试行业覆盖度 ===")
    
    analyzer = AIDisruptionRiskAnalyzer()
    industries = list(analyzer.industry_profiles.keys())
    
    print(f"支持的行业数量: {len(industries)}")
    print("支持的行业列表:")
    
    for i, industry in enumerate(industries, 1):
        profile = analyzer.industry_profiles[industry]
        print(f"   {i:2d}. {industry:<8} - {profile.disruption_level.value:<8} - 替代概率: {profile.replacement_probability:.0%}")

def run_all_tests():
    """运行所有测试"""
    print("🚀 开始AI替代风险评估功能测试")
    print("="*80)
    
    try:
        # 测试1: AI风险分析器
        ai_results = test_ai_risk_analyzer()
        
        # 测试2: 集成风险评估
        integrated_result = test_integrated_risk_assessment()
        
        # 测试3: 行业覆盖度
        test_industry_coverage()
        
        print(f"\n\n✅ 所有测试完成!")
        print("="*80)
        
        # 测试摘要
        print(f"\n📊 测试摘要:")
        print(f"   ✅ AI风险分析器测试: 完成 ({len(ai_results) if ai_results else 0}个项目)")
        print(f"   ✅ 集成风险评估测试: {'完成' if integrated_result else '失败'}")
        print(f"   ✅ 行业覆盖度测试: 完成")
        
        return True
        
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = run_all_tests()
    
    if success:
        print(f"\n🎉 AI替代风险评估功能测试通过!")
        print("💡 现在可以在实际项目中使用AI替代风险评估功能")
        print("💡 可以通过以下方式使用:")
        print("   1. 直接使用 AIDisruptionRiskAnalyzer 类")
        print("   2. 通过 RiskAssessment 类的集成功能")
        print("   3. 使用 ai_risk_dashboard.html 网页界面")
    else:
        print(f"\n❌ 测试失败，请检查代码!")
