@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

:: ============================================
:: 扩展参与者数量脚本
:: 在已有数据基础上增加参与者
:: ============================================

title Expand Participants - Psychology Simulation

echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║     扩展参与者数量 - 在已有基础上增加被试                      ║
echo ║     Expand Participants on Existing Data                       ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.

set OUTPUT_DIR=output
set N_DAYS=7
set SEED=42

:: 检查是否有已存在的数据
if not exist "%OUTPUT_DIR%\profiles.json" (
    echo [错误] 未找到已有实验数据，请先运行 run_experiment.bat
    pause
    exit /b 1
)

:: 读取当前参与者数量
for /f "tokens=*" %%a in ('python -c "import json; d=json.load(open('%OUTPUT_DIR%/profiles.json')); print(len(d))"') do set CURRENT_N=%%a
echo   当前参与者数量: %CURRENT_N%
echo.

:: 询问新的目标数量
set /p NEW_N="请输入新的目标参与者总数 (必须大于 %CURRENT_N%): "

:: 验证输入
if %NEW_N% LEQ %CURRENT_N% (
    echo [错误] 新数量必须大于当前数量 %CURRENT_N%
    pause
    exit /b 1
)

set /a ADD_N=%NEW_N%-%CURRENT_N%
echo.
echo ═══════════════════════════════════════════════════════════════════
echo   将增加 %ADD_N% 名新参与者（从 %CURRENT_N% 扩展到 %NEW_N%）
echo   天数保持不变: %N_DAYS% 天
echo   按任意键开始，或按 Ctrl+C 取消...
echo ═══════════════════════════════════════════════════════════════════
pause >nul

:: 记录开始时间
set START_TIME=%TIME%
echo.
echo 开始扩展实验... (开始时间: %START_TIME%)
echo.

:: 运行扩展实验
python main.py --n-participants %NEW_N% --days %N_DAYS% --seed %SEED% --output-dir %OUTPUT_DIR% --expand

:: 检查运行结果
if errorlevel 1 (
    echo.
    echo ╔════════════════════════════════════════════════════════════════╗
    echo ║  [警告] 扩展运行中断                                           ║
    echo ║  可以重新运行此脚本继续（支持断点续跑）                        ║
    echo ╚════════════════════════════════════════════════════════════════╝
) else (
    echo.
    echo ╔════════════════════════════════════════════════════════════════╗
    echo ║  [成功] 扩展完成！参与者已从 %CURRENT_N% 增加到 %NEW_N%               ║
    echo ╚════════════════════════════════════════════════════════════════╝
)

:: 显示输出文件
echo.
echo 输出文件已更新:
echo   - 对话记录: %OUTPUT_DIR%\turns.jsonl
echo   - 每日摘要: %OUTPUT_DIR%\daily_summary.jsonl
echo   - 特征数据: %OUTPUT_DIR%\features.csv
echo   - 图表目录: %OUTPUT_DIR%\figures\
echo.

:: 记录结束时间
echo 开始时间: %START_TIME%
echo 结束时间: %TIME%
echo.

pause

