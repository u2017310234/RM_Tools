"""
Logger Configuration
日志配置模块
"""
import logging
import logging.handlers
import json
import traceback
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from contextlib import contextmanager
import functools

class JSONFormatter(logging.Formatter):
    """JSON格式日志格式化器"""
    
    def format(self, record: logging.LogRecord) -> str:
        """格式化日志记录为JSON"""
        log_data = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
            "process_id": record.process,
            "thread_id": record.thread,
        }
        
        # 添加异常信息
        if record.exc_info:
            log_data["exception"] = {
                "type": record.exc_info[0].__name__ if record.exc_info[0] else None,
                "message": str(record.exc_info[1]) if record.exc_info[1] else None,
                "traceback": traceback.format_exception(*record.exc_info)
            }
        
        # 添加额外字段
        if hasattr(record, 'extra_fields'):
            log_data.update(record.extra_fields)
            
        return json.dumps(log_data, ensure_ascii=False, default=str)

class CustomLoggerAdapter(logging.LoggerAdapter):
    """自定义日志适配器，支持添加上下文信息"""
    
    def process(self, msg, kwargs):
        """处理日志消息，添加额外字段"""
        if 'extra' not in kwargs:
            kwargs['extra'] = {}
        
        # 合并适配器的额外信息
        if self.extra:
            kwargs['extra'].update(self.extra)
            
        return msg, kwargs

def setup_logging(
    log_level: str = "INFO",
    log_dir: str = "logs",
    max_file_size: int = 10 * 1024 * 1024,  # 10MB
    backup_count: int = 5,
    enable_console: bool = True,
    enable_json_format: bool = True
) -> logging.Logger:
    """
    设置日志配置
    
    Args:
        log_level: 日志级别
        log_dir: 日志目录
        max_file_size: 单个日志文件最大大小（字节）
        backup_count: 保留的日志文件备份数
        enable_console: 是否启用控制台输出
        enable_json_format: 是否使用JSON格式
    
    Returns:
        配置好的日志记录器
    """
    # 创建日志目录
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)
    
    # 获取根日志记录器
    root_logger = logging.getLogger("sanctions_monitor")
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # 清除现有处理器
    root_logger.handlers.clear()
    
    # 选择格式化器
    if enable_json_format:
        formatter = JSONFormatter()
    else:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(module)s:%(funcName)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    
    # 文件处理器 - 应用日志
    app_handler = logging.handlers.RotatingFileHandler(
        log_path / "app.log",
        maxBytes=max_file_size,
        backupCount=backup_count,
        encoding='utf-8'
    )
    app_handler.setLevel(logging.INFO)
    app_handler.setFormatter(formatter)
    root_logger.addHandler(app_handler)
    
    # 文件处理器 - 错误日志
    error_handler = logging.handlers.RotatingFileHandler(
        log_path / "error.log",
        maxBytes=max_file_size,
        backupCount=backup_count,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    root_logger.addHandler(error_handler)
    
    # 文件处理器 - 性能日志
    perf_handler = logging.handlers.RotatingFileHandler(
        log_path / "performance.log",
        maxBytes=max_file_size,
        backupCount=backup_count,
        encoding='utf-8'
    )
    perf_handler.setLevel(logging.DEBUG)
    perf_handler.setFormatter(formatter)
    
    # 性能日志器
    perf_logger = logging.getLogger("sanctions_monitor.performance")
    perf_logger.addHandler(perf_handler)
    perf_logger.setLevel(logging.DEBUG)
    perf_logger.propagate = False
    
    # 控制台处理器
    if enable_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, log_level.upper()))
        
        # 控制台使用简单格式
        console_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(name)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
    
    return root_logger

