"""
基于大语言模型的趋势预测模块
LLM-based Trend Prediction Module
"""

import json
import logging
import asyncio
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
import openai
from openai import AsyncOpenAI

@dataclass
class TrendPrediction:
    """趋势预测结果"""
    entity: str
    prediction_horizon: int  # 预测天数
    risk_trend: str  # "上升", "稳定", "下降"
    confidence_score: float  # 0-1 置信度
    predicted_risk_scores: List[float]  # 未来N天的风险评分预测
    key_factors: List[str]  # 影响因素
    reasoning: str  # 预测理由
    potential_events: List[str]  # 可能发生的事件
    recommendation: str  # 建议
    prediction_time: datetime

@dataclass
class HistoricalData:
    """历史数据结构"""
    dates: List[str]
    risk_scores: List[float]
    sentiment_scores: List[float]
    article_counts: List[int]
    key_events: List[Dict[str, Any]]
    entities_mentioned: List[str]

class LLMTrendPredictor:
    """基于大语言模型的趋势预测器"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.logger = logging.getLogger(__name__)
        self.config = config or self._get_default_config()
        
        # 初始化OpenAI客户端
        self.client = AsyncOpenAI(
            api_key=self.config.get("openai_api_key", ""),
            base_url=self.config.get("base_url")
        )
        
        # 历史数据缓存
        self.historical_cache = {}
        
        # 预测缓存 (避免重复预测)
        self.prediction_cache = {}
        self.cache_ttl = self.config.get("cache_ttl_minutes", 30)
        
    def _get_default_config(self) -> Dict[str, Any]:
        """默认配置"""
        return {
            "model": "gpt-4",
            "max_tokens": 2000,
            "temperature": 0.3,
            "prediction_days": 7,
            "min_historical_days": 14,
            "cache_ttl_minutes": 30,
            "openai_api_key": "",
            "base_url": None,
            "timeout": 60
        }
    
    async def predict_trend(self, 
                          entity: str, 
                          historical_data: HistoricalData,
                          prediction_days: int = 7) -> TrendPrediction:
        """
        基于大模型预测趋势
        
        Args:
            entity: 预测实体 (公司名、行业等)
            historical_data: 历史数据
            prediction_days: 预测天数
            
        Returns:
            TrendPrediction: 预测结果
        """
        # 检查缓存
        cache_key = f"{entity}_{prediction_days}_{len(historical_data.dates)}"
        if self._is_cache_valid(cache_key):
            return self.prediction_cache[cache_key]["result"]
        
        try:
            # 构建预测提示词
            prompt = self._build_prediction_prompt(entity, historical_data, prediction_days)
            
            # 调用大模型
            response = await self._call_llm(prompt)
            
            # 解析响应
            prediction = self._parse_llm_response(response, entity, prediction_days)
            
            # 缓存结果
            self._cache_prediction(cache_key, prediction)
            
            self.logger.info(f"完成 {entity} 的 {prediction_days} 天趋势预测")
            return prediction
            
        except Exception as e:
            self.logger.error(f"趋势预测失败 {entity}: {e}")
            return self._create_fallback_prediction(entity, historical_data, prediction_days)
    
    def _build_prediction_prompt(self, 
                               entity: str, 
                               historical_data: HistoricalData,
                               prediction_days: int) -> str:
        """构建预测提示词"""
        
        # 分析历史趋势
        trend_analysis = self._analyze_historical_trend(historical_data)
        
        # 构建关键事件描述
        recent_events = self._format_recent_events(historical_data.key_events[-5:])
        
        prompt = f"""
你是一位资深的金融风险分析师和趋势预测专家。请基于以下历史数据，对"{entity}"未来{prediction_days}天的风险趋势进行专业预测。

## 历史数据分析

### 风险评分趋势 (最近{len(historical_data.dates)}天)
日期: {', '.join(historical_data.dates[-14:])}
风险评分: {', '.join([str(round(score, 2)) for score in historical_data.risk_scores[-14:]])}

### 情感评分趋势
情感评分: {', '.join([str(round(score, 2)) for score in historical_data.sentiment_scores[-14:]])}

