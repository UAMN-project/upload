@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

:: ============================================
:: 心理学模拟实验运行脚本
:: User-AI Multi-day Interaction Study
:: ============================================

title Psychology Simulation Experiment

echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║     心理学模拟实验 - User-AI 多日互动研究                      ║
echo ║     Psychology Simulation Experiment                           ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.

:: 配置参数（可根据需要修改）
set N_PARTICIPANTS=60
set N_DAYS=7
set SEED=42
set OUTPUT_DIR=output

:: 检查 Python 环境
echo [1/4] 检查 Python 环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请确保已安装 Python 并添加到 PATH
    pause
    exit /b 1
)
echo       Python 环境正常

:: 检查依赖
echo.
echo [2/4] 检查依赖包...
python -c "import pandas, numpy, scipy, matplotlib, seaborn, httpx, tqdm" >nul 2>&1
if errorlevel 1 (
    echo       正在安装依赖包...
    pip install -r requirements.txt -q
    if errorlevel 1 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
)
echo       依赖包已就绪

:: 显示实验配置
echo.
echo [3/4] 实验配置:
echo       - 目标被试数量: %N_PARTICIPANTS%
echo       - 实验天数: %N_DAYS%
echo       - 随机种子: %SEED%
echo       - 输出目录: %OUTPUT_DIR%
echo.

:: 检查是否有已存在的数据，并决定运行模式
set EXPAND_FLAG=
set CURRENT_N=0
set RUN_MODE=新实验

if exist "%OUTPUT_DIR%\profiles.json" (
    :: 读取当前参与者数量
    for /f "tokens=*" %%a in ('python -c "import json; d=json.load(open('%OUTPUT_DIR%/profiles.json')); print(len(d))"') do set CURRENT_N=%%a
    
    echo   检测到已有数据: !CURRENT_N! 名参与者
    
    if !CURRENT_N! LSS %N_PARTICIPANTS% (
        set /a ADD_N=%N_PARTICIPANTS%-!CURRENT_N!
        echo   需要新增: !ADD_N! 名参与者
        set EXPAND_FLAG=--expand
        set RUN_MODE=扩展模式（!CURRENT_N! → %N_PARTICIPANTS%）
    ) else if !CURRENT_N! EQU %N_PARTICIPANTS% (
        echo   参与者数量已达标，将继续未完成的会话
        set RUN_MODE=继续运行
    ) else (
        echo   已有参与者数量 !CURRENT_N! 大于目标 %N_PARTICIPANTS%
        echo   将使用已有的 !CURRENT_N! 名参与者继续运行
        set N_PARTICIPANTS=!CURRENT_N!
        set RUN_MODE=继续运行
    )
) else (
    echo   未检测到已有数据，将开始新实验
)

echo.

:: 确认运行
echo ═══════════════════════════════════════════════════════════════════
echo   运行模式: %RUN_MODE%
echo   目标被试: %N_PARTICIPANTS% 人 x %N_DAYS% 天
echo   按任意键开始，或按 Ctrl+C 取消...
echo ═══════════════════════════════════════════════════════════════════
pause >nul

:: 记录开始时间
set START_TIME=%TIME%
echo.
echo [4/4] 开始运行实验... (开始时间: %START_TIME%)
echo.

:: 运行实验
python main.py --n-participants %N_PARTICIPANTS% --days %N_DAYS% --seed %SEED% --output-dir %OUTPUT_DIR% %EXPAND_FLAG%

:: 检查运行结果
if errorlevel 1 (
    echo.
    echo ╔════════════════════════════════════════════════════════════════╗
    echo ║  [警告] 实验运行中断                                           ║
    echo ║  可以重新运行此脚本继续实验（支持断点续跑）                    ║
    echo ╚════════════════════════════════════════════════════════════════╝
) else (
    echo.
    echo ╔════════════════════════════════════════════════════════════════╗
    echo ║  [成功] 实验运行完成！                                         ║
    echo ╚════════════════════════════════════════════════════════════════╝
)

:: 显示输出文件
echo.
echo 输出文件:
echo   - 对话记录: %OUTPUT_DIR%\turns.jsonl
echo   - 每日摘要: %OUTPUT_DIR%\daily_summary.jsonl
echo   - 特征数据: %OUTPUT_DIR%\features.csv
echo   - 统计结果: %OUTPUT_DIR%\descriptive_stats.csv
echo   - 图表目录: %OUTPUT_DIR%\figures\
echo.

:: 记录结束时间
echo 开始时间: %START_TIME%
echo 结束时间: %TIME%
echo.

pause
