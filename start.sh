#!/bin/bash
# ============================================================
# 坦克大战 - 一站式启动脚本
# Tank Battle - One-Click Start Script
# 支持 macOS / Linux / Windows (Git Bash/WSL)
# 自动检测并安装缺失的依赖环境
# ============================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 最低 Python 版本要求
MIN_PYTHON_MAJOR=3
MIN_PYTHON_MINOR=8

# 打印带颜色的消息
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[OK]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_step() {
    echo -e "${CYAN}[STEP]${NC} $1"
}

# 检测操作系统
detect_os() {
    case "$(uname -s)" in
        Darwin*)    OS="macOS" ;;
        Linux*)     OS="Linux" ;;
        CYGWIN*|MINGW*|MSYS*) OS="Windows" ;;
        *)          OS="Unknown" ;;
    esac
    print_info "检测到操作系统: $OS"
}

# 检测 Linux 发行版
detect_linux_distro() {
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        DISTRO=$ID
    elif [ -f /etc/debian_version ]; then
        DISTRO="debian"
    elif [ -f /etc/redhat-release ]; then
        DISTRO="rhel"
    else
        DISTRO="unknown"
    fi
}

# 检查是否有 sudo 权限
check_sudo() {
    if command -v sudo &> /dev/null; then
        SUDO="sudo"
    else
        SUDO=""
    fi
}

# 自动安装 Python (macOS)
install_python_macos() {
    print_step "尝试自动安装 Python..."
    
    # 检查 Homebrew
    if command -v brew &> /dev/null; then
        print_info "使用 Homebrew 安装 Python..."
        brew install python@3.11
        print_success "Python 安装完成"
        return 0
    fi
    
    # 尝试安装 Homebrew
    print_warning "未检测到 Homebrew，正在安装..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)" || {
        print_error "Homebrew 安装失败"
        return 1
    }
    
    # 添加到 PATH
    if [ -f /opt/homebrew/bin/brew ]; then
        eval "$(/opt/homebrew/bin/brew shellenv)"
    elif [ -f /usr/local/bin/brew ]; then
        eval "$(/usr/local/bin/brew shellenv)"
    fi
    
    brew install python@3.11
    print_success "Python 安装完成"
    return 0
}

# 自动安装 Python (Linux)
install_python_linux() {
    print_step "尝试自动安装 Python..."
    
    detect_linux_distro
    check_sudo
    
    case "$DISTRO" in
        ubuntu|debian|linuxmint)
            print_info "使用 apt 安装 Python..."
            $SUDO apt-get update -qq
            $SUDO apt-get install -y python3 python3-pip python3-venv python3-dev
            print_success "Python 安装完成"
            return 0
            ;;
        fedora)
            print_info "使用 dnf 安装 Python..."
            $SUDO dnf install -y python3 python3-pip python3-devel
            print_success "Python 安装完成"
            return 0
            ;;
        centos|rhel|rocky|almalinux)
            print_info "使用 yum 安装 Python..."
            $SUDO yum install -y python3 python3-pip python3-devel
            print_success "Python 安装完成"
            return 0
            ;;
        arch|manjaro)
            print_info "使用 pacman 安装 Python..."
            $SUDO pacman -Sy --noconfirm python python-pip
            print_success "Python 安装完成"
            return 0
            ;;
        opensuse*)
            print_info "使用 zypper 安装 Python..."
            $SUDO zypper install -y python3 python3-pip python3-devel
            print_success "Python 安装完成"
            return 0
            ;;
        *)
            print_error "未知的 Linux 发行版: $DISTRO"
            return 1
            ;;
    esac
}

# 显示手动安装指南
show_install_guide() {
    echo ""
    print_error "无法自动安装 Python，请手动安装后重试"
    echo ""
    echo "=========================================="
    echo "  Python 安装指南"
    echo "=========================================="
    echo ""
    
    case "$OS" in
        macOS)
            echo "方法 1: 使用 Homebrew (推荐)"
            echo "  brew install python@3.11"
            echo ""
            echo "方法 2: 官方安装包"
            echo "  https://www.python.org/downloads/macos/"
            ;;
        Linux)
            echo "Ubuntu/Debian:"
            echo "  sudo apt-get install python3 python3-pip python3-venv"
            echo ""
            echo "Fedora:"
            echo "  sudo dnf install python3 python3-pip"
            echo ""
            echo "CentOS/RHEL:"
            echo "  sudo yum install python3 python3-pip"
            echo ""
            echo "Arch Linux:"
            echo "  sudo pacman -S python python-pip"
            ;;
        Windows)
            echo "方法 1: 官方安装包 (推荐)"
            echo "  https://www.python.org/downloads/windows/"
            echo "  安装时勾选 'Add Python to PATH'"
            echo ""
            echo "方法 2: Microsoft Store"
            echo "  搜索 'Python 3.11' 并安装"
            echo ""
            echo "方法 3: Chocolatey"
            echo "  choco install python"
            ;;
        *)
            echo "请访问 https://www.python.org/downloads/ 下载安装"
            ;;
    esac
    echo ""
}

