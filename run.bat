@echo off
REM BSC钱包分析器 - Windows启动脚本

if "%1"=="" (
    echo 用法: run.bat [钱包地址]
    echo 示例: run.bat 0x1234567890123456789012345678901234567890
    exit /b 1
)

REM 激活虚拟环境（如果存在）
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)

REM 运行主程序
python main.py %*
