#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
平台适配器 - 支持麒麟操作系统及其他国产化环境
"""

import os
import sys
import platform
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple, Optional

class PlatformAdapter:
    """平台适配器"""
    
    def __init__(self):
        self.platform_info = self._detect_platform()
        self.is_kylin = self._is_kylin_os()
        self.is_uos = self._is_uos()
        self.is_domestic = self.is_kylin or self.is_uos
        
    def _detect_platform(self) -> Dict[str, str]:
        """检测平台信息"""
        info = {
            'system': platform.system(),
            'release': platform.release(),
            'version': platform.version(),
            'machine': platform.machine(),
            'processor': platform.processor(),
            'architecture': platform.architecture()[0],
            'python_version': sys.version
        }
        
        # 检测发行版信息
        try:
            if os.path.exists('/etc/os-release'):
                with open('/etc/os-release', 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.startswith('NAME='):
                            info['distro_name'] = line.split('=')[1].strip().strip('"')
                        elif line.startswith('VERSION='):
                            info['distro_version'] = line.split('=')[1].strip().strip('"')
                        elif line.startswith('ID='):
                            info['distro_id'] = line.split('=')[1].strip().strip('"')
        except:
            pass
            
        return info
    
    def _is_kylin_os(self) -> bool:
        """检测是否为麒麟操作系统"""
        # 检测多种麒麟系统标识
        kylin_indicators = [
            'kylin' in self.platform_info.get('distro_name', '').lower(),
            'kylin' in self.platform_info.get('distro_id', '').lower(),
            os.path.exists('/etc/kylin-release'),
            os.path.exists('/usr/bin/kylin-system-info'),
            'kylin' in self.platform_info.get('version', '').lower()
        ]
        
        return any(kylin_indicators)
    
    def _is_uos(self) -> bool:
        """检测是否为统信UOS系统"""
        uos_indicators = [
            'uos' in self.platform_info.get('distro_name', '').lower(),
            'deepin' in self.platform_info.get('distro_name', '').lower(),
            'uos' in self.platform_info.get('distro_id', '').lower(),
            os.path.exists('/etc/uos-release')
        ]
        
        return any(uos_indicators)
    
    def get_system_info(self) -> Dict[str, any]:
        """获取系统信息"""
        return {
            'platform_info': self.platform_info,
            'is_kylin': self.is_kylin,
            'is_uos': self.is_uos,
            'is_domestic': self.is_domestic,
            'python_path': sys.executable,
            'working_directory': os.getcwd()
        }
    
    def get_compatible_python_packages(self) -> List[str]:
        """获取兼容的Python包列表"""
        base_packages = [
            'openpyxl==3.1.2',
            'pathlib',
            'typing'
        ]
        
        # 国产化环境可能需要特殊处理的包
        if self.is_domestic:
            # 使用国内镜像源兼容的版本
            domestic_packages = [
                'xlrd==2.0.1',  # 支持老版本Excel文件
                'xlwt==1.3.0',  # 写入.xls文件
                'python-dateutil==2.8.2',
                'six==1.16.0'
            ]
            base_packages.extend(domestic_packages)
        
        return base_packages
    
    def get_encoding_settings(self) -> Dict[str, str]:
        """获取编码设置"""
        if self.is_domestic:
            # 国产化系统通常使用UTF-8，但可能存在GBK环境
            return {
                'file_encoding': 'utf-8',
                'console_encoding': 'utf-8',
                'fallback_encoding': 'gbk',
                'locale': 'zh_CN.UTF-8'
            }
        else:
            return {
                'file_encoding': 'utf-8',
                'console_encoding': 'utf-8',
                'fallback_encoding': 'latin-1',
                'locale': 'C.UTF-8'
            }
    
    def get_file_path_separator(self) -> str:
        """获取文件路径分隔符"""
        return os.sep
    
    def normalize_file_path(self, file_path: str) -> str:
        """标准化文件路径"""
        # 处理Windows风格路径在Linux上的兼容性
        if self.platform_info['system'] != 'Windows':
            file_path = file_path.replace('\\', '/')
        
        return os.path.normpath(file_path)
    
    def check_wps_office_installation(self) -> Dict[str, any]:
        """检查WPS Office安装情况"""
        wps_info = {
            'installed': False,
            'version': None,
            'installation_path': None,
            'executable_paths': {}
        }
        
        # 常见的WPS安装路径
        wps_paths = [
            '/opt/kingsoft/wps-office',
            '/usr/lib/office6',
            '/opt/wps-office',
            '/usr/local/wps-office'
        ]
        
        # 常见的可执行文件
        executables = {
            'wps': ['wps', 'et', 'wpp'],  # 表格、文字、演示
            'et': ['et'],  # WPS表格
            'wpp': ['wpp'],  # WPS演示
            'wpspdf': ['wpspdf']  # WPS PDF
        }
        
        for path in wps_paths:
            if os.path.exists(path):
                wps_info['installed'] = True
                wps_info['installation_path'] = path
                
                # 查找可执行文件
                for exec_type, exec_names in executables.items():
                    for exec_name in exec_names:
                        exec_path = os.path.join(path, 'office6', exec_name)
                        if os.path.exists(exec_path):
                            wps_info['executable_paths'][exec_type] = exec_path
                break
        
        # 尝试通过命令行检查
        if not wps_info['installed']:
            try:
                result = subprocess.run(['which', 'et'], 
                                      capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    wps_info['installed'] = True
                    wps_info['executable_paths']['et'] = result.stdout.strip()
            except:
                pass
        
        return wps_info
    
    def get_temp_directory(self) -> Path:
        """获取临时目录"""
        import tempfile
        
        temp_base = tempfile.gettempdir()
        
        # 国产化系统可能对临时目录有特殊要求
        if self.is_domestic:
            # 优先使用用户目录下的临时文件夹
            user_temp = Path.home() / '.cache' / 'excel_workbook_diff'
            user_temp.mkdir(parents=True, exist_ok=True)
            return user_temp
        
        temp_dir = Path(temp_base) / 'excel_workbook_diff'
        temp_dir.mkdir(parents=True, exist_ok=True)
        return temp_dir
    
    def setup_environment(self) -> bool:
        """设置环境变量和配置"""
        try:
            encoding_settings = self.get_encoding_settings()
            
            # 设置语言环境
            os.environ['LANG'] = encoding_settings['locale']
            os.environ['LC_ALL'] = encoding_settings['locale']
            
            # Python编码设置
            if 'PYTHONIOENCODING' not in os.environ:
                os.environ['PYTHONIOENCODING'] = encoding_settings['file_encoding']
            
            # 国产化系统特殊设置
            if self.is_domestic:
                # 设置字体路径（避免字体显示问题）
                font_paths = [
                    '/usr/share/fonts',
                    '/usr/local/share/fonts',
                    '/opt/kingsoft/wps-office/office6/fonts'
                ]
                
                existing_paths = [p for p in font_paths if os.path.exists(p)]
                if existing_paths:
                    os.environ['FONTCONFIG_PATH'] = ':'.join(existing_paths)
            
            return True
            
        except Exception as e:
            print(f"环境设置警告: {e}")
            return False
    
    def validate_file_permissions(self, file_path: str) -> bool:
        """验证文件权限"""
        try:
            path = Path(file_path)
            
            # 检查文件是否存在
            if not path.exists():
                return False
            
            # 检查读取权限
            if not os.access(file_path, os.R_OK):
                return False
            
            # 如果是目录，检查写入权限
            if path.is_dir():
                return os.access(file_path, os.W_OK)
            
            # 检查文件所在目录的写入权限（用于创建报告）
            parent_dir = path.parent
            return os.access(parent_dir, os.W_OK)
            
        except Exception:
            return False
    
    def create_desktop_shortcut(self, script_path: str) -> bool:
        """创建桌面快捷方式（适配国产化桌面环境）"""
        try:
            desktop_path = Path.home() / 'Desktop'
            if not desktop_path.exists():
                desktop_path = Path.home() / '桌面'  # 中文桌面文件夹
            
            if not desktop_path.exists():
                return False
            
            shortcut_content = f"""[Desktop Entry]