# 检查 Python 是否安装
check_python() {
    print_step "检查 Python 环境..."
    
    # 尝试不同的 Python 命令
    PYTHON_CMD=""
    for cmd in python3.11 python3.10 python3.9 python3 python; do
        if command -v $cmd &> /dev/null; then
            # 检查版本
            VERSION_CHECK=$($cmd -c "import sys; print(1 if sys.version_info >= ($MIN_PYTHON_MAJOR, $MIN_PYTHON_MINOR) else 0)" 2>/dev/null || echo "0")
            if [ "$VERSION_CHECK" = "1" ]; then
                PYTHON_CMD=$cmd
                break
            fi
        fi
    done
    
    # 如果没找到合适的 Python
    if [ -z "$PYTHON_CMD" ]; then
        print_warning "未找到 Python $MIN_PYTHON_MAJOR.$MIN_PYTHON_MINOR+ 环境"
        
        # 询问是否自动安装
        echo ""
        read -p "是否自动安装 Python? [Y/n] " -n 1 -r
        echo ""
        
        if [[ $REPLY =~ ^[Nn]$ ]]; then
            show_install_guide
            exit 1
        fi
        
        # 尝试自动安装
        case "$OS" in
            macOS)
                install_python_macos || { show_install_guide; exit 1; }
                ;;
            Linux)
                install_python_linux || { show_install_guide; exit 1; }
                ;;
            Windows)
                print_error "Windows 系统请手动安装 Python"
                show_install_guide
                exit 1
                ;;
            *)
                show_install_guide
                exit 1
                ;;
        esac
        
        # 重新检测 Python
        for cmd in python3.11 python3.10 python3.9 python3 python; do
            if command -v $cmd &> /dev/null; then
                VERSION_CHECK=$($cmd -c "import sys; print(1 if sys.version_info >= ($MIN_PYTHON_MAJOR, $MIN_PYTHON_MINOR) else 0)" 2>/dev/null || echo "0")
                if [ "$VERSION_CHECK" = "1" ]; then
                    PYTHON_CMD=$cmd
                    break
                fi
            fi
        done
        
        if [ -z "$PYTHON_CMD" ]; then
            print_error "Python 安装后仍无法检测到，请检查 PATH 环境变量"
            exit 1
        fi
    fi
    
    # 获取版本信息
    PYTHON_VERSION=$($PYTHON_CMD -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}')")
    print_success "Python $PYTHON_VERSION ($PYTHON_CMD)"
}

# 检查并安装 pip
check_pip() {
    print_step "检查 pip..."
    
    if ! $PYTHON_CMD -m pip --version &> /dev/null; then
        print_warning "pip 未安装，正在安装..."
        
        # 尝试 ensurepip
        $PYTHON_CMD -m ensurepip --default-pip 2>/dev/null || {
            # 尝试下载 get-pip.py
            print_info "尝试使用 get-pip.py 安装..."
            curl -sS https://bootstrap.pypa.io/get-pip.py -o /tmp/get-pip.py
            $PYTHON_CMD /tmp/get-pip.py
            rm -f /tmp/get-pip.py
        } || {
            print_error "无法安装 pip"
            echo ""
            echo "请手动安装 pip:"
            echo "  $PYTHON_CMD -m ensurepip --upgrade"
            echo "  或"
            echo "  curl https://bootstrap.pypa.io/get-pip.py | $PYTHON_CMD"
            exit 1
        }
    fi
    
    PIP_VERSION=$($PYTHON_CMD -m pip --version | awk '{print $2}')
    print_success "pip $PIP_VERSION"
}

# 检查 venv 模块
check_venv() {
    print_step "检查 venv 模块..."
    
    if ! $PYTHON_CMD -c "import venv" &> /dev/null; then
        print_warning "venv 模块未安装，正在安装..."
        
        case "$OS" in
            Linux)
                detect_linux_distro
                check_sudo
                case "$DISTRO" in
                    ubuntu|debian|linuxmint)
                        $SUDO apt-get install -y python3-venv
                        ;;
                    *)
                        print_error "请手动安装 python3-venv 包"
                        exit 1
                        ;;
                esac
                ;;
            *)
                print_error "venv 模块不可用，请重新安装 Python"
                exit 1
                ;;
        esac
    fi
    
    print_success "venv 模块可用"
}

# 创建虚拟环境
setup_venv() {
    print_step "设置虚拟环境..."
    
    VENV_DIR="tank-battle/.venv"
    
    if [ ! -d "$VENV_DIR" ]; then
        print_info "创建虚拟环境..."
        $PYTHON_CMD -m venv "$VENV_DIR"
        print_success "虚拟环境已创建"
    else
        print_success "虚拟环境已存在"
    fi
    
    # 激活虚拟环境
    if [ "$OS" = "Windows" ]; then
        source "$VENV_DIR/Scripts/activate" 2>/dev/null || source "$VENV_DIR/bin/activate"
    else
        source "$VENV_DIR/bin/activate"
    fi
    
    print_success "虚拟环境已激活"
}

