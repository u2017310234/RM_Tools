# filepath: /workspaces/RM_Tools/frm_tools_granular/README.md
# FRM Tools Granular - 细粒度风险管理工具集

这是一套基于FRM（Financial Risk Manager）大纲设计的细粒度风险管理工具集。每个工具都是一个独立的Python模块，实现风险管理流程中的最小可执行单元。

## 📚 目录结构

### 1. 合规管理 (Compliance Management)
- `get_regulation_definition.py` - 获取法规定义和要求
- `check_gdpr_specific_compliance.py` - GDPR合规性检查
- `check_sox_specific_compliance.py` - SOX法案合规性检查
- `determine_overall_compliance_status.py` - 确定整体合规状态

### 2. 风险识别 (Risk Identification)
- `identify_risks_from_checklist.py` - 从预定义清单识别风险
- `extract_risks_from_document.py` - 从文档文本中提取风险关键词
- `identify_risk_drivers.py` - 识别风险驱动因素

### 3. 风险评估 (Risk Assessment)
- `calculate_risk_score.py` - 计算风险分数（可能性×影响）
- `map_score_to_risk_level.py` - 将数值分数映射到定性风险等级

### 4. 市场风险度量 (Market Risk Measurement)
- `calculate_var_historical.py` - 使用历史模拟法计算VaR
- `calculate_expected_shortfall.py` - 计算预期损失（ES/CVaR）
- `calculate_beta_coefficient.py` - 计算资产Beta系数
- `calculate_sharpe_ratio.py` - 计算夏普比率
- `calculate_portfolio_volatility.py` - 计算投资组合波动率

### 5. 信用风险 (Credit Risk)
- `calculate_credit_risk_exposure.py` - 计算信用风险敞口和预期损失

### 6. 压力测试 (Stress Testing)
- `perform_stress_test_portfolio.py` - 对投资组合执行压力测试情景

## 🚀 快速开始

### 安装依赖
```bash
pip install numpy
```

### 运行示例
每个工具文件都包含完整的示例代码，可以直接运行：

```bash
# VaR计算示例
python calculate_var_historical.py

# 压力测试示例
python perform_stress_test_portfolio.py

# 夏普比率计算示例
python calculate_sharpe_ratio.py
```

### 在代码中使用
```python
# 导入工具
from calculate_var_historical import calculate_var_historical_simulation
from calculate_sharpe_ratio import calculate_sharpe_ratio

# 使用工具
returns = [0.01, -0.02, 0.015, -0.01, 0.02, ...]
var_95 = calculate_var_historical_simulation(returns, 0.95, 1)
sharpe = calculate_sharpe_ratio(returns, risk_free_rate=0.02)

print(f"95% VaR: {var_95:.4f}")
print(f"Sharpe Ratio: {sharpe['annualized_sharpe_ratio']:.4f}")
```

## 📊 工具功能详解

### VaR计算 (Value at Risk)
- **文件**: `calculate_var_historical.py`
- **功能**: 使用历史模拟法计算VaR
- **输入**: 历史收益率、置信水平、持有期
- **输出**: VaR值（表示潜在最大损失）

### 预期损失 (Expected Shortfall)
- **文件**: `calculate_expected_shortfall.py`
- **功能**: 计算CVaR，即VaR尾部的平均损失
- **优势**: 比VaR更能反映极端情况下的风险

### Beta系数
- **文件**: `calculate_beta_coefficient.py`
- **功能**: 计算资产相对于市场的系统性风险
- **输出**: Beta、Alpha、R²、相关系数

### 夏普比率
- **文件**: `calculate_sharpe_ratio.py`
- **功能**: 衡量风险调整后的收益
- **输出**: 夏普比率、年化收益、年化波动率

### 投资组合波动率
- **文件**: `calculate_portfolio_volatility.py`
- **功能**: 考虑资产相关性计算组合风险
- **输出**: 组合波动率、相关矩阵、分散化效益

### 信用风险敞口
- **文件**: `calculate_credit_risk_exposure.py`
- **功能**: 计算预期损失 EL = PD × LGD × EAD
- **输出**: 预期损失、非预期损失、最坏情况损失

### 压力测试
- **文件**: `perform_stress_test_portfolio.py`
- **功能**: 模拟极端市场情景对组合的影响
- **场景**: 市场崩盘、利率冲击、行业危机等

## 🔧 设计原则

1. **单一职责**: 每个工具只做一件事，做好一件事
2. **独立运行**: 每个文件都可以独立执行和测试
3. **清晰文档**: 详细的函数文档字符串和参数说明
4. **错误处理**: 完善的输入验证和错误提示
5. **实用示例**: 每个文件都包含多个使用示例
6. **可扩展性**: 支持自定义参数和数据源

## 📈 使用场景

### 风险管理团队
- 日常风险指标计算
- 监管报告准备
- 风险限额监控

### 投资组合经理
- 投资组合风险评估
- 资产配置优化
- 业绩归因分析

### 合规部门
- 法规遵从性检查
- 合规报告生成
- 风险控制评估

### 量化分析师
- 风险模型开发
- 回测分析
- 因子研究

## 🎯 FRM大纲对应关系

| FRM主题 | 对应工具 |
|--------|---------|
| Foundations of Risk Management | 风险识别、风险评估工具 |
| Quantitative Analysis | VaR、ES、Beta、Sharpe等量化工具 |
| Financial Markets and Products | 投资组合分析工具 |
| Valuation and Risk Models | 风险度量和模型工具 |
| Market Risk | VaR、ES、压力测试 |
| Credit Risk | 信用风险敞口计算 |
| Operational Risk | 风险识别、合规检查 |
| Risk Management and Investment | 投资组合风险工具 |

## 🔍 示例工作流

### 完整的风险评估流程
```python
# 1. 风险识别
from identify_risks_from_checklist import identify_from_checklist
risks = identify_from_checklist("Finance")

# 2. 风险评估
from calculate_risk_score import calculate_risk_score
risk_score = calculate_risk_score(likelihood=4, impact=5)

# 3. 风险等级映射
from map_score_to_risk_level import map_score_to_level
risk_level = map_score_to_level(risk_score)

# 4. 市场风险度量
from calculate_var_historical import calculate_var_historical_simulation
var = calculate_var_historical_simulation(returns, 0.95)

# 5. 压力测试
from perform_stress_test_portfolio import apply_stress_scenario_to_portfolio
scenario = {"scenario_name": "Market Crash", "shocks": {"market_return": -0.20}}
total_pnl, _ = apply_stress_scenario_to_portfolio(portfolio, scenario)
```

## 📝 注意事项

1. **数据质量**: 所有工具的准确性依赖于输入数据的质量
2. **模型假设**: 某些工具使用简化假设（如VaR的平方根法则）
3. **实际应用**: 生产环境中应该使用更复杂的模型和更多的验证
4. **监管要求**: 确保工具的使用符合相关监管要求

## 🤝 贡献指南

欢迎贡献新的工具或改进现有工具！请确保：
- 遵循现有的代码风格和文档格式
- 包含完整的示例和测试用例
- 添加详细的函数文档字符串
- 更新README.md

## 📄 许可证

遵循项目根目录的Apache 2.0许可证。

## 📧 联系方式

如有问题或建议，请通过GitHub Issues联系。

---

**版本**: 1.0  
**最后更新**: 2025-10-01  
**Python版本**: 3.9+
