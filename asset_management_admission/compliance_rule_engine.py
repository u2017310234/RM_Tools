"""
动态合规规则引擎
可视化合规规则配置和执行系统
"""

import json
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import uuid

class RuleType(Enum):
    """规则类型"""
    MANDATORY = "mandatory"  # 强制性规则
    ADVISORY = "advisory"    # 建议性规则
    WARNING = "warning"      # 警告性规则

class ConditionOperator(Enum):
    """条件操作符"""
    EQUALS = "equals"
    NOT_EQUALS = "not_equals"
    GREATER_THAN = "greater_than"
    LESS_THAN = "less_than"
    GREATER_EQUAL = "greater_equal"
    LESS_EQUAL = "less_equal"
    CONTAINS = "contains"
    NOT_CONTAINS = "not_contains"
    IN_LIST = "in_list"
    NOT_IN_LIST = "not_in_list"
    REGEX_MATCH = "regex_match"
    IS_EMPTY = "is_empty"
    NOT_EMPTY = "not_empty"

class LogicalOperator(Enum):
    """逻辑操作符"""
    AND = "and"
    OR = "or"
    NOT = "not"

@dataclass
class RuleCondition:
    """规则条件"""
    field_name: str
    operator: ConditionOperator
    value: Any
    description: str = ""

@dataclass
class RuleAction:
    """规则动作"""
    action_type: str  # 'require_document', 'set_flag', 'block_process', 'send_notification'
    parameters: Dict[str, Any]
    description: str = ""

@dataclass
class ComplianceRule:
    """合规规则"""
    rule_id: str
    rule_name: str
    rule_type: RuleType
    description: str
    conditions: List[RuleCondition]
    logical_operator: LogicalOperator
    actions: List[RuleAction]
    is_active: bool
    created_by: str
    created_time: str
    last_modified: str
    tags: List[str]
    priority: int  # 1-10，数字越大优先级越高

@dataclass
class RuleExecutionResult:
    """规则执行结果"""
    rule_id: str
    rule_name: str
    is_triggered: bool
    matched_conditions: List[str]
    executed_actions: List[Dict[str, Any]]
    execution_time: str
    error_message: Optional[str] = None