Version=1.0
Type=Application
Name=Excel工作簿差异对比工具
Name[en]=Excel Workbook Diff Tool
Comment=对比两个Excel/WPS工作簿的差异
Comment[en]=Compare differences between two Excel/WPS workbooks
Exec=python3 "{script_path}"
Icon=text-x-script
Terminal=true
Categories=Office;Utility;
StartupNotify=false
"""
            
            shortcut_path = desktop_path / 'excel_workbook_diff.desktop'
            with open(shortcut_path, 'w', encoding='utf-8') as f:
                f.write(shortcut_content)
            
            # 设置执行权限
            os.chmod(shortcut_path, 0o755)
            
            return True
            
        except Exception as e:
            print(f"创建桌面快捷方式失败: {e}")
            return False
    
    def print_compatibility_report(self):
        """打印兼容性报告"""
        print("=" * 60)
        print("平台兼容性报告")
        print("=" * 60)
        
        info = self.get_system_info()
        
        print(f"操作系统: {info['platform_info'].get('system', 'Unknown')}")
        print(f"发行版: {info['platform_info'].get('distro_name', 'Unknown')}")
        print(f"版本: {info['platform_info'].get('distro_version', 'Unknown')}")
        print(f"架构: {info['platform_info'].get('architecture', 'Unknown')}")
        
        if self.is_kylin:
            print("✅ 检测到麒麟操作系统 - 完全兼容")
        elif self.is_uos:
            print("✅ 检测到统信UOS系统 - 完全兼容")
        elif info['platform_info']['system'] == 'Linux':
            print("✅ Linux系统 - 兼容")
        elif info['platform_info']['system'] == 'Windows':
            print("✅ Windows系统 - 兼容")
        else:
            print("⚠️  未测试的系统 - 可能兼容")
        
        # WPS Office检查
        wps_info = self.check_wps_office_installation()
        if wps_info['installed']:
            print(f"✅ WPS Office已安装: {wps_info['installation_path']}")
        else:
            print("⚠️  未检测到WPS Office（不影响Excel文件处理）")
        
        print(f"Python版本: {sys.version.split()[0]}")
        print(f"工作目录: {os.getcwd()}")
        
        print("\n推荐的安装包:")
        packages = self.get_compatible_python_packages()
        for package in packages:
            print(f"  - {package}")
        
        print("=" * 60)