# 安装依赖
install_dependencies() {
    print_step "检查并安装游戏依赖..."
    
    cd tank-battle
    
    # 升级 pip
    pip install --upgrade pip -q 2>/dev/null || true
    
    # 检查 pygame 是否已安装
    if ! python -c "import pygame" &> /dev/null; then
        print_info "安装 Pygame..."
        pip install pygame==2.5.2 -q || {
            print_warning "指定版本安装失败，尝试安装最新版..."
            pip install pygame -q
        }
        print_success "Pygame 安装完成"
    else
        PYGAME_VERSION=$(python -c "import pygame; print(pygame.version.ver)")
        print_success "Pygame $PYGAME_VERSION 已安装"
    fi
    
    cd ..
}

# 系统依赖检查 (macOS)
check_macos_deps() {
    if [ "$OS" = "macOS" ]; then
        print_step "检查 macOS 系统依赖..."
        
        # SDL2 通常由 pygame 自带，但某些情况需要系统库
        if command -v brew &> /dev/null; then
            # 检查是否需要安装 SDL2
            if ! python -c "import pygame; pygame.init()" &> /dev/null 2>&1; then
                print_warning "Pygame 初始化失败，尝试安装 SDL2 依赖..."
                brew install sdl2 sdl2_image sdl2_mixer sdl2_ttf 2>/dev/null || true
            fi
        fi
        
        print_success "macOS 依赖检查完成"
    fi
}

# 系统依赖检查 (Linux)
check_linux_deps() {
    if [ "$OS" = "Linux" ]; then
        print_step "检查 Linux 系统依赖..."
        
        detect_linux_distro
        check_sudo
        
        # 检查 pygame 是否能正常初始化
        if ! python -c "import pygame; pygame.init()" &> /dev/null 2>&1; then
            print_warning "Pygame 初始化失败，安装系统依赖..."
            
            case "$DISTRO" in
                ubuntu|debian|linuxmint)
                    $SUDO apt-get install -y libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev 2>/dev/null || true
                    ;;
                fedora)
                    $SUDO dnf install -y SDL2-devel SDL2_image-devel SDL2_mixer-devel SDL2_ttf-devel 2>/dev/null || true
                    ;;
            esac
        fi
        
        print_success "Linux 依赖检查完成"
    fi
}

# 运行游戏
run_game() {
    echo ""
    echo "============================================================"
    echo -e "${GREEN}  🎮 坦克大战 - Tank Battle${NC}"
    echo "============================================================"
    echo ""
    print_info "启动游戏..."
    echo ""
    
    cd tank-battle
    python -m src.main
}

# 运行测试
run_tests() {
    echo ""
    echo "============================================================"
    echo -e "${GREEN}  🧪 坦克大战 - 测试套件${NC}"
    echo "============================================================"
    echo ""
    
    cd tank-battle
    python run_tests.py
}

# 显示帮助
show_help() {
    echo ""
    echo "============================================================"
    echo "  坦克大战 - 启动脚本"
    echo "============================================================"
    echo ""
    echo "用法: ./start.sh [选项]"
    echo ""
    echo "选项:"
    echo "  (无参数)    启动游戏"
    echo "  test        运行测试"
    echo "  help        显示帮助"
    echo ""
    echo "操作说明:"
    echo "  W/↑         向上移动"
    echo "  S/↓         向下移动"
    echo "  A/←         向左移动"
    echo "  D/→         向右移动"
    echo "  空格/J      发射子弹"
    echo "  P/ESC       暂停游戏"
    echo "  R           重新开始"
    echo ""
    echo "环境要求:"
    echo "  Python $MIN_PYTHON_MAJOR.$MIN_PYTHON_MINOR+ (自动检测安装)"
    echo "  Pygame 2.5+ (自动安装)"
    echo ""
}

# 主函数
main() {
    echo ""
    echo "============================================================"
    echo "  🎮 坦克大战 - 环境初始化"
    echo "  Tank Battle - Environment Setup"
    echo "============================================================"
    echo ""
    
    # 获取脚本所在目录
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    cd "$SCRIPT_DIR"
    
    # 检测系统
    detect_os
    
    # 检查 Python (自动安装)
    check_python
    
    # 检查 pip (自动安装)
    check_pip
    
    # 检查 venv 模块
    check_venv
    
    # 设置虚拟环境
    setup_venv
    
    # 安装依赖
    install_dependencies
    
    # 系统依赖检查
    check_macos_deps
    check_linux_deps
    
    echo ""
    print_success "✅ 环境准备完成!"
    
    # 根据参数执行
    case "${1:-game}" in
        test)
            run_tests
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            run_game
            ;;
    esac
}

# 执行主函数
main "$@"
