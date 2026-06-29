@echo off
chcp 65001 >nul

echo ================================
echo 正在打包前端...
echo ================================

cd /d "%~dp0frontend"

call npm.cmd run build

if errorlevel 1 (
    echo.
    echo 前端打包失败，请检查报错。
    pause
    exit /b
)

echo.
echo ================================
echo 正在复制 dist 到 backend...
echo ================================

cd /d "%~dp0"

if exist backend\dist (
    rmdir /s /q backend\dist
)

xcopy frontend\dist backend\dist /E /I /Y

echo.
echo ================================
echo 前端打包完成！
echo dist 已复制到 backend\dist
echo ================================

pause