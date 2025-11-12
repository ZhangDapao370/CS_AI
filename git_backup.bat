@echo off
REM Git快速备份脚本
REM 使用方法: git_backup.bat "提交信息" v1.0.1

cd /d d:\CS_AI

if "%~1"=="" (
    echo 错误: 请提供提交信息
    echo 使用方法: git_backup.bat "提交信息" [tag版本号]
    exit /b 1
)

echo ========================================
echo Git备份开始
echo ========================================

echo.
echo [1/5] 添加所有更改到暂存区...
git add .

echo.
echo [2/5] 提交更改...
git commit -m "%~1"

echo.
echo [3/5] 推送到GitHub...
git push origin main

if not "%~2"=="" (
    echo.
    echo [4/5] 创建标签 %~2...
    git tag -a %~2 -m "%~1"

    echo.
    echo [5/5] 推送标签...
    git push origin %~2
) else (
    echo.
    echo [4/5] 跳过标签创建
)

echo.
echo ========================================
echo 备份完成!
echo ========================================
echo 仓库地址: https://github.com/ZhangDapao370/CS_AI
echo.

pause
