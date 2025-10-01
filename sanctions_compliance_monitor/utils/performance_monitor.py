"""
Performance Monitor
性能监控模块
"""
import time
import psutil
import logging
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from functools import wraps
from dataclasses import dataclass
import json
from pathlib import Path

@dataclass
class PerformanceMetrics:
    """性能指标数据类"""
    timestamp: datetime
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    disk_usage_percent: float
    network_sent_mb: float
    network_recv_mb: float
    active_connections: int
    response_time_ms: float
    error_count: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp.isoformat(),
            "cpu_percent": self.cpu_percent,
            "memory_percent": self.memory_percent,
            "memory_used_mb": self.memory_used_mb,
            "disk_usage_percent": self.disk_usage_percent,
            "network_sent_mb": self.network_sent_mb,
            "network_recv_mb": self.network_recv_mb,
            "active_connections": self.active_connections,
            "response_time_ms": self.response_time_ms,
            "error_count": self.error_count
        }

class PerformanceMonitor:
    """性能监控器"""
    
    def __init__(self, 
                 metrics_file: str = "logs/performance_metrics.json",
                 alert_thresholds: Optional[Dict[str, float]] = None):
        self.metrics_file = Path(metrics_file)
        self.metrics_file.parent.mkdir(parents=True, exist_ok=True)
        
        # 默认告警阈值
        self.alert_thresholds = alert_thresholds or {
            "cpu_percent": 80.0,
            "memory_percent": 85.0,
            "disk_usage_percent": 90.0,
            "response_time_ms": 5000.0,
            "error_rate": 0.05  # 5%错误率
        }
        
        self.logger = logging.getLogger(__name__)
        self.metrics_history: List[PerformanceMetrics] = []
        self.max_history_size = 1000
        
        # 性能计数器
        self.request_count = 0
        self.error_count = 0
        self.total_response_time = 0.0
        
        # 网络统计基线
        self._net_io_baseline = psutil.net_io_counters()
        
    def collect_system_metrics(self) -> PerformanceMetrics:
        """收集系统性能指标"""
        try:
            # CPU使用率
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # 内存使用情况
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            memory_used_mb = memory.used / (1024 * 1024)
            
            # 磁盘使用情况
            disk = psutil.disk_usage('/')
            disk_usage_percent = disk.percent
            
            # 网络IO
            net_io = psutil.net_io_counters()
            network_sent_mb = (net_io.bytes_sent - self._net_io_baseline.bytes_sent) / (1024 * 1024)
            network_recv_mb = (net_io.bytes_recv - self._net_io_baseline.bytes_recv) / (1024 * 1024)
            
            # 网络连接数
            active_connections = len(psutil.net_connections())
            
            # 平均响应时间
            avg_response_time = (self.total_response_time / self.request_count 
                               if self.request_count > 0 else 0.0)
            
            metrics = PerformanceMetrics(
                timestamp=datetime.now(),
                cpu_percent=cpu_percent,
                memory_percent=memory_percent,
                memory_used_mb=memory_used_mb,
                disk_usage_percent=disk_usage_percent,
                network_sent_mb=network_sent_mb,
                network_recv_mb=network_recv_mb,
                active_connections=active_connections,
                response_time_ms=avg_response_time,
                error_count=self.error_count
            )
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Failed to collect system metrics: {e}")
            return PerformanceMetrics(
                timestamp=datetime.now(),
                cpu_percent=0.0,
                memory_percent=0.0,
                memory_used_mb=0.0,
                disk_usage_percent=0.0,
                network_sent_mb=0.0,
                network_recv_mb=0.0,
                active_connections=0,
                response_time_ms=0.0,
                error_count=0
            )
    
    def add_metrics(self, metrics: PerformanceMetrics):
        """添加性能指标到历史记录"""
        self.metrics_history.append(metrics)
        
        # 限制历史记录大小
        if len(self.metrics_history) > self.max_history_size:
            self.metrics_history = self.metrics_history[-self.max_history_size:]
            
        # 检查告警阈值
        self._check_alerts(metrics)
        
        # 保存到文件
        self._save_metrics_to_file(metrics)
    
    def _check_alerts(self, metrics: PerformanceMetrics):
        """检查性能告警"""
        alerts = []
        
        if metrics.cpu_percent > self.alert_thresholds["cpu_percent"]:
            alerts.append(f"High CPU usage: {metrics.cpu_percent:.1f}%")
            
        if metrics.memory_percent > self.alert_thresholds["memory_percent"]:
            alerts.append(f"High memory usage: {metrics.memory_percent:.1f}%")
            
        if metrics.disk_usage_percent > self.alert_thresholds["disk_usage_percent"]:
            alerts.append(f"High disk usage: {metrics.disk_usage_percent:.1f}%")
            
        if metrics.response_time_ms > self.alert_thresholds["response_time_ms"]:
            alerts.append(f"High response time: {metrics.response_time_ms:.1f}ms")
            
        # 计算错误率
        error_rate = (self.error_count / self.request_count 
                     if self.request_count > 0 else 0.0)
        if error_rate > self.alert_thresholds["error_rate"]:
            alerts.append(f"High error rate: {error_rate:.2%}")
            
        # 记录告警
        for alert in alerts:
            self.logger.warning(f"Performance Alert: {alert}")
    
    def _save_metrics_to_file(self, metrics: PerformanceMetrics):
        """保存指标到文件"""
        try:
            metrics_data = metrics.to_dict()
            
            # 追加到文件
            with open(self.metrics_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(metrics_data, ensure_ascii=False) + '\n')
                
        except Exception as e:
            self.logger.error(f"Failed to save metrics to file: {e}")
    
    def get_average_metrics(self, minutes: int = 10) -> Dict[str, float]:
        """获取指定时间内的平均性能指标"""
        if not self.metrics_history:
            return {}
            
        cutoff_time = datetime.now() - timedelta(minutes=minutes)
        recent_metrics = [
            m for m in self.metrics_history 
            if m.timestamp >= cutoff_time
        ]
        
        if not recent_metrics:
            return {}
            
        avg_metrics = {
            "cpu_percent": sum(m.cpu_percent for m in recent_metrics) / len(recent_metrics),
            "memory_percent": sum(m.memory_percent for m in recent_metrics) / len(recent_metrics),
            "memory_used_mb": sum(m.memory_used_mb for m in recent_metrics) / len(recent_metrics),
            "disk_usage_percent": recent_metrics[-1].disk_usage_percent,  # 使用最新值
            "response_time_ms": sum(m.response_time_ms for m in recent_metrics) / len(recent_metrics),
            "active_connections": sum(m.active_connections for m in recent_metrics) / len(recent_metrics)
        }
        
        return avg_metrics
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """获取性能摘要"""
        if not self.metrics_history:
            return {"status": "No metrics available"}
            
        latest = self.metrics_history[-1]
        avg_10min = self.get_average_metrics(10)
        avg_60min = self.get_average_metrics(60)
        
        return {
            "timestamp": latest.timestamp.isoformat(),
            "current": latest.to_dict(),
            "average_10min": avg_10min,
            "average_60min": avg_60min,
            "total_requests": self.request_count,
            "total_errors": self.error_count,
            "error_rate": (self.error_count / self.request_count 
                          if self.request_count > 0 else 0.0),
            "uptime_hours": self._get_uptime_hours()
        }
    
    def _get_uptime_hours(self) -> float:
        """获取系统运行时间（小时）"""
        if not self.metrics_history:
            return 0.0
            
        first_metric = self.metrics_history[0]
        uptime = datetime.now() - first_metric.timestamp
        return uptime.total_seconds() / 3600
    
    def record_request(self, response_time: float, success: bool = True):
        """记录请求性能"""
        self.request_count += 1
        self.total_response_time += response_time
        
        if not success:
            self.error_count += 1
    
    def reset_counters(self):
        """重置性能计数器"""
        self.request_count = 0
        self.error_count = 0
        self.total_response_time = 0.0
    
    async def start_monitoring(self, interval: int = 60):
        """启动性能监控循环"""
        self.logger.info("Starting performance monitoring...")
        
        while True:
            try:
                metrics = self.collect_system_metrics()
                self.add_metrics(metrics)
                
                await asyncio.sleep(interval)
                
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {e}")
                await asyncio.sleep(interval)