class ErrorHandler:
    """错误处理器"""
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        self.logger = logger or logging.getLogger("sanctions_monitor.error")
        
    def handle_exception(self, exc: Exception, context: Dict[str, Any] = None) -> None:
        """处理异常"""
        error_data = {
            "error_type": type(exc).__name__,
            "error_message": str(exc),
            "traceback": traceback.format_exc(),
            "context": context or {}
        }
        
        self.logger.error(
            f"Exception occurred: {type(exc).__name__}: {str(exc)}",
            extra={"extra_fields": error_data}
        )
    
    def handle_async_exception(self, loop, context):
        """处理异步异常"""
        exception = context.get('exception')
        if exception:
            self.handle_exception(exception, context)
        else:
            self.logger.error(
                f"Async exception: {context.get('message', 'Unknown error')}",
                extra={"extra_fields": context}
            )

# 错误处理装饰器
def handle_errors(logger: Optional[logging.Logger] = None, 
                 reraise: bool = False,
                 default_return: Any = None):
    """
    错误处理装饰器
    
    Args:
        logger: 日志记录器
        reraise: 是否重新抛出异常
        default_return: 异常时的默认返回值
    """
    def decorator(func):
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            error_logger = logger or logging.getLogger("sanctions_monitor.error")
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                error_handler = ErrorHandler(error_logger)
                context = {
                    "function": func.__name__,
                    "args": str(args)[:500],  # 限制长度
                    "kwargs": str(kwargs)[:500]
                }
                error_handler.handle_exception(e, context)
                
                if reraise:
                    raise
                return default_return
                
        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            error_logger = logger or logging.getLogger("sanctions_monitor.error")
            try:
                return func(*args, **kwargs)
            except Exception as e:
                error_handler = ErrorHandler(error_logger)
                context = {
                    "function": func.__name__,
                    "args": str(args)[:500],
                    "kwargs": str(kwargs)[:500]
                }
                error_handler.handle_exception(e, context)
                
                if reraise:
                    raise
                return default_return
        
        import asyncio
        return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
    
    return decorator

@contextmanager
def log_context(logger: logging.Logger, **context_fields):
    """日志上下文管理器"""
    adapted_logger = CustomLoggerAdapter(logger, context_fields)
    try:
        yield adapted_logger
    except Exception as e:
        adapted_logger.error(f"Exception in context: {e}", exc_info=True)
        raise

