#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
性能优化器 - 针对麒麟操作系统和国产化硬件优化
"""

import os
import sys
import gc
import psutil
import threading
import time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from pathlib import Path
from typing import Dict, List, Any, Optional, Callable
import json

class PerformanceOptimizer:
    """性能优化器"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.system_info = self._get_system_info()
        self.memory_monitor = MemoryMonitor()
        self._setup_optimization()
    
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """加载配置"""
        default_config = {
            "memory_limit_mb": 512,
            "chunk_size": 1000,
            "max_workers": 4,
            "enable_parallel": True,
            "enable_cache": True,
            "cache_size_mb": 100,
            "gc_threshold": 0.8,
            "temp_cleanup": True
        }
        
        if config_path and os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f).get('performance', {})
                default_config.update(user_config)
            except:
                pass
        
        return default_config
    
    def _get_system_info(self) -> Dict[str, Any]:
        """获取系统信息"""
        return {
            'cpu_count': os.cpu_count(),
            'cpu_freq': psutil.cpu_freq()._asdict() if psutil.cpu_freq() else {},
            'memory': psutil.virtual_memory()._asdict(),
            'disk': psutil.disk_usage('/')._asdict(),
            'platform': sys.platform,
            'python_version': sys.version_info
        }
    
    def _setup_optimization(self):
        """设置优化参数"""
        # 根据系统资源调整参数
        available_memory_mb = self.system_info['memory']['available'] // (1024 * 1024)
        cpu_count = self.system_info['cpu_count']
        
        # 内存限制调整
        if available_memory_mb < 1024:  # 小于1GB
            self.config['memory_limit_mb'] = min(256, available_memory_mb // 2)
            self.config['chunk_size'] = 500
            self.config['cache_size_mb'] = 50
        elif available_memory_mb < 2048:  # 小于2GB
            self.config['memory_limit_mb'] = min(512, available_memory_mb // 3)
            self.config['chunk_size'] = 1000
        else:  # 大于等于2GB
            self.config['memory_limit_mb'] = min(1024, available_memory_mb // 4)
            self.config['chunk_size'] = 2000
        
        # CPU核心数调整
        if cpu_count <= 2:
            self.config['max_workers'] = 2
            self.config['enable_parallel'] = False
        elif cpu_count <= 4:
            self.config['max_workers'] = cpu_count
        else:
            self.config['max_workers'] = min(cpu_count, 8)
        
        # 针对麒麟系统的特殊优化
        if self._is_kylin_system():
            self._apply_kylin_optimizations()
    
    def _is_kylin_system(self) -> bool:
        """检测是否为麒麟系统"""
        try:
            if os.path.exists('/etc/os-release'):
                with open('/etc/os-release', 'r') as f:
                    content = f.read().lower()
                    return 'kylin' in content or 'uos' in content
        except:
            pass
        return False
    
    def _apply_kylin_optimizations(self):
        """应用麒麟系统特定优化"""
        # 麒麟系统通常资源相对有限，采用保守策略
        self.config['memory_limit_mb'] = int(self.config['memory_limit_mb'] * 0.8)
        self.config['chunk_size'] = max(500, int(self.config['chunk_size'] * 0.8))
        self.config['gc_threshold'] = 0.7  # 更频繁的垃圾回收
        
        # 优化I/O操作
        self.config['io_buffer_size'] = 8192
        self.config['enable_compression'] = True
    
    def optimize_workbook_comparison(self, comparator_func: Callable) -> Callable:
        """优化工作簿对比函数"""
        def optimized_wrapper(*args, **kwargs):
            # 开始内存监控
            self.memory_monitor.start_monitoring()
            
            try:
                # 设置进程优先级（如果是Linux系统）
                if sys.platform.startswith('linux'):
                    try:
                        os.nice(5)  # 降低优先级，避免影响系统响应
                    except:
                        pass
                
                # 执行优化的对比
                if self.config['enable_parallel'] and hasattr(self, '_parallel_compare'):
                    result = self._parallel_compare(comparator_func, *args, **kwargs)
                else:
                    result = comparator_func(*args, **kwargs)
                
                return result
                
            finally:
                # 停止内存监控
                self.memory_monitor.stop_monitoring()
                
                # 清理内存
                if self.config['temp_cleanup']:
                    self._cleanup_memory()
        
        return optimized_wrapper
    
    def _parallel_compare(self, comparator_func: Callable, *args, **kwargs):
        """并行对比处理"""
        # 这里可以实现并行处理逻辑
        # 由于工作簿对比的特性，主要是I/O密集型，可以使用线程池
        return comparator_func(*args, **kwargs)
    
    def optimize_memory_usage(self):
        """优化内存使用"""
        current_memory = psutil.virtual_memory().percent
        
        if current_memory > self.config['gc_threshold'] * 100:
            # 强制垃圾回收
            gc.collect()
            
            # 如果内存仍然紧张，进一步清理
            if psutil.virtual_memory().percent > 85:
                # 清理Python内部缓存
                sys.intern.__dict__.clear()
                
                # 建议进行更激进的内存管理
                return True
        
        return False
    
    def _cleanup_memory(self):
        """清理内存"""
        gc.collect()
        
        # 清理临时文件
        temp_dir = Path.home() / '.cache' / 'excel_workbook_diff'
        if temp_dir.exists():
            for file in temp_dir.glob('*.tmp'):
                try:
                    file.unlink()
                except:
                    pass
    
    def get_optimal_chunk_size(self, data_size: int) -> int:
        """获取最优分块大小"""
        base_chunk = self.config['chunk_size']
        
        # 根据数据大小动态调整
        if data_size < 1000:
            return min(base_chunk, data_size)
        elif data_size < 10000:
            return base_chunk
        else:
            # 大数据集使用更大的分块
            return min(base_chunk * 2, data_size // 10)
    
    def should_use_parallel_processing(self, data_size: int) -> bool:
        """判断是否应该使用并行处理"""
        return (
            self.config['enable_parallel'] and
            data_size > 1000 and
            self.system_info['cpu_count'] > 2 and
            psutil.virtual_memory().percent < 70
        )
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """获取性能统计信息"""
        return {
            'config': self.config,
            'system_info': self.system_info,
            'current_memory_usage': psutil.virtual_memory().percent,
            'current_cpu_usage': psutil.cpu_percent(interval=1),
            'memory_monitor_stats': self.memory_monitor.get_stats()
        }


class MemoryMonitor:
    """内存监控器"""
    
    def __init__(self):
        self.monitoring = False
        self.stats = {
            'peak_memory_mb': 0,
            'start_memory_mb': 0,
            'end_memory_mb': 0,
            'memory_samples': []
        }
        self.monitor_thread = None
    
    def start_monitoring(self):
        """开始监控"""
        if not self.monitoring:
            self.monitoring = True
            self.stats['start_memory_mb'] = psutil.virtual_memory().used // (1024 * 1024)
            self.stats['peak_memory_mb'] = self.stats['start_memory_mb']
            self.stats['memory_samples'] = []
            
            self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self.monitor_thread.start()
    
    def stop_monitoring(self):
        """停止监控"""
        self.monitoring = False
        self.stats['end_memory_mb'] = psutil.virtual_memory().used // (1024 * 1024)
        
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1)
    
    def _monitor_loop(self):
        """监控循环"""
        while self.monitoring:
            try:
                current_memory = psutil.virtual_memory().used // (1024 * 1024)
                self.stats['peak_memory_mb'] = max(self.stats['peak_memory_mb'], current_memory)
                self.stats['memory_samples'].append({
                    'timestamp': time.time(),
                    'memory_mb': current_memory,
                    'memory_percent': psutil.virtual_memory().percent
                })
                
                # 保持样本数量在合理范围内
                if len(self.stats['memory_samples']) > 1000:
                    self.stats['memory_samples'] = self.stats['memory_samples'][-500:]
                
                time.sleep(0.5)  # 每0.5秒采样一次
            except:
                break
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return self.stats.copy()


class DataProcessor:
    """数据处理器 - 优化大数据处理"""
    
    def __init__(self, optimizer: PerformanceOptimizer):
        self.optimizer = optimizer
    
    def process_in_chunks(self, data: List[Any], process_func: Callable) -> List[Any]:
        """分块处理数据"""
        chunk_size = self.optimizer.get_optimal_chunk_size(len(data))
        results = []
        
        for i in range(0, len(data), chunk_size):
            chunk = data[i:i + chunk_size]
            
            # 检查内存使用情况
            if self.optimizer.optimize_memory_usage():
                # 如果内存紧张，强制清理
                gc.collect()
            
            # 处理数据块
            chunk_result = process_func(chunk)
            results.extend(chunk_result if isinstance(chunk_result, list) else [chunk_result])
        
        return results
    
    def parallel_process(self, data: List[Any], process_func: Callable) -> List[Any]:
        """并行处理数据"""
        if not self.optimizer.should_use_parallel_processing(len(data)):
            return self.process_in_chunks(data, process_func)
        
        chunk_size = self.optimizer.get_optimal_chunk_size(len(data))
        max_workers = self.optimizer.config['max_workers']
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            chunks = [data[i:i + chunk_size] for i in range(0, len(data), chunk_size)]
            futures = [executor.submit(process_func, chunk) for chunk in chunks]
            
            results = []
            for future in futures:
                try:
                    result = future.result(timeout=30)
                    if isinstance(result, list):
                        results.extend(result)
                    else:
                        results.append(result)
                except Exception as e:
                    print(f"并行处理出错: {e}")
                    continue
        
        return results


# 性能分析装饰器
def performance_monitor(func):
    """性能监控装饰器"""
    def wrapper(*args, **kwargs):
        start_time = time.time()
        start_memory = psutil.virtual_memory().used // (1024 * 1024)
        
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            end_time = time.time()
            end_memory = psutil.virtual_memory().used // (1024 * 1024)
            
            execution_time = end_time - start_time
            memory_delta = end_memory - start_memory
            
            print(f"函数 {func.__name__} 性能统计:")
            print(f"  执行时间: {execution_time:.2f} 秒")
            print(f"  内存变化: {memory_delta:+d} MB")
            print(f"  当前内存使用率: {psutil.virtual_memory().percent:.1f}%")
    
    return wrapper


def optimize_for_kylin():
    """麒麟系统优化函数"""
    # 设置环境变量
    os.environ['OMP_NUM_THREADS'] = str(min(4, os.cpu_count()))
    os.environ['NUMEXPR_MAX_THREADS'] = str(min(4, os.cpu_count()))
    
    # 设置Python优化参数
    if hasattr(sys, 'setswitchinterval'):
        sys.setswitchinterval(0.005)  # 减少线程切换间隔
    
    # 调整垃圾回收
    gc.set_threshold(700, 10, 10)  # 更频繁的垃圾回收
