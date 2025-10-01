# Excel/WPS 工作簿差异对比工具 - 麒麟系统部署指南

## 概述

本工具专门为麒麟操作系统进行了深度优化，同时兼容其他国产化操作系统（如统信UOS）以及主流操作系统。本指南将详细介绍在麒麟系统上的部署和使用方法。

## 系统要求

### 最低要求
- 操作系统：麒麟 V10 SP1 或更高版本
- Python 版本：3.7 或更高
- 内存：512MB 可用内存
- 磁盘空间：100MB 可用空间
- 处理器：任意x86_64或ARM64处理器

### 推荐配置
- 操作系统：麒麟 V10 SP3 桌面版
- Python 版本：3.8 或更高
- 内存：2GB 或更多
- 磁盘空间：1GB 可用空间
- 处理器：多核处理器（4核心或以上）

### 兼容的操作系统
- ✅ 麒麟操作系统 V10 SP1+
- ✅ 统信UOS V20+
- ✅ 深度操作系统 V20+
- ✅ Ubuntu 18.04+
- ✅ CentOS 7+
- ✅ RHEL 7+
- ✅ Windows 10+
- ✅ macOS 10.14+

## 快速安装

### 方法一：自动安装脚本（推荐）

1. 下载安装脚本：
```bash
cd /tmp
wget https://github.com/your-repo/excel_workbook_diff/releases/latest/download/excel_workbook_diff.tar.gz
tar -xzf excel_workbook_diff.tar.gz
cd excel_workbook_diff
```

2. 运行安装脚本：
```bash
chmod +x install_kylin.sh
./install_kylin.sh
```

安装脚本将自动：
- 检测操作系统类型和版本
- 安装必要的系统依赖
- 配置Python环境和镜像源
- 安装Python依赖包
- 创建启动脚本和桌面快捷方式
- 运行兼容性测试

### 方法二：手动安装

#### 1. 安装系统依赖

**麒麟系统（基于Debian）：**
```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv python3-dev \
    build-essential libxml2-dev libxslt1-dev zlib1g-dev \
    fonts-wqy-microhei fonts-wqy-zenhei
```

**麒麟系统（基于RHEL）：**
```bash
sudo yum groupinstall -y "Development Tools"
sudo yum install -y python3 python3-pip python3-devel \
    libxml2-devel libxslt-devel zlib-devel \
    wqy-microhei-fonts wqy-zenhei-fonts
```

#### 2. 配置Python镜像源

```bash
mkdir -p ~/.pip
cat > ~/.pip/pip.conf << 'EOF'
[global]
index-url = https://pypi.tuna.tsinghua.edu.cn/simple/
trusted-host = pypi.tuna.tsinghua.edu.cn
timeout = 120

[install]
trusted-host = pypi.tuna.tsinghua.edu.cn
EOF
```

#### 3. 安装Python依赖

```bash
cd excel_workbook_diff
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
```

#### 4. 验证安装

```bash
python3 main.py --check-platform
```

## 使用方法

### 1. 命令行使用

#### 基本用法
```bash
python3 main.py 旧文件.xlsx 新文件.xlsx
```

#### 交互模式
```bash
python3 main.py
```

#### 检查平台兼容性
```bash
python3 main.py --check-platform
```

#### 使用启动脚本
```bash
excel-workbook-diff 旧文件.xlsx 新文件.xlsx
```

### 2. 桌面快捷方式

安装完成后，桌面上会出现"Excel工作簿差异对比工具"快捷方式，双击即可启动交互模式。

### 3. 文件关联

工具支持通过右键菜单对Excel/WPS文件进行对比：
1. 选择两个要对比的文件
2. 右键选择"使用Excel差异对比工具"
3. 查看生成的差异报告

## 功能特性

### 核心功能
- ✅ 支持Excel格式：.xlsx, .xlsm, .xls
- ✅ 支持WPS格式：.et, .ett
- ✅ 自动检测数值差异和公式差异
- ✅ 生成多种格式的差异报告
- ✅ 在工作簿中高亮显示差异

### 报告格式
1. **TXT报告**：纯文本格式，便于存档
2. **Excel报告**：包含Diff表和Report表
3. **高亮工作簿**：在原始数据基础上添加颜色标识

### 高亮颜色说明
- 🟢 浅绿色：数值差异
- 🟡 黄色：公式差异

## 麒麟系统特殊优化

### 1. 性能优化
- 针对麒麟系统硬件特点进行内存管理优化
- 自适应调整处理并发度和内存使用
- 优化I/O操作以提高文件读写速度

### 2. 字体支持
- 自动配置中文字体路径
- 支持文泉驿微米黑、文泉驿正黑等常用字体
- 确保中文内容正确显示

### 3. 文件路径处理
- 支持中文文件名和路径
- 自动处理不同操作系统的路径分隔符
- 验证文件权限和访问性

### 4. 环境变量配置
- 自动设置合适的编码环境
- 配置临时文件目录
- 优化Python运行参数

## 配置说明

### 系统配置文件

配置文件位置：`config/system_config.json`

主要配置项：
```json
{
  "platform": {
    "encoding": {
      "default": "utf-8",
      "fallback": "gbk"
    }
  },
  "performance": {
    "chunk_size": 1000,
    "memory_limit_mb": 512,
    "parallel_processing": true
  },
  "kylin_specific": {
    "temp_directory": "~/.cache/excel_workbook_diff",
    "wps_integration": {
      "enabled": true,
      "search_paths": [
        "/opt/kingsoft/wps-office",
        "/usr/lib/office6"
      ]
    }
  }
}
```

