#!/bin/bash
# -*- coding: utf-8 -*-
"""
麒麟操作系统安装脚本
Excel/WPS 工作簿差异对比工具
"""

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 打印带颜色的消息
print_info() {
    echo -e "${CYAN}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${PURPLE}$1${NC}"
}

# 检测操作系统
detect_os() {
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        OS=$ID
        OS_VERSION=$VERSION_ID
        OS_NAME=$NAME
    else
        print_error "无法检测操作系统版本"
        exit 1
    fi
}

# 检测是否为麒麟系统
check_kylin() {
    detect_os
    
    print_header "=== 系统检测 ==="
    echo "操作系统: $OS_NAME"
    echo "版本: $OS_VERSION"
    echo "ID: $OS"
    
    if [[ "$OS" == *"kylin"* ]] || [[ "$OS_NAME" == *"Kylin"* ]] || [[ "$OS_NAME" == *"麒麟"* ]]; then
        print_success "检测到麒麟操作系统，完全兼容！"
        IS_KYLIN=true
    elif [[ "$OS" == *"uos"* ]] || [[ "$OS_NAME" == *"UOS"* ]] || [[ "$OS_NAME" == *"Deepin"* ]]; then
        print_success "检测到统信UOS/深度系统，完全兼容！"
        IS_KYLIN=true
    elif [[ "$OS" == *"ubuntu"* ]] || [[ "$OS" == *"debian"* ]] || [[ "$OS" == *"centos"* ]] || [[ "$OS" == *"rhel"* ]]; then
        print_info "检测到通用Linux系统，兼容运行"
        IS_KYLIN=false
    else
        print_warning "未识别的操作系统，将尝试通用安装方式"
        IS_KYLIN=false
    fi
    echo
}

# 检查Python版本
check_python() {
    print_header "=== Python环境检测 ==="
    
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
        print_success "Python3已安装: $PYTHON_VERSION"
        
        # 检查版本是否满足要求
        PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
        PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
        
        if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 7 ]; then
            print_success "Python版本满足要求 (>=3.7)"
        else
            print_error "Python版本过低，需要Python 3.7或更高版本"
            exit 1
        fi
    else
        print_error "未找到Python3，请先安装Python3"
        exit 1
    fi
    
    # 检查pip
    if command -v pip3 &> /dev/null; then
        print_success "pip3已安装"
    else
        print_warning "pip3未找到，将尝试安装"
        install_pip
    fi
    echo
}

# 安装pip
install_pip() {
    if [ "$IS_KYLIN" = true ]; then
        # 麒麟系统使用apt包管理器
        if command -v apt &> /dev/null; then
            print_info "使用apt安装pip3..."
            sudo apt update
            sudo apt install -y python3-pip
        elif command -v yum &> /dev/null; then
            print_info "使用yum安装pip3..."
            sudo yum install -y python3-pip
        elif command -v dnf &> /dev/null; then
            print_info "使用dnf安装pip3..."
            sudo dnf install -y python3-pip
        fi
    else
        # 通用Linux系统
        if command -v apt &> /dev/null; then
            sudo apt update && sudo apt install -y python3-pip
        elif command -v yum &> /dev/null; then
            sudo yum install -y python3-pip
        elif command -v dnf &> /dev/null; then
            sudo dnf install -y python3-pip
        fi
    fi
}

# 设置Python镜像源
setup_pip_mirror() {
    print_header "=== 配置Python镜像源 ==="
    
    # 创建pip配置目录
    mkdir -p ~/.pip
    
    # 为国产化系统配置国内镜像源
    cat > ~/.pip/pip.conf << EOF
[global]
index-url = https://pypi.tuna.tsinghua.edu.cn/simple/
trusted-host = pypi.tuna.tsinghua.edu.cn
timeout = 120

[install]
trusted-host = pypi.tuna.tsinghua.edu.cn
EOF
    
    print_success "已配置清华大学PyPI镜像源"
    echo
}

