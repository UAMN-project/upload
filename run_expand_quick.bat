@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

:: ============================================
:: 快速扩展脚本 - 直接指定目标数量
:: 用法: 修改下方 NEW_N 参数后双击运行
:: ============================================

title Quick Expand - Psychology Simulation

:: ================================
:: 配置区 - 修改这里的参数
:: ================================
set NEW_N=160
set N_DAYS=7
set SEED=42
set OUTPUT_DIR=output
:: ================================

echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║     快速扩展参与者 - 目标: %NEW_N% 人                               ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.

:: 检查是否有已存在的数据
if not exist "%OUTPUT_DIR%\profiles.json" (
    echo [提示] 未找到已有数据，将作为新实验运行
    set CURRENT_N=0
    goto :run
)

:: 读取当前参与者数量
for /f "tokens=*" %%a in ('python -c "import json; d=json.load(open('%OUTPUT_DIR%/profiles.json')); print(len(d))"') do set CURRENT_N=%%a
echo   当前参与者数量: %CURRENT_N%
echo   目标参与者数量: %NEW_N%

if %NEW_N% LEQ %CURRENT_N% (
    echo [提示] 目标数量 %NEW_N% 不大于当前数量 %CURRENT_N%，将继续运行已有实验
    python main.py --n-participants %CURRENT_N% --days %N_DAYS% --seed %SEED% --output-dir %OUTPUT_DIR%
    goto :done
)

set /a ADD_N=%NEW_N%-%CURRENT_N%
echo   将新增: %ADD_N% 名参与者
echo.

:run
:: 记录开始时间
set START_TIME=%TIME%
echo 开始运行... (开始时间: %START_TIME%)
echo.

:: 运行扩展实验
python main.py --n-participants %NEW_N% --days %N_DAYS% --seed %SEED% --output-dir %OUTPUT_DIR% --expand

:done
:: 检查运行结果
if errorlevel 1 (
    echo.
    echo [警告] 运行中断，可重新运行继续
) else (
    echo.
    echo [成功] 运行完成！
)

echo.
echo 开始时间: %START_TIME%
echo 结束时间: %TIME%
echo.

pause

