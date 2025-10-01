"""
Alert Manager
制裁合规预警管理系统
"""
import asyncio
import json
import smtplib
import logging
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import aiohttp
import requests

class AlertLevel(Enum):
    """预警等级"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

class AlertStatus(Enum):
    """预警状态"""
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    SUPPRESSED = "suppressed"

@dataclass
class Alert:
    """预警数据结构"""
    id: str
    title: str
    description: str
    level: AlertLevel
    status: AlertStatus
    source: str
    entity_name: str
    entity_type: str
    risk_score: float
    keywords: List[str]
    geographic_mentions: List[str]
    timestamp: datetime
    acknowledged_by: Optional[str] = None
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    metadata: Dict[str, Any] = None

class NotificationChannel:
    """通知渠道基类"""
    
    def __init__(self, name: str, config: Dict[str, Any]):
        self.name = name
        self.config = config
        self.enabled = config.get("enabled", True)
        
    async def send(self, alert: Alert) -> bool:
        """发送通知"""
        raise NotImplementedError

class EmailNotification(NotificationChannel):
    """邮件通知"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("email", config)
        self.smtp_server = config.get("smtp_server")
        self.smtp_port = config.get("smtp_port", 587)
        self.username = config.get("username")
        self.password = config.get("password")
        self.recipients = config.get("recipients", [])
        
    async def send(self, alert: Alert) -> bool:
        """发送邮件通知"""
        if not self.enabled or not self.recipients:
            return False
            
        try:
            msg = MimeMultipart()
            msg['From'] = self.username
            msg['To'] = ', '.join(self.recipients)
            msg['Subject'] = f"[制裁合规预警-{alert.level.value.upper()}] {alert.title}"
            
            # 构建邮件内容
            body = self._build_email_body(alert)
            msg.attach(MimeText(body, 'html', 'utf-8'))
            
            # 发送邮件
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.username, self.password)
            text = msg.as_string()
            server.sendmail(self.username, self.recipients, text)
            server.quit()
            
            return True
            
        except Exception as e:
            logging.error(f"Failed to send email notification: {e}")
            return False
            
    def _build_email_body(self, alert: Alert) -> str:
        """构建邮件正文"""
        level_colors = {
            AlertLevel.CRITICAL: "#8B0000",
            AlertLevel.HIGH: "#FF0000",
            AlertLevel.MEDIUM: "#FF8C00",
            AlertLevel.LOW: "#32CD32",
            AlertLevel.INFO: "#1E90FF"
        }
        
        color = level_colors.get(alert.level, "#666666")
        
        return f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; }}
                .header {{ background: {color}; color: white; padding: 20px; }}
                .content {{ padding: 20px; }}
                .info-table {{ border-collapse: collapse; width: 100%; }}
                .info-table th, .info-table td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                .info-table th {{ background-color: #f2f2f2; }}
                .footer {{ background: #f8f9fa; padding: 15px; font-size: 12px; color: #666; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>制裁合规预警通知</h1>
                <h2>{alert.title}</h2>
            </div>
            
            <div class="content">
                <p><strong>描述:</strong> {alert.description}</p>
                
                <table class="info-table">
                    <tr><th>预警等级</th><td>{alert.level.value.upper()}</td></tr>
                    <tr><th>实体名称</th><td>{alert.entity_name}</td></tr>
                    <tr><th>实体类型</th><td>{alert.entity_type}</td></tr>
                    <tr><th>风险评分</th><td>{alert.risk_score:.2f}</td></tr>
                    <tr><th>数据来源</th><td>{alert.source}</td></tr>
                    <tr><th>时间</th><td>{alert.timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}</td></tr>
                </table>
                
                {self._format_keywords(alert.keywords)}
                {self._format_geographic_mentions(alert.geographic_mentions)}
            </div>
            
            <div class="footer">
                <p>此邮件由制裁合规监控系统自动发送，请勿直接回复。</p>
                <p>如需帮助，请联系合规部门。</p>
            </div>
        </body>
        </html>
        """
        
    def _format_keywords(self, keywords: List[str]) -> str:
        """格式化关键词"""
        if not keywords:
            return ""
            
        return f"""
        <h3>关键词</h3>
        <p>{', '.join(keywords)}</p>
        """
        
    def _format_geographic_mentions(self, mentions: List[str]) -> str:
        """格式化地理位置"""
        if not mentions:
            return ""
            
        return f"""
        <h3>地理位置</h3>
        <p>{', '.join(mentions)}</p>
        """

class SlackNotification(NotificationChannel):
    """Slack通知"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("slack", config)
        self.webhook_url = config.get("webhook_url")
        self.channel = config.get("channel", "#compliance")
        
    async def send(self, alert: Alert) -> bool:
        """发送Slack通知"""
        if not self.enabled or not self.webhook_url:
            return False
            
        try:
            color_map = {
                AlertLevel.CRITICAL: "#8B0000",
                AlertLevel.HIGH: "#FF0000", 
                AlertLevel.MEDIUM: "#FF8C00",
                AlertLevel.LOW: "#32CD32",
                AlertLevel.INFO: "#1E90FF"
            }
            
            payload = {
                "channel": self.channel,
                "username": "制裁合规监控",
                "icon_emoji": ":warning:",
                "attachments": [{
                    "color": color_map.get(alert.level, "#666666"),
                    "title": f"🚨 制裁合规预警 - {alert.level.value.upper()}",
                    "title_link": f"https://compliance-dashboard.com/alert/{alert.id}",
                    "text": alert.description,
                    "fields": [
                        {
                            "title": "实体名称",
                            "value": alert.entity_name,
                            "short": True
                        },
                        {
                            "title": "风险评分",
                            "value": f"{alert.risk_score:.2f}",
                            "short": True
                        },
                        {
                            "title": "数据来源",
                            "value": alert.source,
                            "short": True
                        },
                        {
                            "title": "时间",
                            "value": alert.timestamp.strftime('%Y-%m-%d %H:%M:%S UTC'),
                            "short": True
                        }
                    ],
                    "footer": "制裁合规监控系统",
                    "ts": int(alert.timestamp.timestamp())
                }]
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(self.webhook_url, json=payload) as response:
                    return response.status == 200
                    
        except Exception as e:
            logging.error(f"Failed to send Slack notification: {e}")
            return False

class DingTalkNotification(NotificationChannel):
    """钉钉通知"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("dingtalk", config)
        self.webhook_url = config.get("webhook_url")
        self.secret = config.get("secret")
        
    async def send(self, alert: Alert) -> bool:
        """发送钉钉通知"""
        if not self.enabled or not self.webhook_url:
            return False
            
        try:
            # 构建钉钉消息
            content = f"""
## 🚨 制裁合规预警 - {alert.level.value.upper()}

**{alert.title}**

**描述:** {alert.description}

**详细信息:**
- 实体名称: {alert.entity_name}
- 实体类型: {alert.entity_type}
- 风险评分: {alert.risk_score:.2f}
- 数据来源: {alert.source}
- 时间: {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}

{f"**关键词:** {', '.join(alert.keywords)}" if alert.keywords else ""}
{f"**地理位置:** {', '.join(alert.geographic_mentions)}" if alert.geographic_mentions else ""}

> 请及时关注并处理此预警信息
            """
            
            payload = {
                "msgtype": "markdown",
                "markdown": {
                    "title": f"制裁合规预警 - {alert.level.value.upper()}",
                    "text": content
                }
            }
            
            # 如果配置了密钥，添加签名
            if self.secret:
                import time
                import hmac
                import hashlib
                import base64
                from urllib.parse import quote_plus
                
                timestamp = str(round(time.time() * 1000))
                secret_enc = self.secret.encode('utf-8')
                string_to_sign = f'{timestamp}\n{self.secret}'
                string_to_sign_enc = string_to_sign.encode('utf-8')
                hmac_code = hmac.new(secret_enc, string_to_sign_enc, digestmod=hashlib.sha256).digest()
                sign = quote_plus(base64.b64encode(hmac_code))
                
                url = f"{self.webhook_url}&timestamp={timestamp}&sign={sign}"
            else:
                url = self.webhook_url
                
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload) as response:
                    return response.status == 200
                    
        except Exception as e:
            logging.error(f"Failed to send DingTalk notification: {e}")
            return False

class WeChatWorkNotification(NotificationChannel):
    """企业微信通知"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("wechat_work", config)
        self.webhook_url = config.get("webhook_url")
        
    async def send(self, alert: Alert) -> bool:
        """发送企业微信通知"""
        if not self.enabled or not self.webhook_url:
            return False
            
        try:
            content = f"""制裁合规预警 - {alert.level.value.upper()}
标题: {alert.title}
描述: {alert.description}
实体: {alert.entity_name} ({alert.entity_type})
风险评分: {alert.risk_score:.2f}
来源: {alert.source}
时间: {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}"""
            
            payload = {
                "msgtype": "text",
                "text": {
                    "content": content
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(self.webhook_url, json=payload) as response:
                    return response.status == 200
                    
        except Exception as e:
            logging.error(f"Failed to send WeChat Work notification: {e}")
            return False

class AlertManager:
    """预警管理器"""
    
    def __init__(self, config_path: str = "config/alert_rules.json"):
        self.logger = self._setup_logger()
        self.config = self._load_config(config_path)
        self.alerts: Dict[str, Alert] = {}
        self.notification_channels = {}
        self.rules = self.config.get("rules", [])
        self._setup_notification_channels()
        
    def _setup_logger(self) -> logging.Logger:
        """设置日志"""
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
        
    def _load_config(self, config_path: str) -> Dict:
        """加载配置文件"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Failed to load config: {e}")
            return {}
            
    def _setup_notification_channels(self):
        """设置通知渠道"""
        notifications_config = self.config.get("notifications", {})
        
        # 邮件通知
        if "email" in notifications_config:
            self.notification_channels["email"] = EmailNotification(
                notifications_config["email"]
            )
            
        # Slack通知
        if "slack" in notifications_config:
            self.notification_channels["slack"] = SlackNotification(
                notifications_config["slack"]
            )
            
        # 钉钉通知
        if "dingtalk" in notifications_config:
            self.notification_channels["dingtalk"] = DingTalkNotification(
                notifications_config["dingtalk"]
            )
            
        # 企业微信通知
        if "wechat_work" in notifications_config:
            self.notification_channels["wechat_work"] = WeChatWorkNotification(
                notifications_config["wechat_work"]
            )
            
    async def evaluate_alert_conditions(self, analysis_result) -> List[Alert]:
        """评估预警条件"""
        alerts = []
        
        for rule in self.rules:
            if self._match_rule(analysis_result, rule):
                alert = self._create_alert(analysis_result, rule)
                alerts.append(alert)
                
        return alerts
        
    def _match_rule(self, analysis_result, rule: Dict) -> bool:
        """匹配预警规则"""
        conditions = rule.get("conditions", {})
        
        # 检查风险评分
        min_risk_score = conditions.get("min_risk_score", 0)
        if analysis_result.risk_score < min_risk_score:
            return False
            
        # 检查关键词
        required_keywords = conditions.get("keywords", [])
        if required_keywords:
            analysis_keywords = [kw["keyword"].lower() for kw in analysis_result.sanctions_keywords]
            if not any(keyword.lower() in analysis_keywords for keyword in required_keywords):
                return False
                
        # 检查地理位置
        required_locations = conditions.get("geographic_mentions", [])
        if required_locations:
            if not any(location.lower() in [loc.lower() for loc in analysis_result.geographic_mentions] 
                      for location in required_locations):
                return False
                
        # 检查实体类型
        required_entity_types = conditions.get("entity_types", [])
        if required_entity_types:
            analysis_entities = [ent["label"] for ent in analysis_result.entities]
            if not any(etype in analysis_entities for etype in required_entity_types):
                return False
                
        return True
        
    def _create_alert(self, analysis_result, rule: Dict) -> Alert:
        """创建预警"""
        alert_id = f"alert_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{hash(analysis_result.text) % 10000}"
        
        # 提取实体名称
        entity_name = "Unknown"
        entity_type = "Unknown"
        if analysis_result.entities:
            first_entity = analysis_result.entities[0]
            entity_name = first_entity["text"]
            entity_type = first_entity["label"]
            
        alert = Alert(
            id=alert_id,
            title=rule.get("title", "制裁合规风险预警"),
            description=rule.get("description", analysis_result.summary),
            level=AlertLevel(rule.get("level", "medium")),
            status=AlertStatus.ACTIVE,
            source=rule.get("source", "system"),
            entity_name=entity_name,
            entity_type=entity_type,
            risk_score=analysis_result.risk_score,
            keywords=[kw["keyword"] for kw in analysis_result.sanctions_keywords[:5]],
            geographic_mentions=analysis_result.geographic_mentions[:5],
            timestamp=datetime.now(timezone.utc),
            metadata={
                "rule_id": rule.get("id"),
                "text_preview": analysis_result.text[:200],
                "language": analysis_result.language,
                "sentiment": analysis_result.sentiment
            }
        )
        
        self.alerts[alert_id] = alert
        return alert
        
    async def send_alert(self, alert: Alert, channels: List[str] = None) -> Dict[str, bool]:
        """发送预警通知"""
        if channels is None:
            channels = list(self.notification_channels.keys())
            
        results = {}
        
        for channel_name in channels:
            if channel_name in self.notification_channels:
                channel = self.notification_channels[channel_name]
                try:
                    result = await channel.send(alert)
                    results[channel_name] = result
                    self.logger.info(f"Alert {alert.id} sent to {channel_name}: {'Success' if result else 'Failed'}")
                except Exception as e:
                    self.logger.error(f"Failed to send alert {alert.id} to {channel_name}: {e}")
                    results[channel_name] = False
            else:
                self.logger.warning(f"Unknown notification channel: {channel_name}")
                results[channel_name] = False
                
        return results
        
    def acknowledge_alert(self, alert_id: str, user: str) -> bool:
        """确认预警"""
        if alert_id in self.alerts:
            alert = self.alerts[alert_id]
            alert.status = AlertStatus.ACKNOWLEDGED
            alert.acknowledged_by = user
            alert.acknowledged_at = datetime.now(timezone.utc)
            self.logger.info(f"Alert {alert_id} acknowledged by {user}")
            return True
        return False
        
    def resolve_alert(self, alert_id: str, user: str) -> bool:
        """解决预警"""
        if alert_id in self.alerts:
            alert = self.alerts[alert_id]
            alert.status = AlertStatus.RESOLVED
            alert.resolved_at = datetime.now(timezone.utc)
            self.logger.info(f"Alert {alert_id} resolved by {user}")
            return True
        return False
        
    def suppress_alert(self, alert_id: str, duration_hours: int = 24) -> bool:
        """抑制预警"""
        if alert_id in self.alerts:
            alert = self.alerts[alert_id]
            alert.status = AlertStatus.SUPPRESSED
            self.logger.info(f"Alert {alert_id} suppressed for {duration_hours} hours")
            return True
        return False
        
    def get_active_alerts(self) -> List[Alert]:
        """获取活跃预警"""
        return [alert for alert in self.alerts.values() if alert.status == AlertStatus.ACTIVE]
        
    def get_alerts_by_level(self, level: AlertLevel) -> List[Alert]:
        """按等级获取预警"""
        return [alert for alert in self.alerts.values() if alert.level == level]
        
    def get_alert_statistics(self) -> Dict[str, int]:
        """获取预警统计"""
        stats = {
            "total": len(self.alerts),
            "active": 0,
            "acknowledged": 0,
            "resolved": 0,
            "suppressed": 0
        }
        
        for alert in self.alerts.values():
            stats[alert.status.value] += 1
            
        # 按等级统计
        for level in AlertLevel:
            stats[f"level_{level.value}"] = len(self.get_alerts_by_level(level))
            
        return stats
        
    def export_alerts(self, format: str = "json") -> str:
        """导出预警数据"""
        alerts_data = [asdict(alert) for alert in self.alerts.values()]
        
        # 处理datetime对象
        for alert_data in alerts_data:
            for key, value in alert_data.items():
                if isinstance(value, datetime):
                    alert_data[key] = value.isoformat()
                elif isinstance(value, (AlertLevel, AlertStatus)):
                    alert_data[key] = value.value
                    
        if format == "json":
            return json.dumps(alerts_data, ensure_ascii=False, indent=2)
        else:
            raise ValueError(f"Unsupported format: {format}")

async def main():
    """测试函数"""
    # 模拟分析结果
    from collections import namedtuple
    
    AnalysisResult = namedtuple('AnalysisResult', [
        'text', 'language', 'entities', 'sanctions_keywords', 
        'risk_score', 'sentiment', 'geographic_mentions', 'compliance_terms', 'summary'
    ])
    
    analysis_result = AnalysisResult(
        text="OFAC announced new sanctions against Russian entities involved in the conflict.",
        language="en",
        entities=[{"text": "OFAC", "label": "ORG"}],
        sanctions_keywords=[{"keyword": "sanctions"}, {"keyword": "OFAC"}],
        risk_score=0.8,
        sentiment="negative",
        geographic_mentions=["Russia"],
        compliance_terms=["OFAC"],
        summary="OFAC sanctions announcement regarding Russian entities"
    )
    
    # 创建预警管理器
    alert_manager = AlertManager()
    
    # 评估预警条件
    alerts = await alert_manager.evaluate_alert_conditions(analysis_result)
    
    print(f"Generated {len(alerts)} alerts")
    
    # 发送预警
    for alert in alerts:
        results = await alert_manager.send_alert(alert, ["email"])
        print(f"Alert {alert.id} sent: {results}")

if __name__ == "__main__":
    asyncio.run(main())