# 安装系统依赖
install_system_dependencies() {
    print_header "=== 安装系统依赖包 ==="
    
    if [ "$IS_KYLIN" = true ]; then
        print_info "为麒麟系统安装优化的依赖包..."
        
        if command -v apt &> /dev/null; then
            sudo apt update
            sudo apt install -y \
                python3-dev \
                python3-pip \
                python3-venv \
                build-essential \
                libxml2-dev \
                libxslt1-dev \
                zlib1g-dev \
                libjpeg-dev \
                libpng-dev \
                libfreetype6-dev \
                fonts-wqy-microhei \
                fonts-wqy-zenhei \
                ttf-wqy-microhei \
                ttf-wqy-zenhei
        elif command -v yum &> /dev/null; then
            sudo yum groupinstall -y "Development Tools"
            sudo yum install -y \
                python3-devel \
                python3-pip \
                libxml2-devel \
                libxslt-devel \
                zlib-devel \
                libjpeg-turbo-devel \
                libpng-devel \
                freetype-devel \
                wqy-microhei-fonts \
                wqy-zenhei-fonts
        fi
    else
        print_info "安装通用Linux依赖包..."
        
        if command -v apt &> /dev/null; then
            sudo apt update && sudo apt install -y python3-dev python3-pip build-essential
        elif command -v yum &> /dev/null; then
            sudo yum groupinstall -y "Development Tools" && sudo yum install -y python3-devel python3-pip
        fi
    fi
    
    print_success "系统依赖包安装完成"
    echo
}

# 安装Python依赖
install_python_dependencies() {
    print_header "=== 安装Python依赖包 ==="
    
    # 升级pip
    python3 -m pip install --upgrade pip
    
    # 安装基础依赖
    print_info "安装基础依赖包..."
    python3 -m pip install --upgrade \
        openpyxl==3.1.2 \
        xlrd==2.0.1 \
        xlwt==1.3.0 \
        python-dateutil==2.8.2 \
        six==1.16.0 \
        pathlib2
    
    # 为国产化系统安装额外支持包
    if [ "$IS_KYLIN" = true ]; then
        print_info "为国产化系统安装额外支持包..."
        python3 -m pip install --upgrade \
            chardet \
            psutil \
            py7zr
    fi
    
    print_success "Python依赖包安装完成"
    echo
}

# 检查WPS Office
check_wps_office() {
    print_header "=== WPS Office检测 ==="
    
    WPS_PATHS=(
        "/opt/kingsoft/wps-office"
        "/usr/lib/office6"
        "/opt/wps-office"
        "/usr/local/wps-office"
    )
    
    WPS_FOUND=false
    for path in "${WPS_PATHS[@]}"; do
        if [ -d "$path" ]; then
            print_success "找到WPS Office: $path"
            WPS_FOUND=true
            break
        fi
    done
    
    if [ "$WPS_FOUND" = false ]; then
        if command -v et &> /dev/null; then
            print_success "WPS表格(ET)可通过命令行访问"
            WPS_FOUND=true
        fi
    fi
    
    if [ "$WPS_FOUND" = false ]; then
        print_warning "未检测到WPS Office"
        print_info "工具仍可正常处理Excel文件，建议安装WPS Office以获得更好的兼容性"
        
        if [ "$IS_KYLIN" = true ]; then
            print_info "可以从以下途径安装WPS Office:"
            echo "  1. 应用商店搜索'WPS Office'"
            echo "  2. 访问 https://www.wps.cn/ 下载"
            echo "  3. 使用包管理器: apt install wps-office (如果可用)"
        fi
    else
        print_success "WPS Office检测通过"
    fi
    echo
}

# 创建虚拟环境
create_virtual_env() {
    print_header "=== 创建Python虚拟环境 ==="
    
    VENV_DIR="$HOME/.local/share/excel_workbook_diff_env"
    
    if [ -d "$VENV_DIR" ]; then
        print_warning "虚拟环境已存在，将重新创建..."
        rm -rf "$VENV_DIR"
    fi
    
    python3 -m venv "$VENV_DIR"
    source "$VENV_DIR/bin/activate"
    
    # 在虚拟环境中安装依赖
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
    
    print_success "虚拟环境创建完成: $VENV_DIR"
    echo
}

