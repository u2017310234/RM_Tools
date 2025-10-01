"""
券商资产管理项目准入全流程控制器
整合所有流程模块，提供统一的工作流管理
"""

from .project_application import ProjectApplication
from .due_diligence import DueDiligence
from .risk_assessment import RiskAssessment
from .compliance_review import ComplianceReview
from .investment_decision import InvestmentDecision
from .project_monitoring import ProjectMonitoring
import json
from datetime import datetime

class AssetManagementWorkflow:
    """
    券商资产管理项目准入全流程控制器
    """
    
    def __init__(self):
        """
        初始化工作流控制器
        """
        self.workflow_status = "未开始"
        self.current_step = 0
        self.workflow_steps = [
            "项目申请与初步筛选",
            "尽职调查",
            "风险评估",
            "合规审查",
            "投资决策",
            "项目建档与后期监控"
        ]
        self.project_data = {}
        self.reports = {}
        self.final_result = {}
        
    def execute_full_workflow(self, project_data_path, screening_criteria=None):
        """
        执行完整的项目准入流程
        
        :param project_data_path: 项目数据文件路径
        :param screening_criteria: 初步筛选标准
        :return: 完整的工作流结果
        """
        print("="*60)
        print("开始执行券商资产管理项目准入全流程")
        print("="*60)
        
        workflow_result = {
            'workflow_id': f"WF_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'start_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'steps_completed': [],
            'reports': {},
            'final_decision': {},
            'monitoring_setup': {}
        }
        
        try:
            # 步骤1: 项目申请与初步筛选
            self.current_step = 1
            print(f"\n步骤 {self.current_step}: {self.workflow_steps[0]}")
            print("-" * 40)
            
            application_handler = ProjectApplication(project_data_path)
            if screening_criteria:
                screened_projects = application_handler.preliminary_screening(screening_criteria)
            else:
                screened_projects = application_handler.project_data
            
            if screened_projects.empty:
                workflow_result['final_decision'] = {
                    'decision': '拒绝',
                    'reason': '未通过初步筛选',
                    'step': self.workflow_steps[0]
                }
                return workflow_result
            
            # 取第一个通过筛选的项目作为示例
            selected_project = screened_projects.iloc[0].to_dict()
            self.project_data = selected_project
            workflow_result['steps_completed'].append(self.workflow_steps[0])
            
            # 步骤2: 尽职调查
            self.current_step = 2
            print(f"\n步骤 {self.current_step}: {self.workflow_steps[1]}")
            print("-" * 40)
            
            dd_handler = DueDiligence(selected_project)
            dd_report = dd_handler.generate_full_report()
            self.reports['due_diligence'] = dd_report
            workflow_result['reports']['due_diligence'] = dd_report
            workflow_result['steps_completed'].append(self.workflow_steps[1])
            
            # 步骤3: 风险评估
            self.current_step = 3
            print(f"\n步骤 {self.current_step}: {self.workflow_steps[2]}")
            print("-" * 40)
            
            risk_handler = RiskAssessment(selected_project)
            risk_report = risk_handler.generate_risk_report()
            self.reports['risk_assessment'] = risk_report
            workflow_result['reports']['risk_assessment'] = risk_report
            workflow_result['steps_completed'].append(self.workflow_steps[2])
            
            # 步骤4: 合规审查
            self.current_step = 4
            print(f"\n步骤 {self.current_step}: {self.workflow_steps[3]}")
            print("-" * 40)
            
            compliance_handler = ComplianceReview(selected_project)
            compliance_report = compliance_handler.generate_compliance_report()
            self.reports['compliance_review'] = compliance_report
            workflow_result['reports']['compliance_review'] = compliance_report
            workflow_result['steps_completed'].append(self.workflow_steps[3])
            
            # 步骤5: 投资决策
            self.current_step = 5
            print(f"\n步骤 {self.current_step}: {self.workflow_steps[4]}")
            print("-" * 40)
            
            decision_handler = InvestmentDecision(
                selected_project,
                dd_report,
                risk_report,
                compliance_report
            )
            decision_result = decision_handler.make_investment_decision()
            self.final_result = decision_result
            workflow_result['final_decision'] = decision_result
            workflow_result['steps_completed'].append(self.workflow_steps[4])
            
            # 步骤6: 项目建档与后期监控 (仅当项目被批准或有条件批准时)
            if decision_result['decision'] in ['批准', '有条件批准']:
                self.current_step = 6
                print(f"\n步骤 {self.current_step}: {self.workflow_steps[5]}")
                print("-" * 40)
                
                monitor_handler = ProjectMonitoring(selected_project, decision_result)
                project_file = monitor_handler.create_project_file(self.reports)
                monitoring_schedule = monitor_handler.setup_monitoring_schedule()
                
                workflow_result['monitoring_setup'] = {
                    'project_file': project_file,
                    'monitoring_schedule': monitoring_schedule
                }
                workflow_result['steps_completed'].append(self.workflow_steps[5])
            
            workflow_result['end_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            workflow_result['workflow_status'] = '已完成'
            self.workflow_status = '已完成'
            
            print("\n" + "="*60)
            print("项目准入流程执行完成")
            print("="*60)
            
            return workflow_result
            
        except Exception as e:
            workflow_result['error'] = str(e)
            workflow_result['workflow_status'] = '执行失败'
            workflow_result['failed_at_step'] = self.workflow_steps[self.current_step - 1]
            print(f"\n工作流在步骤 '{self.workflow_steps[self.current_step - 1]}' 执行失败: {e}")
            return workflow_result
    
    def execute_single_step(self, step_name, *args, **kwargs):
        """
        执行单个流程步骤
        
        :param step_name: 步骤名称
        :param args: 位置参数
        :param kwargs: 关键字参数
        :return: 步骤执行结果
        """
        step_handlers = {
            "项目申请与初步筛选": self._execute_application_step,
            "尽职调查": self._execute_due_diligence_step,
            "风险评估": self._execute_risk_assessment_step,
            "合规审查": self._execute_compliance_step,
            "投资决策": self._execute_decision_step,
            "项目建档与后期监控": self._execute_monitoring_step
        }
        
        if step_name not in step_handlers:
            raise ValueError(f"未知的步骤名称: {step_name}")
        
        return step_handlers[step_name](*args, **kwargs)
    
    def _execute_application_step(self, project_data_path, criteria=None):
        """执行项目申请与初步筛选步骤"""
        handler = ProjectApplication(project_data_path)
        if criteria:
            return handler.preliminary_screening(criteria)
        return handler.project_data
    
    def _execute_due_diligence_step(self, project_info):
        """执行尽职调查步骤"""
        handler = DueDiligence(project_info)
        return handler.generate_full_report()
    
    def _execute_risk_assessment_step(self, project_info):
        """执行风险评估步骤"""
        handler = RiskAssessment(project_info)
        return handler.generate_risk_report()
    
    def _execute_compliance_step(self, project_info):
        """执行合规审查步骤"""
        handler = ComplianceReview(project_info)
        return handler.generate_compliance_report()
    
    def _execute_decision_step(self, project_info, dd_report=None, risk_report=None, compliance_report=None):
        """执行投资决策步骤"""
        handler = InvestmentDecision(project_info, dd_report, risk_report, compliance_report)
        return handler.make_investment_decision()
    
    def _execute_monitoring_step(self, project_info, decision_result, all_reports=None):
        """执行项目建档与监控步骤"""
        handler = ProjectMonitoring(project_info, decision_result)
        project_file = handler.create_project_file(all_reports or {})
        schedule = handler.setup_monitoring_schedule()
        return {'project_file': project_file, 'monitoring_schedule': schedule}
    
    def get_workflow_status(self):
        """
        获取工作流状态
        
        :return: 工作流状态信息
        """
        return {
            'status': self.workflow_status,
            'current_step': self.current_step,
            'current_step_name': self.workflow_steps[self.current_step - 1] if self.current_step > 0 else "未开始",
            'completed_steps': self.workflow_steps[:self.current_step - 1] if self.current_step > 0 else [],
            'remaining_steps': self.workflow_steps[self.current_step:] if self.current_step < len(self.workflow_steps) else []
        }
    
    def generate_workflow_summary(self, workflow_result):
        """
        生成工作流摘要报告
        
        :param workflow_result: 工作流结果
        :return: 摘要报告
        """
        summary = {
            'workflow_overview': {
                'workflow_id': workflow_result.get('workflow_id'),
                'start_time': workflow_result.get('start_time'),
                'end_time': workflow_result.get('end_time'),
                'status': workflow_result.get('workflow_status'),
                'steps_completed': len(workflow_result.get('steps_completed', [])),
                'total_steps': len(self.workflow_steps)
            },
            'key_results': {
                'final_decision': workflow_result.get('final_decision', {}).get('decision', '未知'),
                'decision_reason': workflow_result.get('final_decision', {}).get('reason', ''),
                'decision_score': workflow_result.get('final_decision', {}).get('decision_score', 0)
            },
            'risk_summary': {
                'overall_risk_score': workflow_result.get('reports', {}).get('risk_assessment', {}).get('overall_risk_score', 0),
                'risk_level': workflow_result.get('reports', {}).get('risk_assessment', {}).get('risk_level', '未知')
            },
            'compliance_summary': {
                'compliance_score': workflow_result.get('reports', {}).get('compliance_review', {}).get('overall_compliance_score', 0),
                'compliance_status': workflow_result.get('reports', {}).get('compliance_review', {}).get('compliance_status', '未知')
            },
            'monitoring_required': 'monitoring_setup' in workflow_result and bool(workflow_result['monitoring_setup'])
        }
        
        return summary

if __name__ == '__main__':
    # 示例用法演示
    import pandas as pd
    
    # 创建示例项目数据
    example_data = {
        'ProjectName': ['科技创新项目A', '健康医疗项目B', '金融科技项目C'],
        'InvestmentAmount': [1500000, 2200000, 800000],
        'Industry': ['Tech', 'Health', 'Finance']
    }
    example_df = pd.DataFrame(example_data)
    example_df.to_excel("sample_projects.xlsx", index=False)
    
    # 创建工作流控制器
    workflow = AssetManagementWorkflow()
    
    # 定义筛选标准
    screening_criteria = {
        'min_investment': 1000000
    }
    
    try:
        # 执行完整工作流
        result = workflow.execute_full_workflow('sample_projects.xlsx', screening_criteria)
        
        # 生成摘要报告
        summary = workflow.generate_workflow_summary(result)
        
        print("\n" + "="*60)
        print("工作流摘要报告")
        print("="*60)
        print(json.dumps(summary, indent=4, ensure_ascii=False))
        
    except Exception as e:
        print(f"工作流执行失败: {e}")