### 文章数量趋势  
文章数量: {', '.join([str(count) for count in historical_data.article_counts[-14:]])}

### 趋势特征
{trend_analysis}

### 最近重要事件
{recent_events}

### 相关实体
关联实体: {', '.join(historical_data.entities_mentioned[-10:])}

## 预测任务

请基于以上数据，进行专业的趋势预测分析，并严格按照以下JSON格式返回结果：

```json
{{
    "risk_trend": "上升/稳定/下降",
    "confidence_score": 0.85,
    "predicted_risk_scores": [0.45, 0.52, 0.48, 0.55, 0.51, 0.49, 0.46],
    "key_factors": [
        "历史数据显示的周期性波动",
        "近期负面事件的潜在影响",
        "行业整体环境变化"
    ],
    "reasoning": "基于历史数据分析，该实体在过去两周呈现出...",
    "potential_events": [
        "可能的财务数据发布影响",
        "监管政策变化的潜在冲击"
    ],
    "recommendation": "建议密切关注...，同时准备应对措施包括..."
}}
```

## 分析要求

1. **数据趋势分析**: 识别历史数据中的周期性、季节性和异常模式
2. **事件关联分析**: 分析重要事件对风险的影响模式
3. **多因子综合**: 结合风险评分、情感变化、关注度等多个维度
4. **前瞻性判断**: 基于当前趋势和潜在催化因素预测未来变化
5. **置信度评估**: 根据数据质量和模式清晰度给出合理的置信度
6. **风险提示**: 识别可能影响预测准确性的不确定因素