class StructuredLogger:
    """结构化日志记录器"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(f"sanctions_monitor.{name}")
        
    def log_event(self, event_type: str, message: str, 
                  level: int = logging.INFO, **extra_fields):
        """记录结构化事件"""
        event_data = {
            "event_type": event_type,
            "timestamp": datetime.now().isoformat(),
            **extra_fields
        }
        
        self.logger.log(
            level, 
            message,
            extra={"extra_fields": event_data}
        )
    
    def log_api_request(self, method: str, endpoint: str, 
                       status_code: int, response_time_ms: float,
                       user_id: str = None):
        """记录API请求"""
        self.log_event(
            "api_request",
            f"{method} {endpoint} - {status_code}",
            method=method,
            endpoint=endpoint,
            status_code=status_code,
            response_time_ms=response_time_ms,
            user_id=user_id
        )
    
    def log_data_collection(self, source: str, count: int, 
                           duration_seconds: float, success: bool):
        """记录数据收集事件"""
        self.log_event(
            "data_collection",
            f"Collected {count} items from {source}",
            source=source,
            count=count,
            duration_seconds=duration_seconds,
            success=success
        )
    
    def log_analysis_result(self, text_length: int, risk_score: float,
                          processing_time_ms: float):
        """记录分析结果"""
        self.log_event(
            "analysis_result",
            f"Analyzed text (length: {text_length}), risk score: {risk_score}",
            text_length=text_length,
            risk_score=risk_score,
            processing_time_ms=processing_time_ms
        )
    
    def log_alert_triggered(self, alert_id: str, level: str, 
                          entity_name: str, risk_score: float):
        """记录预警触发"""
        self.log_event(
            "alert_triggered",
            f"Alert {alert_id} triggered for {entity_name}",
            level=logging.WARNING if level == "medium" else logging.ERROR,
            alert_id=alert_id,
            level=level,
            entity_name=entity_name,
            risk_score=risk_score
        )

# 性能日志记录
def log_performance(operation: str):
    """性能日志装饰器"""
    def decorator(func):
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            perf_logger = logging.getLogger("sanctions_monitor.performance")
            start_time = datetime.now()
            
            try:
                result = await func(*args, **kwargs)
                end_time = datetime.now()
                duration = (end_time - start_time).total_seconds() * 1000
                
                perf_logger.info(
                    f"Performance: {operation} completed in {duration:.2f}ms",
                    extra={
                        "extra_fields": {
                            "operation": operation,
                            "function": func.__name__,
                            "duration_ms": duration,
                            "success": True,
                            "start_time": start_time.isoformat(),
                            "end_time": end_time.isoformat()
                        }
                    }
                )
                
                return result
                
            except Exception as e:
                end_time = datetime.now()
                duration = (end_time - start_time).total_seconds() * 1000
                
                perf_logger.error(
                    f"Performance: {operation} failed after {duration:.2f}ms - {e}",
                    extra={
                        "extra_fields": {
                            "operation": operation,
                            "function": func.__name__,
                            "duration_ms": duration,
                            "success": False,
                            "error": str(e),
                            "start_time": start_time.isoformat(),
                            "end_time": end_time.isoformat()
                        }
                    }
                )
                raise
                
        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            perf_logger = logging.getLogger("sanctions_monitor.performance")
            start_time = datetime.now()
            
            try:
                result = func(*args, **kwargs)
                end_time = datetime.now()
                duration = (end_time - start_time).total_seconds() * 1000
                
                perf_logger.info(
                    f"Performance: {operation} completed in {duration:.2f}ms",
                    extra={
                        "extra_fields": {
                            "operation": operation,
                            "function": func.__name__,
                            "duration_ms": duration,
                            "success": True
                        }
                    }
                )
                
                return result
                
            except Exception as e:
                end_time = datetime.now()
                duration = (end_time - start_time).total_seconds() * 1000
                
                perf_logger.error(
                    f"Performance: {operation} failed after {duration:.2f}ms - {e}",
                    extra={
                        "extra_fields": {
                            "operation": operation,
                            "function": func.__name__,
                            "duration_ms": duration,
                            "success": False,
                            "error": str(e)
                        }
                    }
                )
                raise
        
        import asyncio
        return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
    
    return decorator

# 全局日志记录器实例
main_logger = setup_logging()
structured_logger = StructuredLogger("main")
error_handler = ErrorHandler()

# 设置全局异常处理
def setup_global_exception_handling():
    """设置全局异常处理"""
    import asyncio
    
    # 处理未捕获的异步异常
    loop = asyncio.get_event_loop()
    loop.set_exception_handler(error_handler.handle_async_exception)
    
    # 处理未捕获的同步异常
    def handle_exception(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
            
        error_handler.handle_exception(
            exc_value,
            {
                "exc_type": exc_type.__name__,
                "traceback": traceback.format_exception(exc_type, exc_value, exc_traceback)
            }
        )
    
    sys.excepthook = handle_exception

# 使用示例
if __name__ == "__main__":
    # 设置日志
    logger = setup_logging(log_level="DEBUG")
    
    # 使用结构化日志
    structured_logger.log_event("system_start", "Application started", version="1.0.0")
    
    # 测试错误处理
    @handle_errors(logger, reraise=False, default_return="error occurred")
    def test_function():
        raise ValueError("Test error")
    
    result = test_function()
    print(f"Result: {result}")
    
    # 测试性能日志
    @log_performance("test_operation")
    def slow_operation():
        import time
        time.sleep(0.1)
        return "completed"
    
    result = slow_operation()
    print(f"Operation result: {result}")
    
    logger.info("Logging setup completed successfully")
