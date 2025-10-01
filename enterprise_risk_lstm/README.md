# 企业风险预测系统 (LSTM-Based Enterprise Risk Prediction System)

## 项目概述

本系统基于LSTM模型，利用企业历史财务数据、行为数据及交易记录，预测企业未来短期风险，提供早期预警功能，并识别关键风险特征，为决策提供参考。

## 主要功能

1. **数据收集与清洗** - 多源数据接入、自动清洗、归一化处理
2. **时序特征构建** - 滑动窗口生成训练样本
3. **LSTM模型训练与预测** - 深度学习风险预测模型
4. **风险评分及分类输出** - 输出风险概率和等级
5. **特征贡献分析** - 可解释性分析
6. **可视化展示** - 风险趋势图、特征贡献图
7. **LLM辅助决策** - 智能生成风险分析报告和建议

## 系统架构

```
enterprise_risk_lstm/
├── data/                    # 数据模块
│   ├── data_collector.py   # 数据收集
│   ├── data_processor.py   # 数据处理
│   └── sample_generator.py # 样本生成
├── models/                  # 模型模块
│   ├── lstm_model.py       # LSTM模型
│   ├── feature_extractor.py # 特征提取
│   └── explainer.py        # 可解释性分析
├── prediction/              # 预测模块
│   ├── risk_predictor.py   # 风险预测器
│   └── risk_evaluator.py   # 风险评估
├── visualization/           # 可视化模块
│   ├── risk_dashboard.py   # 风险仪表板
│   └── charts.py          # 图表生成
├── llm_integration/         # LLM集成模块
│   ├── report_generator.py # 报告生成
│   └── decision_advisor.py # 决策建议
├── config/                  # 配置文件
│   └── model_config.json   # 模型配置
├── demo.py                 # 演示程序
└── requirements.txt        # 依赖包
```

## 快速开始

1. 安装依赖：
```bash
pip install -r requirements.txt
```

2. 运行演示：
```bash
python demo.py
```

3. 查看可视化结果：
浏览器打开生成的HTML文件查看风险分析仪表板

## 模型特性

- **LSTM架构**: 1-3层LSTM网络，支持序列建模
- **多模式预测**: 支持二分类和回归两种预测模式
- **可解释性**: 提供特征贡献度分析
- **批量处理**: 支持多企业并行预测
- **早期预警**: 1-3个季度的风险预测
