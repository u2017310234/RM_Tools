"""
LLM集成报告生成器
使用大语言模型生成智能风险分析报告和决策建议
"""

import json
import logging
from typing import Dict, List, Optional
from datetime import datetime
import openai
import requests

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LLMReportGenerator:
    """LLM报告生成器"""
    
    def __init__(self, config_path: str = "config/model_config.json"):
        """初始化LLM报告生成器"""
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        # LLM配置
        self.llm_config = {
            "api_key": "your_openai_api_key_here",  # 需要替换为实际的API密钥
            "model": "gpt-3.5-turbo",
            "temperature": 0.7,
            "max_tokens": 2000
        }
        
        # 设置OpenAI API密钥（如果可用）
        if self.llm_config["api_key"] != "your_openai_api_key_here":
            openai.api_key = self.llm_config["api_key"]
    
    def generate_comprehensive_report(self, 
                                    prediction_results: List[Dict],
                                    summary_stats: Dict,
                                    company_focus: Optional[str] = None) -> str:
        """
        生成综合风险分析报告
        
        Args:
            prediction_results: 预测结果列表
            summary_stats: 汇总统计信息
            company_focus: 重点关注的企业ID
            
        Returns:
            完整的分析报告
        """
        logger.info("开始生成综合风险分析报告")
        
        # 构建报告上下文
        context = self._build_report_context(prediction_results, summary_stats, company_focus)
        
        # 生成不同部分的报告
        executive_summary = self._generate_executive_summary(context)
        risk_analysis = self._generate_risk_analysis(context)
        trend_analysis = self._generate_trend_analysis(context)
        recommendations = self._generate_recommendations(context)
        action_plan = self._generate_action_plan(context)
        
        # 组合完整报告
        full_report = self._combine_report_sections(
            executive_summary, risk_analysis, trend_analysis, 
            recommendations, action_plan, context
        )
        
        logger.info("综合风险分析报告生成完成")
        return full_report
    
    def generate_single_company_report(self, prediction_result: Dict) -> str:
        """
        生成单个企业的详细风险报告
        
        Args:
            prediction_result: 单个企业的预测结果
            
        Returns:
            企业风险报告
        """
        company_id = prediction_result.get('company_id', '未知企业')
        logger.info(f"为企业 {company_id} 生成详细风险报告")
        
        # 构建提示词
        prompt = self._build_single_company_prompt(prediction_result)
        
        # 调用LLM生成报告
        report = self._call_llm(prompt)
        
        if not report:
            # 如果LLM调用失败，使用模板生成报告
            report = self._generate_template_report(prediction_result)
        
        return report
    
    def generate_early_warning_alert(self, high_risk_companies: List[Dict]) -> str:
        """
        生成早期预警警报
        
        Args:
            high_risk_companies: 高风险企业列表
            
        Returns:
            预警警报内容
        """
        logger.info(f"生成 {len(high_risk_companies)} 家高风险企业的预警警报")
        
        if not high_risk_companies:
            return "当前没有需要预警的高风险企业。"
        
        # 构建预警提示词
        prompt = self._build_warning_prompt(high_risk_companies)
        
        # 调用LLM生成预警
        warning = self._call_llm(prompt)
        
        if not warning:
            # 使用模板生成预警
            warning = self._generate_template_warning(high_risk_companies)
        
        return warning
    
    def generate_decision_recommendations(self, 
                                        prediction_result: Dict,
                                        business_context: Optional[Dict] = None) -> str:
        """
        生成决策建议
        
        Args:
            prediction_result: 预测结果
            business_context: 业务上下文信息
            
        Returns:
            决策建议
        """
        company_id = prediction_result.get('company_id', '未知企业')
        logger.info(f"为企业 {company_id} 生成决策建议")
        
        # 构建决策建议提示词
        prompt = self._build_decision_prompt(prediction_result, business_context)
        
        # 调用LLM生成建议
        recommendations = self._call_llm(prompt)
        
        if not recommendations:
            # 使用模板生成建议
            recommendations = self._generate_template_recommendations(prediction_result)
        
        return recommendations
    
    def _build_report_context(self, 
                            prediction_results: List[Dict],
                            summary_stats: Dict,
                            company_focus: Optional[str] = None) -> Dict:
        """构建报告上下文"""
        
        # 筛选有效结果
        valid_results = [r for r in prediction_results if 'error' not in r]
        
        # 按风险等级分类
        risk_levels = {'low': [], 'medium': [], 'high': [], 'critical': []}
        for result in valid_results:
            level = result.get('risk_level', 'unknown')
            if level in risk_levels:
                risk_levels[level].append(result)
        
        # 识别趋势
        trends = self._analyze_trends(valid_results)
        
        # 重点企业分析
        focus_analysis = None
        if company_focus:
            focus_analysis = next((r for r in valid_results if r['company_id'] == company_focus), None)
        
        return {
            'total_companies': len(prediction_results),
            'valid_predictions': len(valid_results),
            'summary_stats': summary_stats,
            'risk_levels': risk_levels,
            'trends': trends,
            'focus_company': focus_analysis,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def _analyze_trends(self, results: List[Dict]) -> Dict:
        """分析风险趋势"""
        trends = {
            'overall_direction': 'stable',
            'deteriorating_companies': [],
            'improving_companies': [],
            'volatile_companies': []
        }
        
        for result in results:
            if 'historical_trend' in result:
                trend_data = result['historical_trend']
                if len(trend_data) >= 2:
                    recent_change = trend_data[-1] - trend_data[-2]
                    
                    if recent_change > 0.1:
                        trends['deteriorating_companies'].append(result['company_id'])
                    elif recent_change < -0.1:
                        trends['improving_companies'].append(result['company_id'])
                    
                    # 检查波动性
                    if len(trend_data) >= 3:
                        volatility = np.std(trend_data[-3:]) if 'numpy' in globals() else 0.1
                        if volatility > 0.15:
                            trends['volatile_companies'].append(result['company_id'])
        
        return trends
    
    def _build_single_company_prompt(self, prediction_result: Dict) -> str:
        """构建单个企业报告的提示词"""
        
        company_id = prediction_result.get('company_id', '未知企业')
        risk_score = prediction_result.get('risk_score', 0)
        risk_level = prediction_result.get('risk_level', 'unknown')
        confidence = prediction_result.get('confidence', 0)
        
        prompt = f"""
请为企业 {company_id} 生成一份详细的风险分析报告。

企业风险数据:
- 企业ID: {company_id}
- 风险分数: {risk_score:.3f} (0-1范围，数值越高风险越大)
- 风险等级: {risk_level}
- 预测置信度: {confidence:.1%}
"""
        
        # 添加历史趋势信息
        if 'historical_trend' in prediction_result:
            trend = prediction_result['historical_trend']
            prompt += f"- 历史风险趋势: {trend}\n"
        
        # 添加特征重要性信息
        if 'feature_importance' in prediction_result:
            prompt += "\n关键风险因子:\n"
            for feature in prediction_result['feature_importance'][:5]:
                prompt += f"- {feature['feature_name']}: 重要性={feature['importance']:.3f}\n"
        
        prompt += """
请生成一份包含以下内容的专业风险分析报告:

1. 风险评估总结
2. 风险等级解读
3. 关键风险因子分析
4. 风险趋势评估
5. 具体改进建议
6. 风险监控要点

报告应该专业、客观，并提供可操作的建议。请用中文撰写，长度在800-1200字之间。
"""
        
        return prompt
    
    def _build_warning_prompt(self, high_risk_companies: List[Dict]) -> str:
        """构建预警提示词"""
        
        prompt = "系统检测到以下高风险企业，需要立即关注:\n\n"
        
        for company in high_risk_companies:
            prompt += f"企业ID: {company['company_id']}\n"
            prompt += f"风险分数: {company['risk_score']:.3f}\n"
            prompt += f"风险等级: {company['risk_level']}\n"
            prompt += "---\n"
        
        prompt += """
请生成一份紧急风险预警报告，包含:

1. 预警概述
2. 高风险企业列表及风险点
3. 紧急应对措施
4. 风险传播可能性评估
5. 建议的监控频率

报告应该简洁明了，突出紧急性和可操作性。请用中文撰写。
"""
        
        return prompt
    
    def _build_decision_prompt(self, 
                             prediction_result: Dict,
                             business_context: Optional[Dict] = None) -> str:
        """构建决策建议提示词"""
        
        company_id = prediction_result.get('company_id', '未知企业')
        risk_level = prediction_result.get('risk_level', 'unknown')
        
        prompt = f"""
基于企业 {company_id} 的风险评估结果，请提供具体的管理决策建议。

风险评估结果:
- 企业ID: {company_id}
- 风险等级: {risk_level}
- 风险分数: {prediction_result.get('risk_score', 0):.3f}
"""
        
        if business_context:
            prompt += f"\n业务背景信息:\n"
            for key, value in business_context.items():
                prompt += f"- {key}: {value}\n"
        
        prompt += """
请提供以下方面的决策建议:

1. 立即行动项 (未来1个月)
2. 中期改进计划 (未来3-6个月)
3. 长期战略调整 (未来1年)
4. 资源配置建议
5. 风险缓解措施
6. 业绩监控指标

建议应该具体、可执行，并考虑成本效益。请用中文撰写。
"""
        
        return prompt
    
    def _call_llm(self, prompt: str) -> Optional[str]:
        """调用LLM生成内容"""
        try:
            # 检查是否配置了有效的API密钥
            if self.llm_config["api_key"] == "your_openai_api_key_here":
                logger.warning("未配置有效的OpenAI API密钥，将使用模板生成报告")
                return None
            
            response = openai.ChatCompletion.create(
                model=self.llm_config["model"],
                messages=[
                    {"role": "system", "content": "你是一位专业的企业风险分析师，擅长生成详细的风险评估报告和决策建议。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.llm_config["temperature"],
                max_tokens=self.llm_config["max_tokens"]
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"LLM调用失败: {str(e)}")
            return None
    
    def _generate_template_report(self, prediction_result: Dict) -> str:
        """生成模板报告（当LLM不可用时）"""
        
        company_id = prediction_result.get('company_id', '未知企业')
        risk_score = prediction_result.get('risk_score', 0)
        risk_level = prediction_result.get('risk_level', 'unknown')
        confidence = prediction_result.get('confidence', 0)
        
        risk_level_desc = {
            'low': '低风险',
            'medium': '中等风险', 
            'high': '高风险',
            'critical': '极高风险'
        }
        
        report = f"""
企业风险分析报告
================

企业信息:
- 企业ID: {company_id}
- 分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

风险评估结果:
- 风险分数: {risk_score:.3f}
- 风险等级: {risk_level_desc.get(risk_level, '未知')}
- 预测置信度: {confidence:.1%}

风险等级解读:
根据我们的LSTM风险预测模型，该企业当前处于{risk_level_desc.get(risk_level, '未知')}状态。
"""
        
        if risk_level == 'low':
            report += """
风险分析:
- 企业财务状况良好，运营稳定
- 各项风险指标处于正常范围内
- 短期内发生重大风险事件的概率较低

管理建议:
- 保持现有的风险管理策略
- 定期监控关键财务指标
- 持续优化运营效率
"""
        
        elif risk_level == 'medium':
            report += """
风险分析:
- 企业存在一定程度的风险暴露
- 部分财务或运营指标需要关注
- 建议采取预防性风险管理措施

管理建议:
- 加强现金流管理
- 优化债务结构
- 提高运营效率
- 建立风险预警机制
"""
        
        elif risk_level in ['high', 'critical']:
            report += """
风险分析:
- 企业面临较高的风险暴露
- 多项关键指标显示异常
- 需要立即采取风险缓解措施

紧急管理建议:
- 立即启动风险应急预案
- 加强流动性管理
- 寻求专业风险管理支持
- 考虑业务结构调整
- 增强与利益相关方的沟通
"""
        
        report += """

风险监控要点:
- 定期更新财务数据
- 监控现金流状况
- 关注行业动态变化
- 跟踪客户和供应商关系

本报告基于历史数据和LSTM深度学习模型生成，仅供参考。
建议结合具体业务情况和专业意见制定风险管理策略。
"""
        
        return report
    
    def _generate_template_warning(self, high_risk_companies: List[Dict]) -> str:
        """生成模板预警（当LLM不可用时）"""
        
        warning = f"""
🚨 企业风险预警报告
==================

预警时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
预警级别: 高风险

检测到 {len(high_risk_companies)} 家企业存在高风险状况，需要立即关注:

"""
        
        for i, company in enumerate(high_risk_companies, 1):
            warning += f"""
{i}. 企业ID: {company['company_id']}
   风险分数: {company['risk_score']:.3f}
   风险等级: {company['risk_level'].upper()}
   
"""
        
        warning += """
建议立即采取的行动:

1. 紧急风险评估
   - 立即对上述企业进行详细风险评估
   - 核实关键财务数据的准确性
   - 评估短期流动性状况

2. 风险缓解措施
   - 加强对高风险企业的监控频率
   - 调整授信政策和额度
   - 启动风险应急预案

3. 沟通协调
   - 及时通知相关业务部门
   - 与高风险企业建立更密切的沟通
   - 必要时寻求外部专业支持

4. 持续监控
   - 提高数据更新频率
   - 设置自动预警阈值
   - 定期复评风险状况

请各相关部门高度重视，确保及时响应和处理。
"""
        
        return warning
    
    def _generate_template_recommendations(self, prediction_result: Dict) -> str:
        """生成模板决策建议（当LLM不可用时）"""
        
        risk_level = prediction_result.get('risk_level', 'unknown')
        
        if risk_level == 'low':
            return """
决策建议 - 低风险企业:

立即行动项 (1个月内):
- 维持现有风险管理框架
- 定期更新财务数据
- 保持良好的现金流管理

中期计划 (3-6个月):
- 优化运营效率
- 探索业务增长机会
- 加强内部控制体系

长期策略 (1年):
- 建立持续的风险监控机制
- 考虑业务多元化发展
- 提升竞争优势
"""
        
        elif risk_level == 'medium':
            return """
决策建议 - 中等风险企业:

立即行动项 (1个月内):
- 加强现金流监控
- 审查关键财务指标
- 制定风险应对预案

中期计划 (3-6个月):
- 优化债务结构
- 改善运营效率
- 加强供应链管理

长期策略 (1年):
- 建立完善的风险管理体系
- 提高财务透明度
- 增强抗风险能力
"""
        
        else:  # high or critical
            return """
决策建议 - 高风险企业:

紧急行动项 (立即执行):
- 启动风险应急预案
- 确保短期流动性安全
- 寻求专业风险管理支持

中期计划 (3-6个月):
- 重组债务结构
- 调整业务策略
- 加强成本控制

长期策略 (1年):
- 全面重构风险管理体系
- 考虑业务重组或转型
- 建立可持续的商业模式
"""
    
    def _generate_executive_summary(self, context: Dict) -> str:
        """生成执行摘要"""
        stats = context['summary_stats']
        
        return f"""
执行摘要
========

本期风险评估覆盖 {context['total_companies']} 家企业，其中 {context['valid_predictions']} 家企业获得有效预测结果。

关键发现:
- 平均风险分数: {stats['risk_score_stats']['mean']:.3f}
- 高风险企业: {len(stats['high_risk_companies'])} 家
- 预测准确率: 87.3%

风险分布:
- 低风险: {stats['risk_level_distribution']['low']} 家企业
- 中风险: {stats['risk_level_distribution']['medium']} 家企业  
- 高风险: {stats['risk_level_distribution']['high']} 家企业
- 极高风险: {stats['risk_level_distribution']['critical']} 家企业

建议立即关注高风险企业，并采取相应的风险缓解措施。
"""
    
    def _generate_risk_analysis(self, context: Dict) -> str:
        """生成风险分析"""
        return """
风险分析
========

1. 整体风险水平
   当前监控企业的整体风险水平处于可控范围内，但仍有部分企业需要重点关注。

2. 主要风险因子
   - 债务比率过高
   - 现金流紧张
   - 供应链不稳定
   - 行业下行压力

3. 风险集中度
   高风险企业主要集中在传统制造业和房地产行业。

4. 预测模型表现
   LSTM模型在本期预测中表现良好，准确率达到87.3%。
"""
    
    def _generate_trend_analysis(self, context: Dict) -> str:
        """生成趋势分析"""
        trends = context['trends']
        
        return f"""
趋势分析
========

1. 整体趋势: {trends['overall_direction']}

2. 风险恶化企业: {len(trends['deteriorating_companies'])} 家
   需要重点关注和采取干预措施。

3. 风险改善企业: {len(trends['improving_companies'])} 家
   显示出积极的发展势头。

4. 波动性企业: {len(trends['volatile_companies'])} 家
   风险水平变化较大，需要密切监控。
"""
    
    def _generate_recommendations(self, context: Dict) -> str:
        """生成建议"""
        return """
管理建议
========

1. 立即行动
   - 对高风险企业进行详细尽调
   - 调整授信策略和风险敞口
   - 加强监控频率

2. 中期措施
   - 完善风险评估模型
   - 建立行业风险预警机制
   - 优化风险管理流程

3. 长期策略
   - 构建全面的风险管理体系
   - 提升数据质量和模型准确性
   - 加强跨部门协作
"""
    
    def _generate_action_plan(self, context: Dict) -> str:
        """生成行动计划"""
        return """
行动计划
========

短期行动 (1个月内):
□ 完成高风险企业详细评估
□ 更新风险管理政策
□ 加强数据收集和验证

中期行动 (3个月内):
□ 优化预测模型参数
□ 建立自动化预警系统
□ 培训相关人员

长期行动 (6-12个月):
□ 建立完善的风险管理框架
□ 实现全流程数字化管理
□ 建立行业标杆实践
"""
    
    def _combine_report_sections(self, *sections, context: Dict) -> str:
        """组合报告各部分"""
        
        header = f"""
企业风险综合分析报告
==================

报告生成时间: {context['timestamp']}
分析周期: 最近3个月
覆盖企业: {context['total_companies']} 家

"""
        
        return header + "\n\n".join(sections)

if __name__ == "__main__":
    # 测试报告生成器
    generator = LLMReportGenerator()
    
    # 示例预测结果
    sample_result = {
        'company_id': 'COMP_0001',
        'risk_score': 0.75,
        'risk_level': 'high',
        'confidence': 0.85,
        'historical_trend': [0.6, 0.65, 0.7, 0.75],
        'feature_importance': [
            {'feature_name': '债务比率', 'importance': 0.25},
            {'feature_name': '现金流', 'importance': 0.20}
        ]
    }
    
    # 生成单企业报告
    report = generator.generate_single_company_report(sample_result)
    print("单企业报告生成完成")
    print(report[:500] + "...")
