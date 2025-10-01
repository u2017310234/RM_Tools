# 供应链风险分析模块
# Supply Chain Risk Analysis Module

## 📋 模块概述

供应链风险分析模块是企业关系图谱系统的重要组成部分，专门用于分析和管控企业供应链中的各种风险。该模块结合了图神经网络（GNN）和大语言模型（LLM）技术，提供全面的供应链风险评估、预警和优化建议。

## 🎯 核心功能

### 1. 供应商集中度风险分析
- **HHI指数计算** - 使用赫芬达尔-赫希曼指数评估供应商集中度
- **集中度风险评级** - 自动识别高、中、低风险等级
- **单一供应源识别** - 发现过度依赖单一供应商的风险点
- **多元化建议** - 提供供应商多元化策略

### 2. 供应链韧性评估
- **多维度韧性评分** - 冗余性、多样性、适应性、鲁棒性四个维度
- **薄弱环节识别** - 自动发现供应链中的脆弱点
- **韧性改进建议** - 基于AI的供应链优化方案
- **韧性监控** - 实时跟踪供应链韧性变化

### 3. 关键供应商识别
- **临界性评估模型** - 多因素供应商重要性评估
- **风险传染分析** - 评估供应商风险对整体的影响
- **分层管理策略** - 基于临界性的供应商分类管理
- **监控优先级** - 智能排序风险监控重点

### 4. 供应链中断情景模拟
- **多种中断场景** - 自然灾害、地缘政治、供应商财务等
- **级联效应建模** - 预测中断的连锁反应
- **恢复时间预测** - 基于历史数据的恢复周期估算
- **应急预案评估** - 评估现有应急措施的有效性

### 5. 供应链可视性分析
- **多层级可视性** - 一、二、三级供应商可视性评估
- **盲点识别** - 发现供应链中的监控盲区
- **透明度提升** - 供应链透明度改进路径规划
- **追溯能力评估** - 产品溯源能力分析

### 6. 碳足迹分析
- **全链条碳排放** - 供应链各环节碳足迹计算
- **运输排放优化** - 物流运输方式碳排放分析
- **减排建议** - 基于数据的碳减排策略
- **绿色供应链** - 可持续供应链转型指导

## 🛠️ 技术架构

### 数据模型层 (`supply_chain_entities.py`)
- **供应商节点模型** - 多维度供应商信息建模
- **产品节点模型** - 产品特性和风险属性
- **物流关系模型** - 运输网络和碳排放建模
- **风险事件模型** - 供应链风险事件结构化存储

### 分析算法层 (`supply_chain_analyzer.py`)
- **集中度风险算法** - HHI指数和集中度风险评估
- **韧性评估算法** - 多维度韧性评分模型
- **关键性识别算法** - 供应商临界性评估模型
- **情景模拟算法** - 蒙特卡洛模拟和影响预测
- **可视性分析算法** - 供应链透明度评估
- **碳足迹计算算法** - 生命周期评估(LCA)方法

### 可视化界面 (`supply_chain_visualization.html`)
- **交互式网络图谱** - D3.js力导向图展示供应链网络
- **实时指标监控** - 关键供应链指标仪表板
- **情景模拟界面** - 可视化中断模拟和影响分析
- **分析报告展示** - 多维度分析结果可视化

### 演示程序 (`supply_chain_demo.py`)
- **完整功能演示** - 涵盖所有核心分析功能
- **真实数据模拟** - 基于实际业务场景的数据生成
- **交互式体验** - 逐步展示分析过程和结果
- **报告生成** - 自动生成供应链风险评估报告

## 🚀 快速开始

### 1. 环境准备
```bash
# 安装依赖
pip install -r ../requirements.txt

# 安装额外的供应链分析依赖
pip install numpy pandas scikit-learn networkx
```

### 2. 运行演示
```bash
# 进入供应链模块目录
cd enterprise_risk_graph/supply_chain

# 运行完整演示
python supply_chain_demo.py

# 或者直接运行分析器
python -c "from supply_chain_analyzer import SupplyChainRiskAnalyzer; print('供应链分析器加载成功')"
```

### 3. 访问可视化界面
```bash
# 在浏览器中打开
open supply_chain_visualization.html

# 或者使用本地服务器
python -m http.server 8080
# 然后访问 http://localhost:8080/supply_chain_visualization.html
```