class DynamicComplianceRuleEngine:
    """
    动态合规规则引擎
    """
    
    def __init__(self):
        """初始化合规规则引擎"""
        self.rules = {}  # 存储合规规则
        self.rule_execution_history = []  # 规则执行历史
        self.rule_templates = {}  # 规则模板
        self.field_definitions = {}  # 字段定义
        
        # 初始化预定义规则模板
        self._initialize_rule_templates()
        
        # 初始化字段定义
        self._initialize_field_definitions()
        
        # 操作符处理函数映射
        self.operator_handlers = {
            ConditionOperator.EQUALS: self._handle_equals,
            ConditionOperator.NOT_EQUALS: self._handle_not_equals,
            ConditionOperator.GREATER_THAN: self._handle_greater_than,
            ConditionOperator.LESS_THAN: self._handle_less_than,
            ConditionOperator.GREATER_EQUAL: self._handle_greater_equal,
            ConditionOperator.LESS_EQUAL: self._handle_less_equal,
            ConditionOperator.CONTAINS: self._handle_contains,
            ConditionOperator.NOT_CONTAINS: self._handle_not_contains,
            ConditionOperator.IN_LIST: self._handle_in_list,
            ConditionOperator.NOT_IN_LIST: self._handle_not_in_list,
            ConditionOperator.REGEX_MATCH: self._handle_regex_match,
            ConditionOperator.IS_EMPTY: self._handle_is_empty,
            ConditionOperator.NOT_EMPTY: self._handle_not_empty
        }
        
        # 动作处理函数映射
        self.action_handlers = {
            'require_document': self._handle_require_document,
            'set_flag': self._handle_set_flag,
            'block_process': self._handle_block_process,
            'send_notification': self._handle_send_notification,
            'set_approval_level': self._handle_set_approval_level,
            'add_restriction': self._handle_add_restriction
        }
    
    def _initialize_rule_templates(self):
        """初始化规则模板"""
        self.rule_templates = {
            'real_estate_compliance': {
                'name': '房地产项目合规检查',
                'description': '检查房地产项目的合规性要求',
                'conditions': [
                    {
                        'field_name': 'industry',
                        'operator': ConditionOperator.EQUALS,
                        'value': '房地产',
                        'description': '项目所属行业为房地产'
                    },
                    {
                        'field_name': 'financing_amount',
                        'operator': ConditionOperator.GREATER_THAN,
                        'value': 1000000000,  # 10亿
                        'description': '融资规模大于10亿'
                    }
                ],
                'actions': [
                    {
                        'action_type': 'require_document',
                        'parameters': {
                            'document_types': ['432合规证明', '土地使用证', '建设许可证'],
                            'mandatory': True
                        },
                        'description': '要求提供432合规证明等文件'
                    }
                ]
            },
            'large_amount_approval': {
                'name': '大额项目审批',
                'description': '大额项目需要更高级别审批',
                'conditions': [
                    {
                        'field_name': 'project_amount',
                        'operator': ConditionOperator.GREATER_THAN,
                        'value': 500000000,  # 5亿
                        'description': '项目金额大于5亿'
                    }
                ],
                'actions': [
                    {
                        'action_type': 'set_approval_level',
                        'parameters': {
                            'level': 'board_approval',
                            'reason': '大额项目需要董事会审批'
                        },
                        'description': '设置为董事会审批级别'
                    }
                ]
            },
            'high_risk_industry': {
                'name': '高风险行业限制',
                'description': '限制特定高风险行业的投资',
                'conditions': [
                    {
                        'field_name': 'industry',
                        'operator': ConditionOperator.IN_LIST,
                        'value': ['P2P金融', '虚拟货币', '高污染制造'],
                        'description': '项目属于高风险行业'
                    }
                ],
                'actions': [
                    {
                        'action_type': 'block_process',
                        'parameters': {
                            'reason': '该行业属于投资限制清单',
                            'allow_override': False
                        },
                        'description': '阻止项目继续进行'
                    }
                ]
            }
        }
    
    def _initialize_field_definitions(self):
        """初始化字段定义"""
        self.field_definitions = {
            'project_name': {
                'type': 'string',
                'description': '项目名称',
                'required': True
            },
            'project_amount': {
                'type': 'number',
                'description': '项目金额',
                'unit': '元',
                'required': True
            },
            'financing_amount': {
                'type': 'number',
                'description': '融资金额',
                'unit': '元',
                'required': False
            },
            'industry': {
                'type': 'string',
                'description': '所属行业',
                'allowed_values': ['房地产', '制造业', '金融服务', '科技', '医疗健康', '教育', '其他'],
                'required': True
            },
            'project_region': {
                'type': 'string',
                'description': '项目地区',
                'required': False
            },
            'risk_rating': {
                'type': 'string',
                'description': '风险评级',
                'allowed_values': ['低风险', '中等风险', '高风险', '极高风险'],
                'required': False
            },
            'counterparty_type': {
                'type': 'string',
                'description': '交易对手类型',
                'allowed_values': ['国有企业', '民营企业', '外资企业', '政府平台'],
                'required': False
            },
            'has_guarantor': {
                'type': 'boolean',
                'description': '是否有担保方',
                'required': False
            },
            'project_duration': {
                'type': 'number',
                'description': '项目期限',
                'unit': '月',
                'required': False
            }
        }
    
    def create_rule_from_template(self, template_name: str, rule_name: str, 
                                 customizations: Dict[str, Any] = None) -> str:
        """
        从模板创建规则
        
        :param template_name: 模板名称
        :param rule_name: 新规则名称
        :param customizations: 自定义参数
        :return: 规则ID
        """
        if template_name not in self.rule_templates:
            raise ValueError(f"模板 '{template_name}' 不存在")
        
        template = self.rule_templates[template_name]
        customizations = customizations or {}
        
        # 生成规则ID
        rule_id = str(uuid.uuid4())
        
        # 创建规则条件
        conditions = []
        for cond_template in template['conditions']:
            condition = RuleCondition(
                field_name=cond_template['field_name'],
                operator=cond_template['operator'],
                value=customizations.get(cond_template['field_name'], cond_template['value']),
                description=cond_template['description']
            )
            conditions.append(condition)
        
        # 创建规则动作
        actions = []
        for action_template in template['actions']:
            action = RuleAction(
                action_type=action_template['action_type'],
                parameters=action_template['parameters'].copy(),
                description=action_template['description']
            )
            actions.append(action)
        
        # 创建规则
        rule = ComplianceRule(
            rule_id=rule_id,
            rule_name=rule_name,
            rule_type=RuleType.MANDATORY,
            description=template['description'],
            conditions=conditions,
            logical_operator=LogicalOperator.AND,
            actions=actions,
            is_active=True,
            created_by=customizations.get('created_by', 'system'),
            created_time=datetime.now().isoformat(),
            last_modified=datetime.now().isoformat(),
            tags=customizations.get('tags', [template_name]),
            priority=customizations.get('priority', 5)
        )
        
        self.rules[rule_id] = rule
        
        print(f"从模板 '{template_name}' 创建规则: {rule_name} (ID: {rule_id})")
        return rule_id
    
    def create_custom_rule(self, rule_config: Dict[str, Any]) -> str:
        """
        创建自定义规则
        
        :param rule_config: 规则配置
        :return: 规则ID
        """
        # 生成规则ID
        rule_id = str(uuid.uuid4())
        
        # 解析条件
        conditions = []
        for cond_config in rule_config.get('conditions', []):
            condition = RuleCondition(
                field_name=cond_config['field_name'],
                operator=ConditionOperator(cond_config['operator']),
                value=cond_config['value'],
                description=cond_config.get('description', '')
            )
            conditions.append(condition)
        
        # 解析动作
        actions = []
        for action_config in rule_config.get('actions', []):
            action = RuleAction(
                action_type=action_config['action_type'],
                parameters=action_config.get('parameters', {}),
                description=action_config.get('description', '')
            )
            actions.append(action)
        
        # 创建规则
        rule = ComplianceRule(
            rule_id=rule_id,
            rule_name=rule_config['rule_name'],
            rule_type=RuleType(rule_config.get('rule_type', 'mandatory')),
            description=rule_config.get('description', ''),
            conditions=conditions,
            logical_operator=LogicalOperator(rule_config.get('logical_operator', 'and')),
            actions=actions,
            is_active=rule_config.get('is_active', True),
            created_by=rule_config.get('created_by', 'user'),
            created_time=datetime.now().isoformat(),
            last_modified=datetime.now().isoformat(),
            tags=rule_config.get('tags', []),
            priority=rule_config.get('priority', 5)
        )
        
        self.rules[rule_id] = rule
        
        print(f"创建自定义规则: {rule.rule_name} (ID: {rule_id})")
        return rule_id
    
    def execute_rules(self, project_data: Dict[str, Any]) -> List[RuleExecutionResult]:
        """
        执行合规规则检查
        
        :param project_data: 项目数据
        :return: 规则执行结果列表
        """
        print(f"开始执行合规规则检查...")
        
        results = []
        
        # 按优先级排序规则
        sorted_rules = sorted(
            [(rule_id, rule) for rule_id, rule in self.rules.items() if rule.is_active],
            key=lambda x: x[1].priority,
            reverse=True
        )
        
        for rule_id, rule in sorted_rules:
            try:
                result = self._execute_single_rule(rule, project_data)
                results.append(result)
                
                # 如果是阻止性规则且被触发，停止后续检查
                if result.is_triggered and any(
                    action.action_type == 'block_process' 
                    for action in rule.actions
                ):
                    print(f"规则 '{rule.rule_name}' 触发阻止动作，停止后续检查")
                    break
                    
            except Exception as e:
                error_result = RuleExecutionResult(
                    rule_id=rule_id,
                    rule_name=rule.rule_name,
                    is_triggered=False,
                    matched_conditions=[],
                    executed_actions=[],
                    execution_time=datetime.now().isoformat(),
                    error_message=str(e)
                )
                results.append(error_result)
                print(f"规则 '{rule.rule_name}' 执行出错: {e}")
        
        # 保存执行历史
        self.rule_execution_history.extend(results)
        
        triggered_count = sum(1 for r in results if r.is_triggered)
        print(f"规则检查完成，共执行 {len(results)} 个规则，触发 {triggered_count} 个")
        
        return results
    
    def _execute_single_rule(self, rule: ComplianceRule, 
                           project_data: Dict[str, Any]) -> RuleExecutionResult:
        """执行单个规则"""
        execution_time = datetime.now().isoformat()
        matched_conditions = []
        
        # 评估条件
        condition_results = []
        for condition in rule.conditions:
            is_matched = self._evaluate_condition(condition, project_data)
            condition_results.append(is_matched)
            
            if is_matched:
                matched_conditions.append(condition.description or f"{condition.field_name} {condition.operator.value}")
        
        # 根据逻辑操作符计算最终结果
        if rule.logical_operator == LogicalOperator.AND:
            is_triggered = all(condition_results)
        elif rule.logical_operator == LogicalOperator.OR:
            is_triggered = any(condition_results)
        else:  # NOT
            is_triggered = not any(condition_results)
        
        executed_actions = []
        
        # 如果规则被触发，执行动作
        if is_triggered:
            for action in rule.actions:
                try:
                    action_result = self._execute_action(action, project_data)
                    executed_actions.append({
                        'action_type': action.action_type,
                        'parameters': action.parameters,
                        'result': action_result,
                        'description': action.description
                    })
                except Exception as e:
                    executed_actions.append({
                        'action_type': action.action_type,
                        'parameters': action.parameters,
                        'result': None,
                        'error': str(e),
                        'description': action.description
                    })
        
        return RuleExecutionResult(
            rule_id=rule.rule_id,
            rule_name=rule.rule_name,
            is_triggered=is_triggered,
            matched_conditions=matched_conditions,
            executed_actions=executed_actions,
            execution_time=execution_time
        )
    
    def _evaluate_condition(self, condition: RuleCondition, 
                          project_data: Dict[str, Any]) -> bool:
        """评估单个条件"""
        field_value = project_data.get(condition.field_name)
        
        handler = self.operator_handlers.get(condition.operator)
        if not handler:
            raise ValueError(f"不支持的操作符: {condition.operator}")
        
        return handler(field_value, condition.value)
    
    def _execute_action(self, action: RuleAction, project_data: Dict[str, Any]) -> Any:
        """执行单个动作"""
        handler = self.action_handlers.get(action.action_type)
        if not handler:
            raise ValueError(f"不支持的动作类型: {action.action_type}")
        
        return handler(action.parameters, project_data)
    
    # 条件操作符处理函数
    def _handle_equals(self, field_value: Any, condition_value: Any) -> bool:
        return field_value == condition_value
    
    def _handle_not_equals(self, field_value: Any, condition_value: Any) -> bool:
        return field_value != condition_value
    
    def _handle_greater_than(self, field_value: Any, condition_value: Any) -> bool:
        return field_value is not None and field_value > condition_value
    
    def _handle_less_than(self, field_value: Any, condition_value: Any) -> bool:
        return field_value is not None and field_value < condition_value
    
    def _handle_greater_equal(self, field_value: Any, condition_value: Any) -> bool:
        return field_value is not None and field_value >= condition_value
    
    def _handle_less_equal(self, field_value: Any, condition_value: Any) -> bool:
        return field_value is not None and field_value <= condition_value
    
    def _handle_contains(self, field_value: Any, condition_value: Any) -> bool:
        return field_value is not None and str(condition_value) in str(field_value)
    
    def _handle_not_contains(self, field_value: Any, condition_value: Any) -> bool:
        return field_value is None or str(condition_value) not in str(field_value)
    
    def _handle_in_list(self, field_value: Any, condition_value: Any) -> bool:
        return field_value in condition_value if isinstance(condition_value, list) else False
    
    def _handle_not_in_list(self, field_value: Any, condition_value: Any) -> bool:
        return field_value not in condition_value if isinstance(condition_value, list) else True
    
    def _handle_regex_match(self, field_value: Any, condition_value: Any) -> bool:
        if field_value is None:
            return False
        try:
            return bool(re.match(condition_value, str(field_value)))
        except re.error:
            return False
    
    def _handle_is_empty(self, field_value: Any, condition_value: Any) -> bool:
        return field_value is None or field_value == "" or field_value == []
    
    def _handle_not_empty(self, field_value: Any, condition_value: Any) -> bool:
        return field_value is not None and field_value != "" and field_value != []
    
    # 动作处理函数
    def _handle_require_document(self, parameters: Dict[str, Any], 
                               project_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理要求文档动作"""
        document_types = parameters.get('document_types', [])
        mandatory = parameters.get('mandatory', True)
        
        return {
            'action': 'require_document',
            'required_documents': document_types,
            'mandatory': mandatory,
            'message': f"项目需要提供以下文档: {', '.join(document_types)}"
        }
    
    def _handle_set_flag(self, parameters: Dict[str, Any], 
                        project_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理设置标记动作"""
        flag_name = parameters.get('flag_name')
        flag_value = parameters.get('flag_value', True)
        
        return {
            'action': 'set_flag',
            'flag_name': flag_name,
            'flag_value': flag_value,
            'message': f"设置项目标记: {flag_name} = {flag_value}"
        }
    
    def _handle_block_process(self, parameters: Dict[str, Any], 
                            project_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理阻止流程动作"""
        reason = parameters.get('reason', '不符合合规要求')
        allow_override = parameters.get('allow_override', False)
        
        return {
            'action': 'block_process',
            'reason': reason,
            'allow_override': allow_override,
            'message': f"项目被阻止: {reason}",
            'blocked': True
        }
    
    def _handle_send_notification(self, parameters: Dict[str, Any], 
                                project_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理发送通知动作"""
        recipients = parameters.get('recipients', [])
        message = parameters.get('message', '合规检查通知')
        urgency = parameters.get('urgency', 'normal')
        
        return {
            'action': 'send_notification',
            'recipients': recipients,
            'message': message,
            'urgency': urgency,
            'sent_time': datetime.now().isoformat()
        }
    
    def _handle_set_approval_level(self, parameters: Dict[str, Any], 
                                 project_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理设置审批级别动作"""
        level = parameters.get('level', 'standard')
        reason = parameters.get('reason', '根据合规规则要求')
        
        return {
            'action': 'set_approval_level',
            'approval_level': level,
            'reason': reason,
            'message': f"设置审批级别为: {level}"
        }
    
    def _handle_add_restriction(self, parameters: Dict[str, Any], 
                              project_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理添加限制条件动作"""
        restrictions = parameters.get('restrictions', [])
        
        return {
            'action': 'add_restriction',
            'restrictions': restrictions,
            'message': f"添加限制条件: {', '.join(restrictions)}"
        }
    
    def get_rule_summary(self) -> Dict[str, Any]:
        """获取规则摘要"""
        active_rules = [rule for rule in self.rules.values() if rule.is_active]
        inactive_rules = [rule for rule in self.rules.values() if not rule.is_active]
        
        # 按类型分组
        rule_types = {}
        for rule in active_rules:
            rule_type = rule.rule_type.value
            if rule_type not in rule_types:
                rule_types[rule_type] = 0
            rule_types[rule_type] += 1
        
        # 按标签分组
        tags = {}
        for rule in active_rules:
            for tag in rule.tags:
                if tag not in tags:
                    tags[tag] = 0
                tags[tag] += 1
        
        return {
            'total_rules': len(self.rules),
            'active_rules': len(active_rules),
            'inactive_rules': len(inactive_rules),
            'rule_types': rule_types,
            'tags': tags,
            'execution_history_count': len(self.rule_execution_history)
        }
    
    def generate_compliance_report(self, execution_results: List[RuleExecutionResult]) -> Dict[str, Any]:
        """生成合规检查报告"""
        triggered_rules = [r for r in execution_results if r.is_triggered]
        blocked_rules = [r for r in triggered_rules 
                        if any(action.get('blocked', False) 
                              for action in r.executed_actions)]
        
        # 统计动作类型
        action_stats = {}
        for result in triggered_rules:
            for action in result.executed_actions:
                action_type = action['action_type']
                if action_type not in action_stats:
                    action_stats[action_type] = 0
                action_stats[action_type] += 1
        
        # 生成建议
        recommendations = []
        if blocked_rules:
            recommendations.append("项目存在阻止性合规问题，需要先解决相关问题")
        
        required_docs = []
        for result in triggered_rules:
            for action in result.executed_actions:
                if action['action_type'] == 'require_document':
                    required_docs.extend(action.get('result', {}).get('required_documents', []))
        
        if required_docs:
            unique_docs = list(set(required_docs))
            recommendations.append(f"需要提供以下文档: {', '.join(unique_docs)}")
        
        report = {
            'report_time': datetime.now().isoformat(),
            'total_rules_checked': len(execution_results),
            'triggered_rules_count': len(triggered_rules),
            'blocked_rules_count': len(blocked_rules),
            'compliance_status': 'BLOCKED' if blocked_rules else ('CONDITIONAL' if triggered_rules else 'COMPLIANT'),
            'triggered_rules': [
                {
                    'rule_name': r.rule_name,
                    'matched_conditions': r.matched_conditions,
                    'actions_count': len(r.executed_actions)
                }
                for r in triggered_rules
            ],
            'action_statistics': action_stats,
            'recommendations': recommendations,
            'required_documents': list(set(required_docs)) if required_docs else [],
            'execution_errors': [
                {'rule_name': r.rule_name, 'error': r.error_message}
                for r in execution_results if r.error_message
            ]
        }
        
        return report

# 示例用法
if __name__ == '__main__':
    print("=== 动态合规规则引擎演示 ===")
    
    # 创建规则引擎
    engine = DynamicComplianceRuleEngine()
    
    # 从模板创建规则
    print(f"\n=== 从模板创建规则 ===")
    rule1_id = engine.create_rule_from_template(
        'real_estate_compliance',
        '房地产项目合规检查规则',
        {'created_by': 'admin', 'priority': 8}
    )
    
    rule2_id = engine.create_rule_from_template(
        'large_amount_approval',
        '大额项目审批规则',
        {'created_by': 'admin', 'priority': 9}
    )
    
    # 创建自定义规则
    print(f"\n=== 创建自定义规则 ===")
    custom_rule_config = {
        'rule_name': '高风险地区限制',
        'rule_type': 'warning',
        'description': '限制在高风险地区的投资',
        'conditions': [
            {
                'field_name': 'project_region',
                'operator': 'in_list',
                'value': ['某某省', '某某市'],
                'description': '项目位于高风险地区'
            }
        ],
        'actions': [
            {
                'action_type': 'send_notification',
                'parameters': {
                    'recipients': ['risk_manager@company.com'],
                    'message': '发现高风险地区项目，请重点关注',
                    'urgency': 'high'
                },
                'description': '通知风险管理人员'
            },
            {
                'action_type': 'set_flag',
                'parameters': {
                    'flag_name': 'high_risk_region',
                    'flag_value': True
                },
                'description': '标记为高风险地区项目'
            }
        ],
        'logical_operator': 'and',
        'created_by': 'compliance_manager',
        'tags': ['地区风险', '投资限制'],
        'priority': 6
    }
    
    rule3_id = engine.create_custom_rule(custom_rule_config)
    
    # 模拟项目数据
    print(f"\n=== 执行合规检查 ===")
    test_project = {
        'project_name': '某房地产开发项目',
        'project_amount': 1500000000,  # 15亿
        'financing_amount': 1200000000,  # 12亿
        'industry': '房地产',
        'project_region': '某某省',
        'risk_rating': '中等风险',
        'counterparty_type': '民营企业',
        'has_guarantor': True,
        'project_duration': 36
    }
    
    # 执行规则检查
    execution_results = engine.execute_rules(test_project)
    
    print(f"\n规则执行结果:")
    for result in execution_results:
        print(f"- 规则: {result.rule_name}")
        print(f"  触发: {'是' if result.is_triggered else '否'}")
        if result.is_triggered:
            print(f"  匹配条件: {', '.join(result.matched_conditions)}")
            print(f"  执行动作: {len(result.executed_actions)}个")
            for action in result.executed_actions:
                print(f"    - {action['action_type']}: {action.get('description', '')}")
        if result.error_message:
            print(f"  错误: {result.error_message}")
        print()
    
    # 生成合规报告
    print(f"=== 合规检查报告 ===")
    compliance_report = engine.generate_compliance_report(execution_results)
    
    print(f"合规状态: {compliance_report['compliance_status']}")
    print(f"检查规则数: {compliance_report['total_rules_checked']}")
    print(f"触发规则数: {compliance_report['triggered_rules_count']}")
    
    if compliance_report['required_documents']:
        print(f"需要文档: {', '.join(compliance_report['required_documents'])}")
    
    print("建议措施:")
    for i, rec in enumerate(compliance_report['recommendations'], 1):
        print(f"  {i}. {rec}")
    
    # 规则摘要
    print(f"\n=== 规则引擎摘要 ===")
    summary = engine.get_rule_summary()
    
    print(f"总规则数: {summary['total_rules']}")
    print(f"活跃规则数: {summary['active_rules']}")
    print("规则类型分布:")
    for rule_type, count in summary['rule_types'].items():
        print(f"  {rule_type}: {count}个")
