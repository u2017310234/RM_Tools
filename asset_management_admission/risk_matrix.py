"""
定性风险矩阵工具
结构化定性风险评估和可视化
"""

import json
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
import pandas as pd

class RiskCategory(Enum):
    """风险类别"""
    OPERATIONAL = "operational"
    STRATEGIC = "strategic"
    FINANCIAL = "financial"
    COMPLIANCE = "compliance"
    REPUTATION = "reputation"
    TECHNOLOGY = "technology"
    MARKET = "market"
    CREDIT = "credit"
    LIQUIDITY = "liquidity"
    CUSTOM = "custom"

class RiskLevel(Enum):
    """风险等级"""
    VERY_LOW = 1
    LOW = 2
    MEDIUM = 3
    HIGH = 4
    VERY_HIGH = 5

@dataclass
class RiskDimension:
    """风险评估维度"""
    name: str
    description: str
    scale: List[str]  # 评估等级描述
    weight: float = 1.0

@dataclass
class RiskItem:
    """单个风险项"""
    risk_id: str
    risk_name: str
    category: RiskCategory
    description: str
    probability: int  # 1-5
    impact: int  # 1-5
    current_controls: List[str]
    risk_owner: str
    assessment_date: str
    assessment_rationale: str
    mitigation_measures: List[str]

@dataclass
class RiskMatrixConfig:
    """风险矩阵配置"""
    matrix_size: Tuple[int, int]  # (probability_levels, impact_levels)
    probability_labels: List[str]
    impact_labels: List[str]
    risk_tolerance_matrix: List[List[str]]  # 风险容忍度矩阵
    custom_dimensions: List[RiskDimension]

