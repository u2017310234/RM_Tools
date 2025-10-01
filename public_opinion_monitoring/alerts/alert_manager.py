"""
预警通知模块 - 风险预警和通知管理
Alert Management Module - Risk Alert and Notification Management
"""

import asyncio
import smtplib
import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import requests
from enum import Enum

class AlertLevel(Enum):
    """预警级别"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class NotificationType(Enum):
    """通知类型"""
    EMAIL = "email"
    SMS = "sms"
    WEBHOOK = "webhook"
    APP_PUSH = "app_push"

@dataclass
class Alert:
    """预警信息结构"""
    id: str
    level: AlertLevel
    title: str
    message: str
    article_id: str
    risk_score: float
    entities: List[str]
    source: str
    created_time: datetime
    is_sent: bool = False
    recipients: List[str] = None

@dataclass
class NotificationConfig:
    """通知配置结构"""
    type: NotificationType
    enabled: bool
    config: Dict[str, Any]

class EmailNotifier:
    """邮件通知器"""
    
    def __init__(self, config: Dict[str, Any]):
        self.smtp_server = config.get('smtp_server', 'smtp.gmail.com')
        self.smtp_port = config.get('smtp_port', 587)
        self.username = config.get('username', '')
        self.password = config.get('password', '')
        self.from_email = config.get('from_email', self.username)
        self.logger = logging.getLogger(__name__)
    
    async def send_alert(self, alert: Alert, recipients: List[str]) -> bool:
        """发送邮件预警"""
        try:
            # 创建邮件消息
            msg = MIMEMultipart()
            msg['From'] = self.from_email
            msg['To'] = ', '.join(recipients)
            msg['Subject'] = f"【{alert.level.value.upper()}】舆情风险预警: {alert.title}"
            
            # 邮件正文
            body = self._create_email_body(alert)
            msg.attach(MIMEText(body, 'html', 'utf-8'))
            
            # 发送邮件
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.username, self.password)
            text = msg.as_string()
            server.sendmail(self.from_email, recipients, text)
            server.quit()
            
            self.logger.info(f"邮件预警发送成功: {alert.id}")
            return True
            
        except Exception as e:
            self.logger.error(f"邮件发送失败 {alert.id}: {e}")
            return False
    
    def _create_email_body(self, alert: Alert) -> str:
        """创建邮件正文"""
        level_colors = {
            AlertLevel.LOW: "#28a745",
            AlertLevel.MEDIUM: "#ffc107", 
            AlertLevel.HIGH: "#fd7e14",
            AlertLevel.CRITICAL: "#dc3545"
        }
        
        color = level_colors.get(alert.level, "#6c757d")
        
        return f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: {color}; color: white; padding: 15px; border-radius: 5px; }}
                .content {{ margin: 20px 0; }}
                .info-box {{ background-color: #f8f9fa; padding: 15px; border-left: 4px solid {color}; margin: 10px 0; }}
                .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; color: #666; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h2>舆情风险预警通知</h2>
                <p>风险级别: {alert.level.value.upper()}</p>
            </div>
            
            <div class="content">
                <h3>{alert.title}</h3>
                <p>{alert.message}</p>
                
                <div class="info-box">
                    <strong>详细信息:</strong><br>
                    风险评分: {alert.risk_score:.2f}<br>
                    数据源: {alert.source}<br>
                    相关实体: {', '.join(alert.entities) if alert.entities else '无'}<br>
                    发现时间: {alert.created_time.strftime('%Y-%m-%d %H:%M:%S')}
                </div>
                
                <p><strong>建议操作:</strong></p>
                <ul>
                    <li>立即关注相关舆情动态</li>
                    <li>评估对企业影响程度</li>
                    <li>准备相应应对措施</li>
                    <li>必要时发布澄清公告</li>
                </ul>
            </div>
            
            <div class="footer">
                <p>此邮件由舆情监控系统自动发送，请勿回复。</p>
                <p>如有疑问，请联系系统管理员。</p>
            </div>
        </body>
        </html>
        """