# 性能监控装饰器
def monitor_performance(monitor: PerformanceMonitor):
    """性能监控装饰器"""
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            success = True
            
            try:
                result = await func(*args, **kwargs)
                return result
            except Exception as e:
                success = False
                raise
            finally:
                end_time = time.time()
                response_time = (end_time - start_time) * 1000  # 转换为毫秒
                monitor.record_request(response_time, success)
                
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            success = True
            
            try:
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                success = False
                raise
            finally:
                end_time = time.time()
                response_time = (end_time - start_time) * 1000
                monitor.record_request(response_time, success)
        
        return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
    
    return decorator

# 全局性能监控器实例
performance_monitor = PerformanceMonitor()

class PerformanceReporter:
    """性能报告生成器"""
    
    def __init__(self, monitor: PerformanceMonitor):
        self.monitor = monitor
        
    def generate_html_report(self, hours: int = 24) -> str:
        """生成HTML性能报告"""
        summary = self.monitor.get_performance_summary()
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>性能监控报告</title>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .metric {{ margin: 10px 0; padding: 10px; background: #f5f5f5; }}
                .alert {{ background: #ffebee; color: #c62828; }}
                .good {{ background: #e8f5e8; color: #2e7d32; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <h1>制裁合规监控系统 - 性能报告</h1>
            <p>生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
            
            <h2>系统概览</h2>
            <div class="metric">
                <strong>运行时间:</strong> {summary.get('uptime_hours', 0):.1f} 小时
            </div>
            <div class="metric">
                <strong>总请求数:</strong> {summary.get('total_requests', 0):,}
            </div>
            <div class="metric">
                <strong>错误数:</strong> {summary.get('total_errors', 0):,}
            </div>
            <div class="metric">
                <strong>错误率:</strong> {summary.get('error_rate', 0):.2%}
            </div>
            
            <h2>当前性能指标</h2>
            <table>
                <tr><th>指标</th><th>当前值</th><th>10分钟平均</th><th>1小时平均</th></tr>
                <tr>
                    <td>CPU使用率</td>
                    <td>{summary['current']['cpu_percent']:.1f}%</td>
                    <td>{summary['average_10min'].get('cpu_percent', 0):.1f}%</td>
                    <td>{summary['average_60min'].get('cpu_percent', 0):.1f}%</td>
                </tr>
                <tr>
                    <td>内存使用率</td>
                    <td>{summary['current']['memory_percent']:.1f}%</td>
                    <td>{summary['average_10min'].get('memory_percent', 0):.1f}%</td>
                    <td>{summary['average_60min'].get('memory_percent', 0):.1f}%</td>
                </tr>
                <tr>
                    <td>响应时间(ms)</td>
                    <td>{summary['current']['response_time_ms']:.1f}</td>
                    <td>{summary['average_10min'].get('response_time_ms', 0):.1f}</td>
                    <td>{summary['average_60min'].get('response_time_ms', 0):.1f}</td>
                </tr>
            </table>
            
            <h2>告警阈值</h2>
            <ul>
                <li>CPU使用率: {self.monitor.alert_thresholds['cpu_percent']}%</li>
                <li>内存使用率: {self.monitor.alert_thresholds['memory_percent']}%</li>
                <li>磁盘使用率: {self.monitor.alert_thresholds['disk_usage_percent']}%</li>
                <li>响应时间: {self.monitor.alert_thresholds['response_time_ms']}ms</li>
                <li>错误率: {self.monitor.alert_thresholds['error_rate']:.1%}</li>
            </ul>
        </body>
        </html>
        """
        
        return html
    
    def save_report(self, filename: str = None) -> str:
        """保存性能报告到文件"""
        if not filename:
            filename = f"performance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            
        report_path = Path("reports") / filename
        report_path.parent.mkdir(parents=True, exist_ok=True)
        
        html_content = self.generate_html_report()
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
            
        return str(report_path)

# 使用示例
async def example_monitoring():
    """监控使用示例"""
    monitor = PerformanceMonitor()
    
    # 启动后台监控任务
    monitoring_task = asyncio.create_task(monitor.start_monitoring(interval=30))
    
    # 模拟一些请求
    @monitor_performance(monitor)
    async def simulate_request():
        await asyncio.sleep(0.1)  # 模拟处理时间
        
    # 执行一些请求
    for _ in range(10):
        await simulate_request()
        
    # 获取性能摘要
    summary = monitor.get_performance_summary()
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    
    # 生成报告
    reporter = PerformanceReporter(monitor)
    report_file = reporter.save_report()
    print(f"Performance report saved to: {report_file}")
    
    # 取消监控任务
    monitoring_task.cancel()

if __name__ == "__main__":
    asyncio.run(example_monitoring())
