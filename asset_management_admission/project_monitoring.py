import json
from datetime import datetime, timedelta
import pandas as pd

class ProjectMonitoring:
    """
    处理项目建档与后期监控的类。
    """

    def __init__(self, project_info, decision_result):
        """
        初始化项目监控。

        :param project_info: 包含项目信息的字典。
        :param decision_result: 投资决策结果。
        """
        self.project_info = project_info
        self.decision_result = decision_result
        self.project_file = {}
        self.monitoring_schedule = {}
        self.alerts = []

    def create_project_file(self, all_reports):
        """
        创建项目档案。
        :param all_reports: 包含所有评估报告的字典。
        :return: 项目档案字典。
        """
        print(f"为项目 '{self.project_info['ProjectName']}' 创建档案...")
        
        self.project_file = {
            'basic_info': {
                'project_name': self.project_info.get('ProjectName'),
                'investment_amount': self.project_info.get('InvestmentAmount'),
                'industry': self.project_info.get('Industry'),
                'file_creation_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'project_status': self._determine_initial_status()
            },
            'evaluation_reports': {
                'due_diligence': all_reports.get('due_diligence', {}),
                'risk_assessment': all_reports.get('risk_assessment', {}),
                'compliance_review': all_reports.get('compliance_review', {}),
                'investment_decision': self.decision_result
            },
            'key_metrics': self._extract_key_metrics(all_reports),
            'monitoring_points': self._define_monitoring_points(),
            'document_trail': self._initialize_document_trail()
        }
        
        print("项目档案创建完成。")
        return self.project_file

    def _determine_initial_status(self):
        """确定项目初始状态"""
        decision = self.decision_result.get('decision', '未知')
        
        if decision == "批准":
            return "已批准-待投资"
        elif decision == "有条件批准":
            return "有条件批准-待满足条件"
        elif decision == "拒绝":
            return "已拒绝"
        else:
            return "状态未知"

    def _extract_key_metrics(self, all_reports):
        """从各报告中提取关键指标"""
        risk_report = all_reports.get('risk_assessment', {})
        compliance_report = all_reports.get('compliance_review', {})
        
        return {
            'overall_risk_score': risk_report.get('overall_risk_score', 0),
            'risk_level': risk_report.get('risk_level', '未知'),
            'compliance_score': compliance_report.get('overall_compliance_score', 0),
            'compliance_status': compliance_report.get('compliance_status', '未知'),
            'decision_score': self.decision_result.get('decision_score', 0)
        }

    def _define_monitoring_points(self):
        """定义监控要点"""
        decision = self.decision_result.get('decision', '')
        
        monitoring_points = {
            'financial_performance': {
                'frequency': '季度',
                'metrics': ['收入增长', '利润率', '现金流'],
                'next_review': self._calculate_next_review_date('quarterly')
            },
            'risk_monitoring': {
                'frequency': '月度',
                'metrics': ['市场风险', '信用风险', '运营风险'],
                'next_review': self._calculate_next_review_date('monthly')
            },
            'compliance_check': {
                'frequency': '半年度',
                'metrics': ['监管合规', '内部政策', 'ESG标准'],
                'next_review': self._calculate_next_review_date('semi-annual')
            }
        }
        
        # 如果是有条件批准，添加条件监控
        if decision == "有条件批准":
            conditions = self.decision_result.get('conditions', [])
            monitoring_points['condition_fulfillment'] = {
                'frequency': '月度',
                'metrics': conditions,
                'next_review': self._calculate_next_review_date('monthly')
            }
        
        return monitoring_points

    def _calculate_next_review_date(self, frequency):
        """计算下次审查日期"""
        today = datetime.now()
        
        if frequency == 'monthly':
            return (today + timedelta(days=30)).strftime('%Y-%m-%d')
        elif frequency == 'quarterly':
            return (today + timedelta(days=90)).strftime('%Y-%m-%d')
        elif frequency == 'semi-annual':
            return (today + timedelta(days=180)).strftime('%Y-%m-%d')
        elif frequency == 'annual':
            return (today + timedelta(days=365)).strftime('%Y-%m-%d')
        else:
            return (today + timedelta(days=30)).strftime('%Y-%m-%d')

    def _initialize_document_trail(self):
        """初始化文档追踪"""
        return [
            {
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'action': '项目档案创建',
                'operator': '系统',
                'description': '初始项目档案建立完成'
            }
        ]

    def setup_monitoring_schedule(self):
        """设置监控计划"""
        print("设置项目监控计划...")
        
        schedule = {}
        monitoring_points = self.project_file.get('monitoring_points', {})
        
        for point_name, point_info in monitoring_points.items():
            schedule[point_name] = {
                'frequency': point_info['frequency'],
                'next_due_date': point_info['next_review'],
                'status': '待执行',
                'responsible_party': self._assign_responsible_party(point_name)
            }
        
        self.monitoring_schedule = schedule
        print("监控计划设置完成。")
        return schedule

    def _assign_responsible_party(self, monitoring_point):
        """为不同监控点分配负责方"""
        assignments = {
            'financial_performance': '财务部门',
            'risk_monitoring': '风险管理部门',
            'compliance_check': '合规部门',
            'condition_fulfillment': '投资管理部门'
        }
        return assignments.get(monitoring_point, '投资管理部门')

    def update_project_status(self, new_status, notes=""):
        """更新项目状态"""
        old_status = self.project_file['basic_info']['project_status']
        self.project_file['basic_info']['project_status'] = new_status
        
        # 添加到文档追踪
        self.project_file['document_trail'].append({
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'action': '状态更新',
            'operator': '系统',
            'description': f'状态从 "{old_status}" 更新为 "{new_status}". 备注: {notes}'
        })
        
        print(f"项目状态已更新: {old_status} -> {new_status}")

    def add_monitoring_alert(self, alert_type, message, severity="中等"):
        """添加监控预警"""
        alert = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'type': alert_type,
            'message': message,
            'severity': severity,
            'status': '待处理'
        }
        
        self.alerts.append(alert)
        print(f"添加监控预警: {alert_type} - {message}")
        return alert

    def generate_monitoring_report(self):
        """生成监控报告"""
        print("生成项目监控报告...")
        
        report = {
            'report_date': datetime.now().strftime('%Y-%m-%d'),
            'project_summary': {
                'name': self.project_file['basic_info']['project_name'],
                'current_status': self.project_file['basic_info']['project_status'],
                'investment_amount': self.project_file['basic_info']['investment_amount'],
                'days_since_approval': self._calculate_days_since_approval()
            },
            'key_metrics_status': self.project_file['key_metrics'],
            'monitoring_schedule_status': self._get_schedule_status(),
            'recent_alerts': self.alerts[-5:] if len(self.alerts) > 5 else self.alerts,
            'next_actions': self._generate_next_actions(),
            'overall_health': self._assess_project_health()
        }
        
        print("监控报告生成完成。")
        return report

    def _calculate_days_since_approval(self):
        """计算项目批准后的天数"""
        decision_date = self.decision_result.get('decision_date')
        if decision_date:
            decision_dt = datetime.strptime(decision_date, '%Y-%m-%d')
            return (datetime.now() - decision_dt).days
        return 0

    def _get_schedule_status(self):
        """获取监控计划状态"""
        status_summary = {}
        for point, schedule in self.monitoring_schedule.items():
            due_date = datetime.strptime(schedule['next_due_date'], '%Y-%m-%d')
            days_until_due = (due_date - datetime.now()).days
            
            if days_until_due < 0:
                status_summary[point] = "逾期"
            elif days_until_due <= 7:
                status_summary[point] = "即将到期"
            else:
                status_summary[point] = "正常"
        
        return status_summary

    def _generate_next_actions(self):
        """生成下一步行动建议"""
        actions = []
        
        # 检查逾期的监控项
        for point, schedule in self.monitoring_schedule.items():
            due_date = datetime.strptime(schedule['next_due_date'], '%Y-%m-%d')
            if (due_date - datetime.now()).days < 0:
                actions.append(f"执行逾期的{point}监控")
        
        # 检查未处理的预警
        unresolved_alerts = [alert for alert in self.alerts if alert['status'] == '待处理']
        if unresolved_alerts:
            actions.append(f"处理{len(unresolved_alerts)}个待处理预警")
        
        # 如果是有条件批准，检查条件完成情况
        if self.decision_result.get('decision') == "有条件批准":
            actions.append("检查条件满足情况")
        
        return actions if actions else ["无需要行动"]

    def _assess_project_health(self):
        """评估项目健康状况"""
        risk_score = self.project_file['key_metrics']['overall_risk_score']
        compliance_score = self.project_file['key_metrics']['compliance_score']
        
        # 检查预警数量
        high_severity_alerts = len([a for a in self.alerts if a['severity'] == '高' and a['status'] == '待处理'])
        
        if high_severity_alerts > 0:
            return "需要关注"
        elif risk_score > 7 or compliance_score < 80:
            return "需要关注"
        elif risk_score <= 5 and compliance_score >= 90:
            return "健康"
        else:
            return "正常"

if __name__ == '__main__':
    # 示例用法
    example_project = {
        'ProjectName': 'Project B',
        'InvestmentAmount': 1200000,
        'Industry': 'Health'
    }
    
    example_decision = {
        'decision': '有条件批准',
        'decision_date': '2024-01-15',
        'conditions': ['制定详细的风险缓解计划', '完善合规措施']
    }
    
    example_reports = {
        'risk_assessment': {
            'overall_risk_score': 5.2,
            'risk_level': '中等风险'
        },
        'compliance_review': {
            'overall_compliance_score': 85.0,
            'compliance_status': '基本合规'
        }
    }
    
    monitor = ProjectMonitoring(example_project, example_decision)
    
    # 创建项目档案
    project_file = monitor.create_project_file(example_reports)
    
    # 设置监控计划
    schedule = monitor.setup_monitoring_schedule()
    
    # 添加示例预警
    monitor.add_monitoring_alert("风险监控", "市场波动加大", "中等")
    
    # 生成监控报告
    monitoring_report = monitor.generate_monitoring_report()
    
    print("\n完整的项目监控报告:")
    print(json.dumps(monitoring_report, indent=4, ensure_ascii=False))