class SMSNotifier:
    """短信通知器"""
    
    def __init__(self, config: Dict[str, Any]):
        self.api_key = config.get('api_key', '')
        self.api_url = config.get('api_url', '')
        self.signature = config.get('signature', '舆情监控')
        self.logger = logging.getLogger(__name__)
    
    async def send_alert(self, alert: Alert, recipients: List[str]) -> bool:
        """发送短信预警"""
        try:
            message = self._create_sms_message(alert)
            
            for phone in recipients:
                payload = {
                    'phone': phone,
                    'message': message,
                    'signature': self.signature,
                    'api_key': self.api_key
                }
                
                response = requests.post(self.api_url, json=payload, timeout=10)
                
                if response.status_code == 200:
                    self.logger.info(f"短信发送成功: {phone}")
                else:
                    self.logger.error(f"短信发送失败: {phone}, 状态码: {response.status_code}")
                    return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"短信发送异常 {alert.id}: {e}")
            return False
    
    def _create_sms_message(self, alert: Alert) -> str:
        """创建短信内容"""
        return (
            f"【{alert.level.value.upper()}】舆情预警: {alert.title[:30]}..."
            f"风险评分: {alert.risk_score:.2f}, "
            f"时间: {alert.created_time.strftime('%m-%d %H:%M')}"
        )

