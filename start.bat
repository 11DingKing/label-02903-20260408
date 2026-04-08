@echo off
chcp 65001 >nul 2>&1
setlocal EnableDelayedExpansion

:: ============================================================
:: 坦克大战 - Windows 一站式启动脚本
:: Tank Battle - Windows One-Click Start Script
:: 自动检测并安装缺失的依赖环境
:: ============================================================

title 坦克大战 - Tank Battle

echo.
echo ============================================================
echo   坦克大战 - 环境初始化
echo   Tank Battle - Environment Setup
echo ============================================================
echo.

:: 获取脚本所在目录
cd /d "%~dp0"

:: 最低 Python 版本要求
set MIN_MAJOR=3
set MIN_MINOR=8

:: 检查 Python
echo [STEP] 检查 Python 环境...

set PYTHON_CMD=
set PYTHON_FOUND=0

:: 尝试不同的 Python 命令
for %%P in (python python3 py) do (
    where %%P >nul 2>&1
    if !errorlevel! equ 0 (
        for /f "tokens=*" %%V in ('%%P -c "import sys; print(1 if sys.version_info >= (%MIN_MAJOR%, %MIN_MINOR%) else 0)" 2^>nul') do (
            if "%%V"=="1" (
                set PYTHON_CMD=%%P
                set PYTHON_FOUND=1
                goto :python_found
            )
        )
    )
)

:python_found
if %PYTHON_FOUND% equ 0 (
    echo [WARN] 未找到 Python %MIN_MAJOR%.%MIN_MINOR%+ 环境
    echo.
    
    :: 检查是否有 winget
    where winget >nul 2>&1
    if !errorlevel! equ 0 (
        echo [INFO] 检测到 winget，是否自动安装 Python? [Y/N]
        set /p INSTALL_CHOICE=
        if /i "!INSTALL_CHOICE!"=="Y" (
            echo [INFO] 正在使用 winget 安装 Python...
            winget install Python.Python.3.11 --silent --accept-package-agreements --accept-source-agreements
            if !errorlevel! equ 0 (
                echo [OK] Python 安装完成，请重新运行此脚本
                echo [INFO] 如果仍然提示找不到 Python，请重新打开命令行窗口
                pause
                exit /b 0
            ) else (
                echo [ERROR] 自动安装失败，请手动安装
            )
        )
    )
    
    :: 检查是否有 choco
    where choco >nul 2>&1
    if !errorlevel! equ 0 (
        echo [INFO] 检测到 Chocolatey，是否自动安装 Python? [Y/N]
        set /p INSTALL_CHOICE=
        if /i "!INSTALL_CHOICE!"=="Y" (
            echo [INFO] 正在使用 Chocolatey 安装 Python...
            choco install python --yes
            if !errorlevel! equ 0 (
                echo [OK] Python 安装完成，请重新运行此脚本
                pause
                exit /b 0
            ) else (
                echo [ERROR] 自动安装失败，请手动安装
            )
        )
    )
    
    echo.
    echo ==========================================
    echo   Python 安装指南
    echo ==========================================
    echo.
    echo 方法 1: 官方安装包 (推荐)
    echo   1. 访问 https://www.python.org/downloads/
    echo   2. 下载 Python 3.11 或更高版本
    echo   3. 安装时务必勾选 "Add Python to PATH"
    echo.
    echo 方法 2: Microsoft Store
    echo   1. 打开 Microsoft Store
    echo   2. 搜索 "Python 3.11"
    echo   3. 点击安装
    echo.
    echo 方法 3: winget (Windows 11/10)
    echo   winget install Python.Python.3.11
    echo.
    echo 方法 4: Chocolatey
    echo   choco install python
    echo.
    pause
    exit /b 1
)

:: 获取 Python 版本
for /f "tokens=*" %%i in ('%PYTHON_CMD% -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}')"') do set PYTHON_VERSION=%%i
echo [OK] Python %PYTHON_VERSION% (%PYTHON_CMD%)

:: 检查 pip
echo [STEP] 检查 pip...
%PYTHON_CMD% -m pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARN] pip 未安装，正在安装...
    %PYTHON_CMD% -m ensurepip --default-pip
    if !errorlevel! neq 0 (
        echo [ERROR] pip 安装失败，请手动安装
        echo [INFO] 运行: %PYTHON_CMD% -m ensurepip --upgrade
        pause
        exit /b 1
    )
)
for /f "tokens=2" %%i in ('%PYTHON_CMD% -m pip --version') do set PIP_VERSION=%%i
echo [OK] pip %PIP_VERSION%

:: 检查 venv 模块
echo [STEP] 检查 venv 模块...
%PYTHON_CMD% -c "import venv" >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] venv 模块不可用，请重新安装 Python
    echo [INFO] 安装时确保勾选 "pip" 和 "tcl/tk" 选项
    pause
    exit /b 1
)
echo [OK] venv 模块可用

:: 检查虚拟环境
echo [STEP] 设置虚拟环境...

if not exist "tank-battle\.venv" (
    echo [INFO] 创建虚拟环境...
    %PYTHON_CMD% -m venv tank-battle\.venv
    if !errorlevel! neq 0 (
        echo [ERROR] 虚拟环境创建失败
        pause
        exit /b 1
    )
    echo [OK] 虚拟环境已创建
) else (
    echo [OK] 虚拟环境已存在
)

:: 激活虚拟环境
call tank-battle\.venv\Scripts\activate.bat
echo [OK] 虚拟环境已激活

:: 安装依赖
echo [STEP] 检查并安装游戏依赖...

:: 升级 pip
pip install --upgrade pip -q 2>nul

:: 检查 pygame
pip show pygame >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] 安装 Pygame...
    pip install pygame==2.5.2 -q
    if !errorlevel! neq 0 (
        echo [WARN] 指定版本安装失败，尝试安装最新版...
        pip install pygame -q
    )
    echo [OK] Pygame 安装完成
) else (
    for /f "tokens=2" %%i in ('pip show pygame ^| findstr Version') do set PYGAME_VERSION=%%i
    echo [OK] Pygame !PYGAME_VERSION! 已安装
)

echo.
echo [OK] 环境准备完成!
echo.

:: 根据参数执行
if "%1"=="test" (
    goto :run_tests
) else if "%1"=="help" (
    goto :show_help
) else (
    goto :run_game
)

:run_game
echo ============================================================
echo   坦克大战 - Tank Battle
echo ============================================================
echo.
echo [INFO] 启动游戏...
echo.
cd tank-battle
python -m src.main
goto :end

:run_tests
echo ============================================================
echo   坦克大战 - 测试套件
echo ============================================================
echo.
cd tank-battle
python run_tests.py
goto :end

:show_help
echo.
echo ============================================================
echo   坦克大战 - 启动脚本
echo ============================================================
echo.
echo 用法: start.bat [选项]
echo.
echo 选项:
echo   (无参数)    启动游戏
echo   test        运行测试
echo   help        显示帮助
echo.
echo 操作说明:
echo   W/↑         向上移动
echo   S/↓         向下移动
echo   A/←         向左移动
echo   D/→         向右移动
echo   空格/J      发射子弹
echo   P/ESC       暂停游戏
echo   R           重新开始
echo.
echo 环境要求:
echo   Python 3.8+ (自动检测安装)
echo   Pygame 2.5+ (自动安装)
echo.
goto :end

:end
endlocal