class QualitativeRiskMatrix:
    """
    定性风险矩阵工具
    """
    
    def __init__(self, config: RiskMatrixConfig = None):
        """
        初始化风险矩阵
        
        :param config: 矩阵配置，如果为None则使用默认配置
        """
        self.config = config or self._create_default_config()
        self.risk_items = {}
        self.risk_categories = {}
        self.assessment_history = []
        
        # 初始化风险类别配置
        self._initialize_risk_categories()
    
    def _create_default_config(self) -> RiskMatrixConfig:
        """创建默认风险矩阵配置"""
        return RiskMatrixConfig(
            matrix_size=(5, 5),
            probability_labels=[
                "极低 (1-5%)",
                "低 (6-25%)", 
                "中等 (26-50%)",
                "高 (51-75%)",
                "极高 (76-100%)"
            ],
            impact_labels=[
                "微小影响",
                "轻微影响",
                "中等影响", 
                "严重影响",
                "灾难性影响"
            ],
            risk_tolerance_matrix=[
                ["低", "低", "中", "中", "高"],      # 极低概率
                ["低", "低", "中", "高", "高"],      # 低概率
                ["低", "中", "中", "高", "极高"],    # 中等概率
                ["中", "中", "高", "高", "极高"],    # 高概率
                ["中", "高", "高", "极高", "极高"]   # 极高概率
            ],
            custom_dimensions=[
                RiskDimension("可控性", "风险的可控程度", ["完全不可控", "难以控制", "部分可控", "基本可控", "完全可控"]),
                RiskDimension("时效性", "风险影响的时间紧迫性", ["长期", "中长期", "中期", "短期", "立即"])
            ]
        )
    
    def _initialize_risk_categories(self):
        """初始化风险类别配置"""
        self.risk_categories = {
            RiskCategory.OPERATIONAL: {
                "name": "运营风险",
                "description": "日常业务运营中的风险",
                "typical_risks": [
                    "人员流失", "系统故障", "流程缺陷", "供应链中断", "质量问题"
                ],
                "assessment_criteria": {
                    "人员因素": ["关键人员依赖", "技能缺口", "培训不足"],
                    "流程因素": ["流程复杂度", "控制点缺失", "执行一致性"],
                    "技术因素": ["系统稳定性", "技术更新", "安全防护"]
                }
            },
            RiskCategory.STRATEGIC: {
                "name": "战略风险", 
                "description": "战略决策和市场定位相关风险",
                "typical_risks": [
                    "市场定位偏差", "竞争策略失误", "投资方向错误", "合作伙伴选择"
                ],
                "assessment_criteria": {
                    "市场因素": ["市场变化", "竞争态势", "客户需求"],
                    "战略因素": ["目标清晰度", "资源配置", "执行能力"],
                    "外部因素": ["政策环境", "技术趋势", "经济环境"]
                }
            },
            RiskCategory.FINANCIAL: {
                "name": "财务风险",
                "description": "财务管理和资金运作风险", 
                "typical_risks": [
                    "现金流问题", "汇率波动", "利率变化", "信用风险", "流动性不足"
                ],
                "assessment_criteria": {
                    "资金因素": ["现金流状况", "融资能力", "资本结构"],
                    "市场因素": ["利率环境", "汇率波动", "市场流动性"],
                    "信用因素": ["对手方信用", "担保措施", "违约概率"]
                }
            },
            RiskCategory.COMPLIANCE: {
                "name": "合规风险",
                "description": "法律法规和监管合规风险",
                "typical_risks": [
                    "监管变化", "合规违规", "许可证到期", "税务问题", "法律诉讼"
                ],
                "assessment_criteria": {
                    "法规因素": ["法规变化频率", "理解程度", "执行难度"],
                    "监管因素": ["监管关注度", "处罚严重性", "合规成本"],
                    "内控因素": ["制度完善性", "执行有效性", "监督机制"]
                }
            },
            RiskCategory.REPUTATION: {
                "name": "声誉风险",
                "description": "品牌形象和市场声誉风险",
                "typical_risks": [
                    "负面舆情", "客户投诉", "产品质量问题", "企业社会责任", "危机处理"
                ],
                "assessment_criteria": {
                    "品牌因素": ["品牌价值", "市场认知", "客户满意度"],
                    "传播因素": ["媒体关注度", "传播渠道", "信息透明度"],
                    "响应因素": ["危机预案", "响应速度", "处理能力"]
                }
            }
        }
    
    def add_risk_item(self, risk_item: RiskItem) -> str:
        """
        添加风险项
        
        :param risk_item: 风险项
        :return: 风险ID
        """
        if not risk_item.risk_id:
            risk_item.risk_id = f"RISK_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(self.risk_items):03d}"
        
        # 验证风险项
        self._validate_risk_item(risk_item)
        
        # 计算风险等级
        risk_level = self._calculate_risk_level(risk_item.probability, risk_item.impact)
        
        # 存储风险项
        self.risk_items[risk_item.risk_id] = {
            'risk_item': risk_item,
            'risk_level': risk_level,
            'created_time': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat()
        }
        
        print(f"添加风险项: {risk_item.risk_name} (等级: {risk_level})")
        return risk_item.risk_id
    
    def update_risk_assessment(self, risk_id: str, probability: int = None, 
                             impact: int = None, assessment_rationale: str = None) -> bool:
        """
        更新风险评估
        
        :param risk_id: 风险ID
        :param probability: 新的概率评级
        :param impact: 新的影响评级
        :param assessment_rationale: 评估理由
        :return: 更新是否成功
        """
        if risk_id not in self.risk_items:
            print(f"风险项 {risk_id} 不存在")
            return False
        
        risk_data = self.risk_items[risk_id]
        risk_item = risk_data['risk_item']
        
        # 保存历史记录
        self.assessment_history.append({
            'risk_id': risk_id,
            'timestamp': datetime.now().isoformat(),
            'old_probability': risk_item.probability,
            'old_impact': risk_item.impact,
            'old_level': risk_data['risk_level'],
            'new_probability': probability or risk_item.probability,
            'new_impact': impact or risk_item.impact,
            'rationale': assessment_rationale or "无"
        })
        
        # 更新评估
        if probability is not None:
            risk_item.probability = probability
        if impact is not None:
            risk_item.impact = impact
        if assessment_rationale:
            risk_item.assessment_rationale = assessment_rationale
        
        risk_item.assessment_date = datetime.now().isoformat()
        
        # 重新计算风险等级
        new_risk_level = self._calculate_risk_level(risk_item.probability, risk_item.impact)
        risk_data['risk_level'] = new_risk_level
        risk_data['last_updated'] = datetime.now().isoformat()
        
        print(f"更新风险评估: {risk_item.risk_name} -> {new_risk_level}")
        return True
    
    def generate_risk_matrix(self, category_filter: RiskCategory = None) -> Dict[str, Any]:
        """
        生成风险矩阵
        
        :param category_filter: 风险类别过滤器
        :return: 风险矩阵数据
        """
        print("生成风险矩阵...")
        
        # 过滤风险项
        filtered_risks = {}
        for risk_id, risk_data in self.risk_items.items():
            risk_item = risk_data['risk_item']
            if category_filter is None or risk_item.category == category_filter:
                filtered_risks[risk_id] = risk_data
        
        # 创建矩阵
        matrix_data = {}
        for i in range(self.config.matrix_size[0]):  # 概率
            for j in range(self.config.matrix_size[1]):  # 影响
                probability = i + 1
                impact = j + 1
                matrix_data[f"{probability}_{impact}"] = []
        
        # 将风险项放入矩阵
        for risk_id, risk_data in filtered_risks.items():
            risk_item = risk_data['risk_item']
            key = f"{risk_item.probability}_{risk_item.impact}"
            
            matrix_data[key].append({
                'risk_id': risk_id,
                'risk_name': risk_item.risk_name,
                'category': risk_item.category.value,
                'risk_level': risk_data['risk_level'],
                'risk_owner': risk_item.risk_owner
            })
        
        # 统计信息
        risk_stats = self._calculate_risk_statistics(filtered_risks)
        
        matrix_result = {
            'matrix_config': {
                'size': self.config.matrix_size,
                'probability_labels': self.config.probability_labels,
                'impact_labels': self.config.impact_labels,
                'tolerance_matrix': self.config.risk_tolerance_matrix
            },
            'matrix_data': matrix_data,
            'statistics': risk_stats,
            'generation_time': datetime.now().isoformat(),
            'filtered_category': category_filter.value if category_filter else None,
            'total_risks': len(filtered_risks)
        }
        
        print(f"风险矩阵生成完成，包含 {len(filtered_risks)} 个风险项")
        return matrix_result
    
    def analyze_risk_concentration(self) -> Dict[str, Any]:
        """分析风险集中度"""
        print("分析风险集中度...")
        
        analysis = {
            'category_distribution': {},
            'level_distribution': {},
            'quadrant_analysis': {},
            'high_risk_areas': [],
            'recommendations': []
        }
        
        # 按类别分布
        for risk_id, risk_data in self.risk_items.items():
            risk_item = risk_data['risk_item']
            category = risk_item.category.value
            
            if category not in analysis['category_distribution']:
                analysis['category_distribution'][category] = 0
            analysis['category_distribution'][category] += 1
        
        # 按等级分布
        for risk_id, risk_data in self.risk_items.items():
            level = risk_data['risk_level']
            if level not in analysis['level_distribution']:
                analysis['level_distribution'][level] = 0
            analysis['level_distribution'][level] += 1
        
        # 象限分析
        analysis['quadrant_analysis'] = self._analyze_quadrants()
        
        # 识别高风险区域
        analysis['high_risk_areas'] = self._identify_high_risk_areas()
        
        # 生成建议
        analysis['recommendations'] = self._generate_risk_recommendations(analysis)
        
        return analysis
    
    def create_risk_heatmap_data(self) -> Dict[str, Any]:
        """创建风险热力图数据"""
        heatmap_data = {
            'matrix': [[0 for _ in range(self.config.matrix_size[1])] 
                      for _ in range(self.config.matrix_size[0])],
            'risk_counts': [[0 for _ in range(self.config.matrix_size[1])] 
                           for _ in range(self.config.matrix_size[0])],
            'labels': {
                'x_axis': self.config.impact_labels,
                'y_axis': self.config.probability_labels
            }
        }
        
        # 计算每个位置的风险强度
        for risk_id, risk_data in self.risk_items.items():
            risk_item = risk_data['risk_item']
            prob_index = risk_item.probability - 1
            impact_index = risk_item.impact - 1
            
            # 风险计数
            heatmap_data['risk_counts'][prob_index][impact_index] += 1
            
            # 风险强度（概率 × 影响）
            intensity = risk_item.probability * risk_item.impact
            heatmap_data['matrix'][prob_index][impact_index] += intensity
        
        # 标准化强度值
        max_intensity = max(max(row) for row in heatmap_data['matrix']) if heatmap_data['matrix'] else 1
        if max_intensity > 0:
            for i in range(len(heatmap_data['matrix'])):
                for j in range(len(heatmap_data['matrix'][i])):
                    heatmap_data['matrix'][i][j] /= max_intensity
        
        return heatmap_data
    
    def export_risk_register(self) -> Dict[str, Any]:
        """导出风险登记册"""
        risk_register = {
            'export_time': datetime.now().isoformat(),
            'total_risks': len(self.risk_items),
            'matrix_config': self.config.__dict__,
            'risks': []
        }
        
        for risk_id, risk_data in self.risk_items.items():
            risk_item = risk_data['risk_item']
            
            risk_entry = {
                'risk_id': risk_id,
                'risk_name': risk_item.risk_name,
                'category': risk_item.category.value,
                'description': risk_item.description,
                'probability': risk_item.probability,
                'probability_label': self.config.probability_labels[risk_item.probability - 1],
                'impact': risk_item.impact,
                'impact_label': self.config.impact_labels[risk_item.impact - 1],
                'risk_level': risk_data['risk_level'],
                'current_controls': risk_item.current_controls,
                'mitigation_measures': risk_item.mitigation_measures,
                'risk_owner': risk_item.risk_owner,
                'assessment_date': risk_item.assessment_date,
                'assessment_rationale': risk_item.assessment_rationale,
                'created_time': risk_data['created_time'],
                'last_updated': risk_data['last_updated']
            }
            
            risk_register['risks'].append(risk_entry)
        
        # 按风险等级排序
        level_order = {'极高': 5, '高': 4, '中': 3, '低': 2, '极低': 1}
        risk_register['risks'].sort(
            key=lambda x: level_order.get(x['risk_level'], 0), 
            reverse=True
        )
        
        return risk_register
    
    def _validate_risk_item(self, risk_item: RiskItem):
        """验证风险项的有效性"""
        if not (1 <= risk_item.probability <= 5):
            raise ValueError("概率评级必须在1-5之间")
        
        if not (1 <= risk_item.impact <= 5):
            raise ValueError("影响评级必须在1-5之间")
        
        if not risk_item.risk_name.strip():
            raise ValueError("风险名称不能为空")
        
        if not risk_item.assessment_rationale.strip():
            raise ValueError("评估理由不能为空")
    
    def _calculate_risk_level(self, probability: int, impact: int) -> str:
        """计算风险等级"""
        return self.config.risk_tolerance_matrix[probability - 1][impact - 1]
    
    def _calculate_risk_statistics(self, risks: Dict[str, Any]) -> Dict[str, Any]:
        """计算风险统计信息"""
        stats = {
            'total_count': len(risks),
            'by_category': {},
            'by_level': {},
            'average_probability': 0,
            'average_impact': 0,
            'high_risk_count': 0
        }
        
        if not risks:
            return stats
        
        total_prob = 0
        total_impact = 0
        
        for risk_id, risk_data in risks.items():
            risk_item = risk_data['risk_item']
            category = risk_item.category.value
            level = risk_data['risk_level']
            
            # 按类别统计
            if category not in stats['by_category']:
                stats['by_category'][category] = 0
            stats['by_category'][category] += 1
            
            # 按等级统计
            if level not in stats['by_level']:
                stats['by_level'][level] = 0
            stats['by_level'][level] += 1
            
            # 累计值
            total_prob += risk_item.probability
            total_impact += risk_item.impact
            
            # 高风险计数
            if level in ['高', '极高']:
                stats['high_risk_count'] += 1
        
        # 平均值
        stats['average_probability'] = round(total_prob / len(risks), 2)
        stats['average_impact'] = round(total_impact / len(risks), 2)
        
        return stats
    
    def _analyze_quadrants(self) -> Dict[str, List[str]]:
        """分析风险象限"""
        quadrants = {
            'high_prob_high_impact': [],    # 高概率高影响
            'high_prob_low_impact': [],     # 高概率低影响
            'low_prob_high_impact': [],     # 低概率高影响
            'low_prob_low_impact': []       # 低概率低影响
        }
        
        for risk_id, risk_data in self.risk_items.items():
            risk_item = risk_data['risk_item']
            
            high_prob = risk_item.probability >= 4
            high_impact = risk_item.impact >= 4
            
            if high_prob and high_impact:
                quadrants['high_prob_high_impact'].append(risk_item.risk_name)
            elif high_prob and not high_impact:
                quadrants['high_prob_low_impact'].append(risk_item.risk_name)
            elif not high_prob and high_impact:
                quadrants['low_prob_high_impact'].append(risk_item.risk_name)
            else:
                quadrants['low_prob_low_impact'].append(risk_item.risk_name)
        
        return quadrants
    
    def _identify_high_risk_areas(self) -> List[Dict[str, Any]]:
        """识别高风险区域"""
        high_risk_areas = []
        
        # 统计每个类别的高风险项目数量
        category_high_risks = {}
        for risk_id, risk_data in self.risk_items.items():
            risk_item = risk_data['risk_item']
            level = risk_data['risk_level']
            
            if level in ['高', '极高']:
                category = risk_item.category.value
                if category not in category_high_risks:
                    category_high_risks[category] = []
                category_high_risks[category].append(risk_item.risk_name)
        
        # 识别风险集中的类别
        for category, risks in category_high_risks.items():
            if len(risks) >= 2:  # 如果某类别有2个以上高风险项
                high_risk_areas.append({
                    'area': category,
                    'risk_count': len(risks),
                    'risks': risks,
                    'recommendation': f"{category}领域风险集中，需要重点关注"
                })
        
        return high_risk_areas
    
    def _generate_risk_recommendations(self, analysis: Dict[str, Any]) -> List[str]:
        """生成风险管理建议"""
        recommendations = []
        
        # 基于风险等级分布的建议
        high_risk_count = analysis['level_distribution'].get('高', 0) + analysis['level_distribution'].get('极高', 0)
        total_risks = sum(analysis['level_distribution'].values())
        
        if total_risks > 0:
            high_risk_ratio = high_risk_count / total_risks
            
            if high_risk_ratio > 0.3:
                recommendations.append("高风险项目占比过高，建议加强风险缓释措施")
            elif high_risk_ratio > 0.2:
                recommendations.append("需要关注高风险项目的管控")
        
        # 基于象限分析的建议
        quadrants = analysis['quadrant_analysis']
        if quadrants['high_prob_high_impact']:
            recommendations.append("优先处理高概率高影响的风险项目")
        
        if quadrants['low_prob_high_impact']:
            recommendations.append("为低概率高影响风险建立应急预案")
        
        # 基于类别集中度的建议
        if analysis['high_risk_areas']:
            for area in analysis['high_risk_areas']:
                recommendations.append(f"加强{area['area']}领域的风险管控")
        
        return recommendations

