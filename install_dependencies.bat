@echo off
REM 亚马逊 FBA 审计工具依赖安装脚本
echo ========================================
echo 亚马逊 FBA 审计工具 - 依赖安装
echo ========================================
echo.

echo 正在安装必要的Python库...
echo.

REM 安装pandas
echo 安装 pandas...
pip install "pandas>=1.5.0"
if %errorlevel% neq 0 (
    echo 错误：pandas 安装失败
    pause
    exit /b 1
)

REM 安装openpyxl
echo 安装 openpyxl...
pip install "openpyxl>=3.0.0"
if %errorlevel% neq 0 (
    echo 错误：openpyxl 安装失败
    pause
    exit /b 1
)

REM 安装customtkinter
echo 安装 customtkinter...
pip install "customtkinter>=5.2.0"
if %errorlevel% neq 0 (
    echo 错误：customtkinter 安装失败
    pause
    exit /b 1
)

echo.
echo ========================================
echo ✅ 所有依赖库安装完成！
echo ========================================
echo.
echo 现在您可以运行以下命令启动审计工具：
echo.
echo python fba_audit.py          (启动GUI界面)
echo python run_gui.py            (快速启动GUI)
echo.
pause