### 性能调优

根据系统资源调整配置：

**低配置系统（<2GB内存）：**
```json
{
  "performance": {
    "memory_limit_mb": 256,
    "chunk_size": 500,
    "parallel_processing": false
  }
}
```

**高配置系统（>4GB内存）：**
```json
{
  "performance": {
    "memory_limit_mb": 1024,
    "chunk_size": 2000,
    "parallel_processing": true,
    "max_workers": 6
  }
}
```

## 故障排除

### 常见问题

#### 1. Python版本不兼容
**症状**：运行时提示Python版本过低
**解决方案**：
```bash
# 检查Python版本
python3 --version

# 如果版本低于3.7，升级Python
sudo apt update && sudo apt install python3.8
```

#### 2. 依赖包安装失败
**症状**：pip安装过程中出现编译错误
**解决方案**：
```bash
# 安装编译工具
sudo apt install build-essential python3-dev

# 使用预编译包
python3 -m pip install --only-binary=all -r requirements.txt
```

#### 3. 中文字符显示异常
**症状**：报告中中文字符乱码
**解决方案**：
```bash
# 安装中文字体
sudo apt install fonts-wqy-microhei fonts-wqy-zenhei

# 设置环境变量
export LANG=zh_CN.UTF-8
export LC_ALL=zh_CN.UTF-8
```

#### 4. 文件权限错误
**症状**：无法读取或写入文件
**解决方案**：
```bash
# 检查文件权限
ls -la /path/to/file

# 修改权限（如果需要）
chmod 644 /path/to/file
```

#### 5. WPS Office集成问题
**症状**：无法检测到WPS Office
**解决方案**：
```bash
# 手动指定WPS路径
export WPS_OFFICE_PATH=/opt/kingsoft/wps-office

# 或安装WPS Office
sudo apt install wps-office  # 如果软件源中有
```

### 日志调试

启用详细日志：
```bash
export EXCEL_DIFF_DEBUG=1
python3 main.py --verbose 旧文件.xlsx 新文件.xlsx
```

查看日志文件：
```bash
tail -f ~/.local/share/excel_workbook_diff/logs/excel_workbook_diff.log
```

### 性能监控

查看性能统计：
```bash
python3 main.py --performance-stats 旧文件.xlsx 新文件.xlsx
```

## 高级用法

### 批量处理

创建批处理脚本：
```bash
#!/bin/bash
# batch_compare.sh

for old_file in old_files/*.xlsx; do
    filename=$(basename "$old_file")
    new_file="new_files/$filename"
    
    if [ -f "$new_file" ]; then
        echo "对比: $filename"
        python3 main.py "$old_file" "$new_file"
    fi
done
```

### API集成

```python
from main import WorkbookComparator
from report_generator import ReportGenerator

# 编程方式调用
comparator = WorkbookComparator("old.xlsx", "new.xlsx")
differences = comparator.compare()

report_gen = ReportGenerator("old.xlsx", "new.xlsx", differences)
report_gen.generate_all_reports("./reports")
```

### 自定义配置

```python
# 创建自定义配置
config = {
    "comparison": {
        "ignore_empty_cells": True,
        "precision_digits": 2
    },
    "output": {
        "highlight_colors": {
            "value_diff": "#FFE4E1",
            "formula_diff": "#E0E0E0"
        }
    }
}

# 使用自定义配置
comparator = WorkbookComparator("old.xlsx", "new.xlsx", config=config)
```

## 安全考虑

### 文件安全
- 工具只读取输入文件，不会修改原始文件
- 生成的报告文件存储在安全目录
- 支持临时文件自动清理

### 数据隐私
- 所有处理都在本地进行，无网络传输
- 不收集任何用户数据
- 支持敏感数据处理模式

### 系统安全
- 验证文件路径，防止路径遍历攻击
- 限制文件大小，防止资源耗尽
- 运行时权限最小化

## 维护和更新

### 定期维护
```bash
# 清理临时文件
rm -rf ~/.cache/excel_workbook_diff/

# 更新依赖包
python3 -m pip install --upgrade -r requirements.txt

# 检查系统兼容性
python3 main.py --check-platform
```

### 版本更新
```bash
# 检查新版本
curl -s https://api.github.com/repos/your-repo/excel_workbook_diff/releases/latest

# 下载新版本
wget https://github.com/your-repo/excel_workbook_diff/releases/latest/download/excel_workbook_diff.tar.gz
```

## 技术支持

### 获取帮助
- 在线文档：https://docs.example.com/excel-workbook-diff
- 问题反馈：https://github.com/your-repo/excel_workbook_diff/issues
- 社区支持：https://forum.example.com

### 报告问题

报告问题时请提供：
1. 操作系统版本和架构
2. Python版本
3. 错误信息和日志
4. 问题复现步骤
5. 示例文件（如果可能）

### 贡献代码

欢迎贡献代码：
1. Fork项目仓库
2. 创建功能分支
3. 提交Pull Request
4. 通过代码审查

## 许可证

本项目采用MIT许可证，详见LICENSE文件。

## 更新历史

### v1.0.0 (2024-12-24)
- ✅ 完全支持麒麟操作系统
- ✅ 实现基本的工作簿差异对比功能
- ✅ 支持多种报告格式
- ✅ 优化性能和内存使用
- ✅ 添加WPS Office集成
- ✅ 创建安装脚本和部署指南

---

如需更多帮助，请参考项目README.md文件或联系技术支持团队。