# 示例用法
if __name__ == '__main__':
    print("=== 定性风险矩阵工具演示 ===")
    
    # 创建风险矩阵
    risk_matrix = QualitativeRiskMatrix()
    
    # 添加示例风险项
    sample_risks = [
        RiskItem(
            risk_id="",
            risk_name="关键人员流失",
            category=RiskCategory.OPERATIONAL,
            description="核心技术人员离职导致项目延期",
            probability=3,
            impact=4,
            current_controls=["人才激励政策", "知识共享机制"],
            risk_owner="HR部门",
            assessment_date=datetime.now().isoformat(),
            assessment_rationale="当前市场人才竞争激烈，关键岗位人员流失风险较高",
            mitigation_measures=["完善薪酬体系", "建立人才梯队", "加强团队建设"]
        ),
        RiskItem(
            risk_id="",
            risk_name="监管政策变化",
            category=RiskCategory.COMPLIANCE,
            description="新的监管政策可能影响业务开展",
            probability=2,
            impact=5,
            current_controls=["政策跟踪机制", "合规培训"],
            risk_owner="合规部门",
            assessment_date=datetime.now().isoformat(),
            assessment_rationale="监管环境趋严，需密切关注政策变化",
            mitigation_measures=["建立政策预警机制", "加强监管沟通", "完善合规体系"]
        ),
        RiskItem(
            risk_id="",
            risk_name="资金流动性不足",
            category=RiskCategory.FINANCIAL,
            description="短期资金周转困难",
            probability=2,
            impact=4,
            current_controls=["现金流预测", "银行授信额度"],
            risk_owner="财务部门", 
            assessment_date=datetime.now().isoformat(),
            assessment_rationale="项目投入较大，需要充足的资金支持",
            mitigation_measures=["多元化融资渠道", "优化资金配置", "建立应急资金"]
        ),
        RiskItem(
            risk_id="",
            risk_name="技术系统故障",
            category=RiskCategory.TECHNOLOGY,
            description="核心系统宕机影响业务连续性",
            probability=1,
            impact=5,
            current_controls=["备份系统", "运维监控"],
            risk_owner="技术部门",
            assessment_date=datetime.now().isoformat(),
            assessment_rationale="虽然概率较低，但一旦发生影响巨大",
            mitigation_measures=["提升系统稳定性", "完善灾备方案", "加强预防性维护"]
        )
    ]
    
    # 添加风险项
    risk_ids = []
    for risk in sample_risks:
        risk_id = risk_matrix.add_risk_item(risk)
        risk_ids.append(risk_id)
    
    # 生成风险矩阵
    print(f"\n=== 生成风险矩阵 ===")
    matrix = risk_matrix.generate_risk_matrix()
    
    print(f"矩阵规模: {matrix['matrix_config']['size']}")
    print(f"总风险数: {matrix['total_risks']}")
    print("风险等级分布:")
    for level, count in matrix['statistics']['by_level'].items():
        print(f"  {level}: {count}个")
    
    # 风险集中度分析
    print(f"\n=== 风险集中度分析 ===")
    concentration = risk_matrix.analyze_risk_concentration()
    
    print("风险类别分布:")
    for category, count in concentration['category_distribution'].items():
        print(f"  {category}: {count}个")
    
    print("\n象限分析:")
    quadrants = concentration['quadrant_analysis']
    if quadrants['high_prob_high_impact']:
        print(f"  高概率高影响: {', '.join(quadrants['high_prob_high_impact'])}")
    if quadrants['low_prob_high_impact']:
        print(f"  低概率高影响: {', '.join(quadrants['low_prob_high_impact'])}")
    
    print("\n管理建议:")
    for i, rec in enumerate(concentration['recommendations'], 1):
        print(f"  {i}. {rec}")
    
    # 热力图数据
    print(f"\n=== 风险热力图数据 ===")
    heatmap = risk_matrix.create_risk_heatmap_data()
    
    print("风险强度矩阵:")
    for i, row in enumerate(heatmap['matrix']):
        print(f"  {heatmap['labels']['y_axis'][i]}: {[f'{x:.2f}' for x in row]}")
    
    # 导出风险登记册
    print(f"\n=== 导出风险登记册 ===")
    register = risk_matrix.export_risk_register()
    
    print(f"导出时间: {register['export_time']}")
    print(f"总风险数: {register['total_risks']}")
    print("前3个高优先级风险:")
    for i, risk in enumerate(register['risks'][:3], 1):
        print(f"  {i}. {risk['risk_name']} ({risk['risk_level']})")