请确保预测结果具有可操作性，为风险管理决策提供有价值的指导。
"""
        
        return prompt
    
    def _analyze_historical_trend(self, historical_data: HistoricalData) -> str:
        """分析历史趋势特征"""
        if len(historical_data.risk_scores) < 3:
            return "数据量不足，无法进行趋势分析"
        
        scores = historical_data.risk_scores
        recent_scores = scores[-7:]  # 最近7天
        
        # 计算趋势指标
        trend_slope = np.polyfit(range(len(recent_scores)), recent_scores, 1)[0]
        volatility = np.std(recent_scores)
        current_level = recent_scores[-1]
        avg_level = np.mean(scores)
        
        # 趋势描述
        trend_desc = []
        
        if trend_slope > 0.01:
            trend_desc.append("近期呈上升趋势")
        elif trend_slope < -0.01:
            trend_desc.append("近期呈下降趋势")
        else:
            trend_desc.append("近期相对稳定")
            
        if volatility > 0.1:
            trend_desc.append("波动性较高")
        else:
            trend_desc.append("波动性较低")
            
        if current_level > avg_level + 0.1:
            trend_desc.append("当前风险水平高于历史平均")
        elif current_level < avg_level - 0.1:
            trend_desc.append("当前风险水平低于历史平均")
        else:
            trend_desc.append("当前风险水平接近历史平均")
        
        return "; ".join(trend_desc)
    
    def _format_recent_events(self, events: List[Dict[str, Any]]) -> str:
        """格式化最近事件"""
        if not events:
            return "无重要事件记录"
        
        event_descriptions = []
        for event in events:
            desc = f"- {event.get('title', 'Unknown Event')} "
            desc += f"(风险评分: {event.get('severity', 'N/A')}, "
            desc += f"时间: {event.get('timestamp', 'N/A')})"
            event_descriptions.append(desc)
        
        return "\n".join(event_descriptions)
    
    async def _call_llm(self, prompt: str) -> str:
        """调用大语言模型"""
        try:
            response = await self.client.chat.completions.create(
                model=self.config["model"],
                messages=[
                    {
                        "role": "system", 
                        "content": "你是一位专业的金融风险分析师，擅长基于历史数据进行趋势预测和风险评估。"
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.config["max_tokens"],
                temperature=self.config["temperature"],
                timeout=self.config["timeout"]
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            self.logger.error(f"LLM调用失败: {e}")
            raise
    
    def _parse_llm_response(self, 
                          response: str, 
                          entity: str, 
                          prediction_days: int) -> TrendPrediction:
        """解析大模型响应"""
        try:
            # 提取JSON部分
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start == -1 or json_end <= json_start:
                raise ValueError("响应中未找到有效的JSON格式")
            
            json_str = response[json_start:json_end]
            parsed_data = json.loads(json_str)
            
            # 验证和补齐数据
            predicted_scores = parsed_data.get("predicted_risk_scores", [])
            if len(predicted_scores) != prediction_days:
                # 如果预测天数不匹配，进行插值或截取
                if len(predicted_scores) > prediction_days:
                    predicted_scores = predicted_scores[:prediction_days]
                else:
                    # 用最后一个值填充
                    last_score = predicted_scores[-1] if predicted_scores else 0.5
                    predicted_scores.extend([last_score] * (prediction_days - len(predicted_scores)))
            
            return TrendPrediction(
                entity=entity,
                prediction_horizon=prediction_days,
                risk_trend=parsed_data.get("risk_trend", "稳定"),
                confidence_score=float(parsed_data.get("confidence_score", 0.5)),
                predicted_risk_scores=predicted_scores,
                key_factors=parsed_data.get("key_factors", []),
                reasoning=parsed_data.get("reasoning", ""),
                potential_events=parsed_data.get("potential_events", []),
                recommendation=parsed_data.get("recommendation", ""),
                prediction_time=datetime.now()
            )
            
        except Exception as e:
            self.logger.error(f"解析LLM响应失败: {e}")
            return self._create_fallback_prediction(entity, None, prediction_days)
    
    def _create_fallback_prediction(self, 
                                  entity: str, 
                                  historical_data: Optional[HistoricalData],
                                  prediction_days: int) -> TrendPrediction:
        """创建降级预测结果"""
        base_score = 0.5
        if historical_data and historical_data.risk_scores:
            base_score = historical_data.risk_scores[-1]
        
        # 简单的线性趋势
        trend_scores = []
        for i in range(prediction_days):
            # 添加小幅随机波动
            score = base_score + (i * 0.01) + (np.random.random() - 0.5) * 0.05
            trend_scores.append(max(0.0, min(1.0, score)))
        
        return TrendPrediction(
            entity=entity,
            prediction_horizon=prediction_days,
            risk_trend="稳定",
            confidence_score=0.3,  # 低置信度
            predicted_risk_scores=trend_scores,
            key_factors=["基于历史数据的简单外推"],
            reasoning="由于数据或模型限制，使用基础算法生成预测",
            potential_events=["数据不足，无法预测具体事件"],
            recommendation="建议收集更多数据以提高预测准确性",
            prediction_time=datetime.now()
        )
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """检查缓存是否有效"""
        if cache_key not in self.prediction_cache:
            return False
        
        cache_time = self.prediction_cache[cache_key]["timestamp"]
        current_time = datetime.now()
        
        return (current_time - cache_time).seconds < (self.cache_ttl * 60)
    
    def _cache_prediction(self, cache_key: str, prediction: TrendPrediction):
        """缓存预测结果"""
        self.prediction_cache[cache_key] = {
            "result": prediction,
            "timestamp": datetime.now()
        }
    
    async def predict_multiple_entities(self, 
                                      entities_data: Dict[str, HistoricalData],
                                      prediction_days: int = 7) -> Dict[str, TrendPrediction]:
        """批量预测多个实体的趋势"""
        predictions = {}
        
        # 并发执行预测
        tasks = []
        for entity, data in entities_data.items():
            task = self.predict_trend(entity, data, prediction_days)
            tasks.append((entity, task))
        
        # 等待所有预测完成
        for entity, task in tasks:
            try:
                prediction = await task
                predictions[entity] = prediction
            except Exception as e:
                self.logger.error(f"预测 {entity} 失败: {e}")
                predictions[entity] = self._create_fallback_prediction(
                    entity, entities_data.get(entity), prediction_days
                )
        
        return predictions
    
    def generate_trend_report(self, 
                            predictions: Dict[str, TrendPrediction]) -> Dict[str, Any]:
        """生成趋势预测报告"""
        report = {
            "report_time": datetime.now().isoformat(),
            "summary": {
                "total_entities": len(predictions),
                "high_confidence_predictions": 0,
                "rising_trend_count": 0,
                "declining_trend_count": 0,
                "stable_trend_count": 0
            },
            "predictions": {},
            "overall_assessment": "",
            "recommendations": []
        }
        
        # 统计分析
        high_conf_threshold = 0.7
        
        for entity, pred in predictions.items():
            report["predictions"][entity] = asdict(pred)
            
            if pred.confidence_score >= high_conf_threshold:
                report["summary"]["high_confidence_predictions"] += 1
            
            if pred.risk_trend == "上升":
                report["summary"]["rising_trend_count"] += 1
            elif pred.risk_trend == "下降":
                report["summary"]["declining_trend_count"] += 1
            else:
                report["summary"]["stable_trend_count"] += 1
        
        # 生成整体评估
        total = len(predictions)
        rising_pct = (report["summary"]["rising_trend_count"] / total) * 100
        
        if rising_pct > 60:
            report["overall_assessment"] = "整体风险呈上升趋势，需要重点关注"
        elif rising_pct < 30:
            report["overall_assessment"] = "整体风险较为稳定，保持正常监控"
        else:
            report["overall_assessment"] = "风险情况分化，需要针对性管理"
        
        # 生成建议
        if report["summary"]["high_confidence_predictions"] < total * 0.5:
            report["recommendations"].append("数据质量有待提升，建议加强数据采集")
        
        if report["summary"]["rising_trend_count"] > 0:
            report["recommendations"].append("关注风险上升的实体，准备应对措施")
        
        return report

class TrendPredictionManager:
    """趋势预测管理器"""
    
    def __init__(self, llm_predictor: LLMTrendPredictor):
        self.predictor = llm_predictor
        self.logger = logging.getLogger(__name__)
        self.scheduled_predictions = {}
        
    async def schedule_regular_prediction(self, 
                                        entity: str,
                                        data_source_callback,
                                        interval_hours: int = 24):
        """定时预测"""
        while True:
            try:
                # 获取最新数据
                historical_data = await data_source_callback(entity)
                
                # 执行预测
                prediction = await self.predictor.predict_trend(entity, historical_data)
                
                # 存储结果
                self.scheduled_predictions[entity] = prediction
                
                self.logger.info(f"完成 {entity} 的定时趋势预测")
                
                # 等待下次执行
                await asyncio.sleep(interval_hours * 3600)
                
            except Exception as e:
                self.logger.error(f"定时预测失败 {entity}: {e}")
                await asyncio.sleep(3600)  # 出错时1小时后重试
    
    def get_latest_prediction(self, entity: str) -> Optional[TrendPrediction]:
        """获取最新预测结果"""
        return self.scheduled_predictions.get(entity)
    
    def get_all_predictions(self) -> Dict[str, TrendPrediction]:
        """获取所有最新预测"""
        return self.scheduled_predictions.copy()

# 使用示例
if __name__ == "__main__":
    import asyncio
    
    async def main():
        # 配置大模型
        config = {
            "model": "gpt-4",
            "openai_api_key": "your-api-key-here",
            "prediction_days": 7
        }
        
        # 创建预测器
        predictor = LLMTrendPredictor(config)
        
        # 准备测试数据
        test_data = HistoricalData(
            dates=["2024-03-01", "2024-03-02", "2024-03-03"],
            risk_scores=[0.3, 0.4, 0.5],
            sentiment_scores=[-0.1, -0.2, -0.3],
            article_counts=[10, 15, 20],
            key_events=[
                {
                    "title": "某公司发布财报",
                    "severity": 0.6,
                    "timestamp": "2024-03-01"
                }
            ],
            entities_mentioned=["某公司", "财务部门"]
        )
        
        # 执行预测
        prediction = await predictor.predict_trend("某公司", test_data)
        
        print("预测结果:")
        print(f"趋势: {prediction.risk_trend}")
        print(f"置信度: {prediction.confidence_score}")
        print(f"预测评分: {prediction.predicted_risk_scores}")
        print(f"关键因素: {prediction.key_factors}")
        print(f"建议: {prediction.recommendation}")
    
    asyncio.run(main())