# 创建启动脚本
create_launcher() {
    print_header "=== 创建启动脚本 ==="
    
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" &> /dev/null && pwd)"
    LAUNCHER_PATH="$HOME/.local/bin/excel-workbook-diff"
    
    # 确保目录存在
    mkdir -p "$HOME/.local/bin"
    
    # 创建启动脚本
    cat > "$LAUNCHER_PATH" << EOF
#!/bin/bash
# Excel/WPS 工作簿差异对比工具启动脚本

SCRIPT_DIR="$SCRIPT_DIR"
VENV_PATH="$HOME/.local/share/excel_workbook_diff_env"

# 检查虚拟环境
if [ -f "\$VENV_PATH/bin/activate" ]; then
    source "\$VENV_PATH/bin/activate"
    cd "\$SCRIPT_DIR"
    python main.py "\$@"
else
    cd "\$SCRIPT_DIR"
    python3 main.py "\$@"
fi
EOF
    
    chmod +x "$LAUNCHER_PATH"
    
    # 添加到PATH
    if ! echo "$PATH" | grep -q "$HOME/.local/bin"; then
        echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
        print_info "已添加 ~/.local/bin 到PATH，请重新登录或运行 source ~/.bashrc"
    fi
    
    print_success "启动脚本创建完成: $LAUNCHER_PATH"
    echo
}

# 创建桌面快捷方式
create_desktop_shortcut() {
    print_header "=== 创建桌面快捷方式 ==="
    
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" &> /dev/null && pwd)"
    
    # 检测桌面目录
    DESKTOP_DIR="$HOME/Desktop"
    if [ ! -d "$DESKTOP_DIR" ]; then
        DESKTOP_DIR="$HOME/桌面"
    fi
    
    if [ ! -d "$DESKTOP_DIR" ]; then
        print_warning "未找到桌面目录，跳过快捷方式创建"
        return
    fi
    
    SHORTCUT_PATH="$DESKTOP_DIR/Excel工作簿差异对比工具.desktop"
    
    cat > "$SHORTCUT_PATH" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Excel工作簿差异对比工具
Name[en]=Excel Workbook Diff Tool
Comment=对比两个Excel/WPS工作簿的差异，支持麒麟操作系统
Comment[en]=Compare differences between two Excel/WPS workbooks, supports Kylin OS
Exec=gnome-terminal -- bash -c 'cd "$SCRIPT_DIR" && python3 main.py; read -p "按回车键退出..."'
Icon=text-x-script
Terminal=false
Categories=Office;Utility;
StartupNotify=false
MimeType=application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;application/vnd.ms-excel;
EOF
    
    chmod +x "$SHORTCUT_PATH"
    
    print_success "桌面快捷方式创建完成"
    echo
}

# 运行测试
run_test() {
    print_header "=== 运行测试 ==="
    
    print_info "检查平台兼容性..."
    python3 main.py --check-platform
    
    print_info "创建测试文件..."
    cd examples
    python3 create_sample_files.py
    cd ..
    
    if [ -f "examples/old_workbook.xlsx" ] && [ -f "examples/new_workbook.xlsx" ]; then
        print_success "测试文件创建成功"
        print_info "现在可以运行以下命令测试:"
        echo "  python3 main.py examples/old_workbook.xlsx examples/new_workbook.xlsx"
    else
        print_error "测试文件创建失败"
    fi
    echo
}

# 显示完成信息
show_completion() {
    print_header "=== 安装完成 ==="
    
    print_success "Excel/WPS工作簿差异对比工具安装成功！"
    echo
    echo "使用方法："
    echo "  1. 命令行方式："
    echo "     python3 main.py 旧文件.xlsx 新文件.xlsx"
    echo "     或使用: excel-workbook-diff 旧文件.xlsx 新文件.xlsx"
    echo
    echo "  2. 交互模式："
    echo "     python3 main.py"
    echo
    echo "  3. 桌面快捷方式："
    echo "     双击桌面上的'Excel工作簿差异对比工具'图标"
    echo
    echo "  4. 检查平台兼容性："
    echo "     python3 main.py --check-platform"
    echo
    echo "特性："
    echo "  ✅ 完全支持麒麟操作系统"
    echo "  ✅ 兼容WPS Office和Microsoft Excel"
    echo "  ✅ 自动生成差异报告和高亮文件"
    echo "  ✅ 支持中文文件名和路径"
    echo "  ✅ 优化的国产化环境性能"
    echo
    
    if [ "$IS_KYLIN" = true ]; then
        print_success "恭喜！您的麒麟系统已完美适配！"
    fi
}

# 主安装流程
main() {
    print_header "========================================"
    print_header "Excel/WPS 工作簿差异对比工具"
    print_header "麒麟操作系统安装脚本"
    print_header "========================================"
    echo
    
    check_kylin
    check_python
    setup_pip_mirror
    install_system_dependencies
    install_python_dependencies
    check_wps_office
    create_launcher
    create_desktop_shortcut
    run_test
    show_completion
}

# 运行主程序
main "$@"