class WebhookNotifier:
    """Webhook通知器"""
    
    def __init__(self, config: Dict[str, Any]):
        self.webhook_url = config.get('webhook_url', '')
        self.headers = config.get('headers', {'Content-Type': 'application/json'})
        self.logger = logging.getLogger(__name__)
    
    async def send_alert(self, alert: Alert, recipients: List[str] = None) -> bool:
        """发送Webhook通知"""
        try:
            payload = {
                'alert_id': alert.id,
                'level': alert.level.value,
                'title': alert.title,
                'message': alert.message,
                'risk_score': alert.risk_score,
                'entities': alert.entities,
                'source': alert.source,
                'created_time': alert.created_time.isoformat(),
                'timestamp': datetime.now().isoformat()
            }
            
            response = requests.post(
                self.webhook_url, 
                json=payload, 
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code in [200, 201, 202]:
                self.logger.info(f"Webhook通知发送成功: {alert.id}")
                return True
            else:
                self.logger.error(f"Webhook发送失败: 状态码 {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"Webhook发送异常 {alert.id}: {e}")
            return False

class AlertRule:
    """预警规则"""
    
    def __init__(self, rule_config: Dict[str, Any]):
        self.rule_id = rule_config.get('id')
        self.name = rule_config.get('name')
        self.conditions = rule_config.get('conditions', {})
        self.alert_level = AlertLevel(rule_config.get('alert_level', 'medium'))
        self.enabled = rule_config.get('enabled', True)
        self.cooldown_minutes = rule_config.get('cooldown_minutes', 60)
        self.recipients = rule_config.get('recipients', [])
        self.last_triggered = None
    
    def should_trigger(self, analysis_result: Dict[str, Any]) -> bool:
        """判断是否应该触发预警"""
        if not self.enabled:
            return False
        
        # 检查冷却时间
        if self.last_triggered:
            time_since_last = datetime.now() - self.last_triggered
            if time_since_last < timedelta(minutes=self.cooldown_minutes):
                return False
        
        # 检查风险评分条件
        risk_threshold = self.conditions.get('risk_score_threshold', 0.7)
        if analysis_result.get('risk_score', 0) < risk_threshold:
            return False
        
        # 检查情感条件
        sentiment_threshold = self.conditions.get('negative_sentiment_threshold', 0.6)
        sentiment = analysis_result.get('sentiment', {})
        if sentiment.get('negative', 0) < sentiment_threshold:
            return False
        
        # 检查关键词条件
        required_keywords = self.conditions.get('required_keywords', [])
        if required_keywords:
            article_keywords = analysis_result.get('keywords', [])
            if not any(keyword in article_keywords for keyword in required_keywords):
                return False
        
        # 检查实体条件
        required_entities = self.conditions.get('required_entities', [])
        if required_entities:
            article_entities = [e.get('text', '') for e in analysis_result.get('entities', [])]
            if not any(entity in article_entities for entity in required_entities):
                return False
        
        return True
    
    def create_alert(self, analysis_result: Dict[str, Any]) -> Alert:
        """创建预警信息"""
        self.last_triggered = datetime.now()
        
        # 提取实体文本
        entities = [e.get('text', '') for e in analysis_result.get('entities', [])]
        
        # 生成预警标题和消息
        title = f"检测到{self.alert_level.value}级别风险事件"
        message = (
            f"在文章《{analysis_result.get('title', '未知标题')}》中检测到风险事件。"
            f"风险评分: {analysis_result.get('risk_score', 0):.2f}, "
            f"负面情感比例: {analysis_result.get('sentiment', {}).get('negative', 0):.2f}"
        )
        
        return Alert(
            id=f"alert_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{analysis_result.get('article_id', 'unknown')}",
            level=self.alert_level,
            title=title,
            message=message,
            article_id=analysis_result.get('article_id', ''),
            risk_score=analysis_result.get('risk_score', 0),
            entities=entities,
            source=analysis_result.get('source', 'unknown'),
            created_time=datetime.now(),
            recipients=self.recipients
        )

class AlertManager:
    """预警管理器"""
    
    def __init__(self, config_path: str = "config/alert_config.json"):
        self.logger = logging.getLogger(__name__)
        self.config = self._load_config(config_path)
        self.rules = self._load_alert_rules()
        self.notifiers = self._init_notifiers()
        self.alert_queue = asyncio.Queue()
        self.alert_history = []
        self.is_running = False
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """加载配置"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.warning(f"配置文件 {config_path} 未找到，使用默认配置")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """默认配置"""
        return {
            "notifications": [
                {
                    "type": "email",
                    "enabled": True,
                    "config": {
                        "smtp_server": "smtp.gmail.com",
                        "smtp_port": 587,
                        "username": "your_email@gmail.com",
                        "password": "your_password",
                        "from_email": "alert@yourcompany.com"
                    }
                },
                {
                    "type": "webhook",
                    "enabled": True,
                    "config": {
                        "webhook_url": "https://hooks.slack.com/services/YOUR/WEBHOOK/URL",
                        "headers": {"Content-Type": "application/json"}
                    }
                }
            ],
            "alert_rules": [
                {
                    "id": "high_risk_rule",
                    "name": "高风险预警",
                    "conditions": {
                        "risk_score_threshold": 0.8,
                        "negative_sentiment_threshold": 0.7
                    },
                    "alert_level": "high",
                    "enabled": True,
                    "cooldown_minutes": 30,
                    "recipients": ["risk_manager@company.com"]
                },
                {
                    "id": "financial_risk_rule",
                    "name": "财务风险预警",
                    "conditions": {
                        "risk_score_threshold": 0.6,
                        "required_keywords": ["亏损", "债务", "破产", "资金链"]
                    },
                    "alert_level": "medium",
                    "enabled": True,
                    "cooldown_minutes": 60,
                    "recipients": ["finance@company.com"]
                }
            ]
        }
    
    def _load_alert_rules(self) -> List[AlertRule]:
        """加载预警规则"""
        rules = []
        for rule_config in self.config.get('alert_rules', []):
            rule = AlertRule(rule_config)
            rules.append(rule)
        return rules
    
    def _init_notifiers(self) -> Dict[NotificationType, Any]:
        """初始化通知器"""
        notifiers = {}
        
        for notif_config in self.config.get('notifications', []):
            if not notif_config.get('enabled', False):
                continue
                
            notif_type = NotificationType(notif_config['type'])
            config = notif_config.get('config', {})
            
            if notif_type == NotificationType.EMAIL:
                notifiers[notif_type] = EmailNotifier(config)
            elif notif_type == NotificationType.SMS:
                notifiers[notif_type] = SMSNotifier(config)
            elif notif_type == NotificationType.WEBHOOK:
                notifiers[notif_type] = WebhookNotifier(config)
        
        return notifiers
    
    async def evaluate_and_alert(self, analysis_result: Dict[str, Any]):
        """评估分析结果并触发预警"""
        triggered_rules = []
        
        # 检查所有规则
        for rule in self.rules:
            if rule.should_trigger(analysis_result):
                alert = rule.create_alert(analysis_result)
                await self.alert_queue.put(alert)
                triggered_rules.append(rule.name)
        
        if triggered_rules:
            self.logger.info(f"触发预警规则: {', '.join(triggered_rules)}")
    
    async def start_alert_processor(self):
        """启动预警处理器"""
        self.is_running = True
        self.logger.info("预警处理器已启动")
        
        while self.is_running:
            try:
                # 从队列获取预警
                alert = await asyncio.wait_for(self.alert_queue.get(), timeout=1.0)
                
                # 发送通知
                await self._send_notifications(alert)
                
                # 记录到历史
                self.alert_history.append(alert)
                
                # 标记任务完成
                self.alert_queue.task_done()
                
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                self.logger.error(f"预警处理错误: {e}")
    
    async def _send_notifications(self, alert: Alert):
        """发送通知"""
        success_count = 0
        total_count = 0
        
        for notif_type, notifier in self.notifiers.items():
            total_count += 1
            try:
                recipients = alert.recipients or []
                success = await notifier.send_alert(alert, recipients)
                if success:
                    success_count += 1
            except Exception as e:
                self.logger.error(f"通知发送失败 {notif_type}: {e}")
        
        alert.is_sent = success_count > 0
        self.logger.info(f"预警 {alert.id} 通知发送完成: {success_count}/{total_count}")
    
    def stop(self):
        """停止预警处理器"""
        self.is_running = False
        self.logger.info("预警处理器已停止")
    
    def get_alert_statistics(self, days: int = 7) -> Dict[str, Any]:
        """获取预警统计信息"""
        cutoff_time = datetime.now() - timedelta(days=days)
        recent_alerts = [
            alert for alert in self.alert_history 
            if alert.created_time >= cutoff_time
        ]
        
        level_counts = {}
        for level in AlertLevel:
            level_counts[level.value] = sum(
                1 for alert in recent_alerts if alert.level == level
            )
        
        return {
            "total_alerts": len(recent_alerts),
            "by_level": level_counts,
            "sent_successfully": sum(1 for alert in recent_alerts if alert.is_sent),
            "period_days": days
        }

# 使用示例
if __name__ == "__main__":
    import asyncio
    logging.basicConfig(level=logging.INFO)
    
    async def main():
        # 创建预警管理器
        alert_manager = AlertManager()
        
        # 启动预警处理器
        processor_task = asyncio.create_task(alert_manager.start_alert_processor())
        
        # 模拟分析结果
        sample_result = {
            'article_id': 'test_001',
            'title': '某公司涉嫌财务造假被调查',
            'risk_score': 0.85,
            'sentiment': {'positive': 0.1, 'neutral': 0.2, 'negative': 0.7},
            'keywords': ['财务', '造假', '调查', '风险'],
            'entities': [{'text': '某公司', 'label': 'COMPANY'}],
            'source': 'finance_news'
        }
        
        # 评估并触发预警
        await alert_manager.evaluate_and_alert(sample_result)
        
        # 等待处理完成
        await asyncio.sleep(2)
        
        # 停止处理器
        alert_manager.stop()
        processor_task.cancel()
        
        # 获取统计信息
        stats = alert_manager.get_alert_statistics()
        print(f"预警统计: {stats}")

    asyncio.run(main())