## 📊 使用示例

### 集中度风险分析
```python
from supply_chain_analyzer import SupplyChainRiskAnalyzer
from graph_construction.graph_store import SQLiteGraphStore

# 初始化分析器
graph_store = SQLiteGraphStore("supply_chain.db")
analyzer = SupplyChainRiskAnalyzer(graph_store)

# 分析供应商集中度风险
enterprise_id = "enterprise_001"
concentration_analysis = analyzer.analyze_supplier_concentration_risk(enterprise_id)

print(f"HHI指数: {concentration_analysis['hhi_index']}")
print(f"风险等级: {concentration_analysis['concentration_risk_level']}")
```

### 韧性评估
```python
# 供应链韧性评估
resilience_analysis = analyzer.analyze_supply_chain_resilience(enterprise_id)

metrics = resilience_analysis['metrics']
print(f"综合韧性评分: {metrics['overall_resilience']:.1f}")
print(f"冗余性: {metrics['redundancy_score']:.1f}")
print(f"多样性: {metrics['diversity_score']:.1f}")
```

### 情景模拟
```python
from supply_chain_entities import SupplyChainScenario, SupplyChainRiskType, RiskLevel

# 创建中断情景
scenario = SupplyChainScenario(
    scenario_id="disaster_001",
    scenario_name="华东地区台风影响",
    scenario_description="台风导致华东地区供应商停产",
    affected_suppliers=["supplier_001", "supplier_002"],
    disruption_type=SupplyChainRiskType.NATURAL_DISASTER,
    disruption_duration_days=7,
    disruption_severity=RiskLevel.HIGH
)

# 运行模拟
results = analyzer.simulate_supply_disruption(scenario)
print(f"预计恢复天数: {results['recovery_timeline']['estimated_recovery_days']}")
```

## 📈 关键指标说明

### 集中度风险指标
- **HHI指数** - 0-10000，越高表示集中度越高
  - <1500: 低集中度
  - 1500-2500: 中等集中度  
  - >2500: 高集中度
- **前5大供应商集中度** - 前5大供应商占总采购量的百分比
- **单一供应源数量** - 没有备选方案的关键供应项数量

### 韧性评估指标
- **冗余性评分** - 备用供应商和替代方案的充足程度
- **多样性评分** - 供应商地理和行业分布的多样化程度
- **适应性评分** - 供应链对变化的响应和调整能力
- **鲁棒性评分** - 供应商的财务稳定性和抗风险能力

### 临界性评估指标
- **供应量占比** - 该供应商在总采购中的比重
- **替代难度** - 寻找替代供应商的困难程度
- **质量影响** - 供应商质量对产品的影响程度
- **交货时间** - 供应商的交货周期和可靠性

## 🎨 可视化功能

### 供应链网络图谱
- **多层级展示** - 清晰展示一、二、三级供应商关系
- **风险着色** - 根据风险等级用不同颜色标识节点
- **交互操作** - 支持缩放、拖拽、筛选等交互功能
- **实时更新** - 数据变化时自动更新图谱显示

### 风险指标仪表板
- **实时监控** - 关键风险指标的实时监控面板
- **趋势分析** - 风险指标的历史趋势图表
- **预警提醒** - 风险阈值突破时的自动预警
- **对比分析** - 不同时期或不同维度的对比分析

### 情景模拟界面
- **参数设置** - 灵活的中断情景参数配置
- **影响预测** - 可视化展示中断的影响范围和程度
- **时间线展示** - 清晰的恢复时间线和关键节点
- **对策评估** - 不同应对策略的效果对比

## 🔧 配置说明

### 风险权重配置
```python
risk_weights = {
    'financial': 0.25,        # 财务风险权重
    'operational': 0.25,      # 运营风险权重
    'geographic': 0.20,       # 地理风险权重
    'concentration': 0.15,    # 集中度风险权重
    'quality': 0.15          # 质量风险权重
}
```

### 韧性评估权重
```python
resilience_weights = {
    'redundancy': 0.3,        # 冗余性权重
    'diversity': 0.25,        # 多样性权重
    'adaptability': 0.25,     # 适应性权重
    'robustness': 0.2        # 鲁棒性权重
}
```

