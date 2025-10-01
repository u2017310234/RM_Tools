#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工具函数模块
"""

import os
import shutil
from pathlib import Path
from typing import Tuple
from datetime import datetime

def validate_files(old_file: str, new_file: str) -> bool:
    """
    验证输入文件
    
    Args:
        old_file: 旧工作簿文件路径
        new_file: 新工作簿文件路径
        
    Returns:
        bool: 验证成功返回True，失败返回False
    """
    # 检查文件存在性
    if not os.path.exists(old_file):
        print(f"错误: 旧工作簿文件不存在: {old_file}")
        return False
    
    if not os.path.exists(new_file):
        print(f"错误: 新工作簿文件不存在: {new_file}")
        return False
    
    # 检查文件格式
    old_path = Path(old_file)
    new_path = Path(new_file)
    
    supported_extensions = ['.xlsx', '.xlsm', '.et', '.ett']
    
    if old_path.suffix.lower() not in supported_extensions:
        print(f"错误: 不支持的文件格式: {old_path.suffix}")
        print(f"支持的格式: {', '.join(supported_extensions)}")
        return False
    
    if new_path.suffix.lower() not in supported_extensions:
        print(f"错误: 不支持的文件格式: {new_path.suffix}")
        print(f"支持的格式: {', '.join(supported_extensions)}")
        return False
    
    # 检查文件大小（避免处理过大的文件）
    old_size = os.path.getsize(old_file)
    new_size = os.path.getsize(new_file)
    
    max_size = 100 * 1024 * 1024  # 100MB
    
    if old_size > max_size:
        print(f"警告: 旧工作簿文件过大 ({old_size / 1024 / 1024:.1f}MB)，可能影响处理速度")
    
    if new_size > max_size:
        print(f"警告: 新工作簿文件过大 ({new_size / 1024 / 1024:.1f}MB)，可能影响处理速度")
    
    print("文件验证通过")
    return True

def create_backup(file_path: str, backup_dir: str = None) -> str:
    """
    创建文件备份
    
    Args:
        file_path: 要备份的文件路径
        backup_dir: 备份目录，如果为None则在原文件目录下创建backup子目录
        
    Returns:
        str: 备份文件路径
    """
    source_path = Path(file_path)
    
    if backup_dir is None:
        backup_dir = source_path.parent / "backup"
    else:
        backup_dir = Path(backup_dir)
    
    # 创建备份目录
    backup_dir.mkdir(exist_ok=True)
    
    # 生成备份文件名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_name = f"{source_path.stem}_backup_{timestamp}{source_path.suffix}"
    backup_path = backup_dir / backup_name
    
    # 复制文件
    shutil.copy2(file_path, backup_path)
    
    return str(backup_path)

def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小
    
    Args:
        size_bytes: 文件大小（字节）
        
    Returns:
        str: 格式化后的文件大小字符串
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / 1024 / 1024:.1f} MB"
    else:
        return f"{size_bytes / 1024 / 1024 / 1024:.1f} GB"

def get_file_info(file_path: str) -> dict:
    """
    获取文件信息
    
    Args:
        file_path: 文件路径
        
    Returns:
        dict: 文件信息字典
    """
    path = Path(file_path)
    stat = path.stat()
    
    return {
        'name': path.name,
        'size': stat.st_size,
        'size_formatted': format_file_size(stat.st_size),
        'modified_time': datetime.fromtimestamp(stat.st_mtime),
        'extension': path.suffix.lower()
    }

def sanitize_filename(filename: str) -> str:
    """
    清理文件名，移除不安全字符
    
    Args:
        filename: 原始文件名
        
    Returns:
        str: 清理后的文件名
    """
    # 移除或替换不安全字符
    unsafe_chars = ['<', '>', ':', '"', '|', '?', '*', '/', '\\']
    safe_filename = filename
    
    for char in unsafe_chars:
        safe_filename = safe_filename.replace(char, '_')
    
    # 移除前后空格
    safe_filename = safe_filename.strip()
    
    # 确保文件名不为空
    if not safe_filename:
        safe_filename = "unnamed_file"
    
    return safe_filename

def ensure_directory(dir_path: str) -> Path:
    """
    确保目录存在，如果不存在则创建
    
    Args:
        dir_path: 目录路径
        
    Returns:
        Path: 目录路径对象
    """
    path = Path(dir_path)
    path.mkdir(parents=True, exist_ok=True)
    return path

def get_relative_path(file_path: str, base_path: str) -> str:
    """
    获取相对路径
    
    Args:
        file_path: 文件路径
        base_path: 基础路径
        
    Returns:
        str: 相对路径
    """
    try:
        return str(Path(file_path).relative_to(Path(base_path)))
    except ValueError:
        return str(Path(file_path))

def is_excel_file(file_path: str) -> bool:
    """
    判断是否为Excel文件
    
    Args:
        file_path: 文件路径
        
    Returns:
        bool: 是Excel文件返回True，否则返回False
    """
    excel_extensions = ['.xlsx', '.xlsm', '.xls', '.et', '.ett']
    return Path(file_path).suffix.lower() in excel_extensions

def get_temp_dir() -> Path:
    """
    获取临时目录
    
    Returns:
        Path: 临时目录路径
    """
    import tempfile
    temp_dir = Path(tempfile.gettempdir()) / "excel_workbook_diff"
    temp_dir.mkdir(exist_ok=True)
    return temp_dir

def cleanup_temp_files(temp_dir: Path):
    """
    清理临时文件
    
    Args:
        temp_dir: 临时目录路径
    """
    try:
        if temp_dir.exists() and temp_dir.is_dir():
            shutil.rmtree(temp_dir)
    except Exception as e:
        print(f"清理临时文件失败: {e}")
