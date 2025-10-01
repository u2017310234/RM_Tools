"""
券商资产管理项目准入全流程演示示例

这个文件演示了如何使用券商资产管理项目准入组件的完整功能。
"""

import pandas as pd
import json
from asset_management_admission import AssetManagementWorkflow

def create_sample_data():
    """创建示例项目数据"""
    print("创建示例项目数据...")
    
    # 创建示例项目数据
    sample_projects = {
        'ProjectName': [
            '科技创新基金项目A',
            '医疗健康投资项目B', 
            '金融科技发展项目C',
            '新能源开发项目D',
            '房地产投资项目E'
        ],
        'InvestmentAmount': [
            1500000,  # 150万
            2200000,  # 220万
            800000,   # 80万
            3500000,  # 350万
            1200000   # 120万
        ],
        'Industry': [
            'Tech',
            'Health',
            'Finance',
            'Energy',
            'Real Estate'
        ]
    }
    
    df = pd.DataFrame(sample_projects)
    df.to_excel("demo_projects.xlsx", index=False)
    print("示例数据文件 'demo_projects.xlsx' 创建完成")
    return "demo_projects.xlsx"

def demo_full_workflow():
    """演示完整的工作流程"""
    print("\n" + "="*80)
    print("券商资产管理项目准入全流程演示")
    print("="*80)
    
    # 创建示例数据
    data_file = create_sample_data()
    
    # 创建工作流实例
    workflow = AssetManagementWorkflow()
    
    # 定义筛选标准
    screening_criteria = {
        'min_investment': 1000000  # 最小投资额100万
    }
    
    print(f"\n筛选标准: 最小投资额 >= {screening_criteria['min_investment']:,} 元")
    
    try:
        # 执行完整工作流
        result = workflow.execute_full_workflow(data_file, screening_criteria)
        
        # 显示工作流状态
        status = workflow.get_workflow_status()
        print(f"\n工作流状态: {status}")
        
        # 生成并显示摘要报告
        summary = workflow.generate_workflow_summary(result)
        
        print("\n" + "="*80)
        print("工作流执行结果摘要")
        print("="*80)
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        
        # 显示详细的最终决策
        final_decision = result.get('final_decision', {})
        print(f"\n" + "="*80)
        print("最终投资决策详情")
        print("="*80)
        print(f"项目名称: {final_decision.get('project_name', '未知')}")
        print(f"决策结果: {final_decision.get('decision', '未知')}")
        print(f"决策评分: {final_decision.get('decision_score', 0):.2f}/10")
        print(f"决策理由: {final_decision.get('reason', '无')}")
        print(f"所需批准: {', '.join(final_decision.get('required_approvals', []))}")
        
        conditions = final_decision.get('conditions', [])
        if conditions:
            print(f"附加条件:")
            for i, condition in enumerate(conditions, 1):
                print(f"  {i}. {condition}")
        
        # 如果有监控设置，显示监控信息
        monitoring_setup = result.get('monitoring_setup', {})
        if monitoring_setup:
            print(f"\n" + "="*80)
            print("项目监控设置")
            print("="*80)
            schedule = monitoring_setup.get('monitoring_schedule', {})
            for point, info in schedule.items():
                print(f"监控点: {point}")
                print(f"  频率: {info.get('frequency', '未知')}")
                print(f"  下次到期: {info.get('next_due_date', '未知')}")
                print(f"  负责方: {info.get('responsible_party', '未知')}")
                print()
        
        return result
        
    except Exception as e:
        print(f"演示执行失败: {e}")
        return None

def demo_single_steps():
    """演示单个步骤的执行"""
    print("\n" + "="*80)
    print("单个步骤执行演示")
    print("="*80)
    
    # 创建示例数据
    data_file = create_sample_data()
    workflow = AssetManagementWorkflow()
    
    # 示例项目信息
    project_info = {
        'ProjectName': '示例项目',
        'InvestmentAmount': 1500000,
        'Industry': 'Tech'
    }
    
    print(f"演示项目: {project_info}")
    
    try:
        # 演示单个步骤
        print("\n1. 执行尽职调查...")
        dd_result = workflow.execute_single_step("尽职调查", project_info)
        print("尽职调查完成")
        
        print("\n2. 执行风险评估...")
        risk_result = workflow.execute_single_step("风险评估", project_info)
        print(f"风险评估完成 - 风险等级: {risk_result.get('risk_level', '未知')}")
        
        print("\n3. 执行合规审查...")
        compliance_result = workflow.execute_single_step("合规审查", project_info)
        print(f"合规审查完成 - 合规状态: {compliance_result.get('compliance_status', '未知')}")
        
        print("\n4. 执行投资决策...")
        decision_result = workflow.execute_single_step(
            "投资决策", 
            project_info, 
            dd_result, 
            risk_result, 
            compliance_result
        )
        print(f"投资决策完成 - 决策结果: {decision_result.get('decision', '未知')}")
        
    except Exception as e:
        print(f"单步演示执行失败: {e}")

def main():
    """主演示函数"""
    print("券商资产管理项目准入全流程组件演示")
    print("本演示将展示组件的完整功能")
    
    # 演示完整工作流
    result = demo_full_workflow()
    
    # 演示单个步骤
    demo_single_steps()
    
    print("\n" + "="*80)
    print("演示完成！")
    print("="*80)
    print("\n使用说明:")
    print("1. 可以通过 AssetManagementWorkflow 执行完整流程")
    print("2. 可以通过各个独立模块执行单个步骤")
    print("3. 所有模块都支持自定义参数和配置")
    print("4. 结果以标准化的字典格式返回，便于集成")

if __name__ == '__main__':
    main()