### 风险阈值设置
```python
risk_thresholds = {
    'hhi_high': 2500,         # HHI高风险阈值
    'hhi_medium': 1500,       # HHI中风险阈值
    'concentration_high': 75, # 集中度高风险阈值(%)
    'concentration_medium': 60, # 集中度中风险阈值(%)
    'criticality_high': 0.7,  # 临界性高风险阈值
    'criticality_medium': 0.5 # 临界性中风险阈值
}
```

## 🌐 应用场景

### 制造业
- **零部件供应管理** - 汽车、电子产品制造业的零部件供应链风险管控
- **原材料采购优化** - 钢铁、化工等原材料采购风险评估
- **生产计划协调** - 基于供应链风险的生产计划调整

### 零售业
- **商品采购管理** - 零售商品供应链的风险识别和管控
- **库存优化** - 基于供应风险的安全库存策略
- **供应商评估** - 零售供应商的综合风险评估

### 医药行业
- **药品供应保障** - 关键药品供应链的连续性保障
- **合规风险管控** - 医药供应链的法规合规风险管理
- **质量追溯** - 药品质量问题的供应链追溯分析

### 能源行业
- **设备供应管理** - 能源设备供应链的风险评估
- **项目风险控制** - 大型能源项目的供应链风险管控
- **可持续发展** - 绿色能源供应链的碳足迹管理

## 🚨 风险预警体系

### 实时监控指标
- **供应商财务健康度** - 监控供应商财务状况变化
- **交货及时率** - 跟踪供应商交货表现
- **质量合格率** - 监控产品质量指标波动
- **市场价格波动** - 关注原材料价格异常变化

### 预警触发条件
- **集中度超标** - HHI指数或集中度超过设定阈值
- **供应商异常** - 关键供应商出现财务或运营问题
- **外部事件影响** - 自然灾害、政策变化等外部冲击
- **质量问题频发** - 质量指标连续下降或波动异常

### 预警响应机制
- **分级预警** - 根据风险程度分为红、橙、黄三级预警
- **自动通知** - 预警触发时自动通知相关责任人
- **应急启动** - 高级别预警自动启动应急响应流程
- **跟踪反馈** - 预警处理过程的跟踪和反馈机制

## 📚 扩展开发

### 自定义风险模型
```python
class CustomRiskModel:
    def __init__(self):
        self.risk_factors = []
    
    def add_risk_factor(self, factor_name, weight, calculation_method):
        """添加自定义风险因子"""
        pass
    
    def calculate_risk_score(self, entity_data):
        """计算自定义风险评分"""
        pass
```

### 集成外部数据源
```python
class ExternalDataConnector:
    def connect_to_api(self, api_endpoint, credentials):
        """连接外部API数据源"""
        pass
    
    def sync_supplier_data(self):
        """同步供应商数据"""
        pass
    
    def sync_market_data(self):
        """同步市场数据"""
        pass
```

### 自定义分析算法
```python
class CustomAnalyzer:
    def __init__(self, base_analyzer):
        self.base_analyzer = base_analyzer
    
    def custom_analysis_method(self, parameters):
        """自定义分析方法"""
        pass
    
    def integrate_analysis_results(self, results):
        """整合分析结果"""
        pass
```

## 🤝 贡献指南

欢迎对供应链风险分析模块进行贡献！请遵循以下步骤：

1. **Fork项目** - 创建项目的分支
2. **创建功能分支** - 基于main分支创建新功能分支
3. **编写代码** - 添加新功能或修复问题
4. **编写测试** - 确保新代码有充分的测试覆盖
5. **提交PR** - 创建Pull Request描述你的更改

### 代码规范
- 遵循PEP 8 Python代码规范
- 添加适当的文档字符串和注释
- 确保代码具有良好的可读性和可维护性
- 编写单元测试和集成测试

### 测试要求
```bash
# 运行单元测试
python -m pytest tests/

# 运行代码质量检查
flake8 supply_chain/
pylint supply_chain/

# 运行测试覆盖率检查
coverage run -m pytest tests/
coverage report
```

## 📞 支持与反馈

如有问题或建议，请通过以下方式联系：

- **GitHub Issues** - 提交bug报告或功能请求
- **文档问题** - 改进文档内容和结构
- **技术交流** - 分享使用经验和最佳实践

---

**版本信息**
- 当前版本: 1.0.0
- 最后更新: 2025-09-20
- 维护状态: 积极维护

**许可证**
本模块遵循MIT许可证，详见LICENSE文件。
