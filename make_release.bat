@echo off
chcp 65001 >nul

echo ================================
echo 1. 正在打包前端 Vue...
echo ================================

cd /d "%~dp0frontend"

call npm.cmd run build

if errorlevel 1 (
    echo.
    echo 前端打包失败，请检查 App.vue 或 npm 环境。
    pause
    exit /b
)

echo.
echo ================================
echo 2. 正在复制前端 dist 到 backend...
echo ================================

cd /d "%~dp0"

if exist backend\dist (
    rmdir /s /q backend\dist
)

xcopy frontend\dist backend\dist /E /I /Y

if errorlevel 1 (
    echo.
    echo 复制 dist 失败。
    pause
    exit /b
)

echo.
echo ================================
echo 3. 正在安装 PyInstaller...
echo ================================

cd /d "%~dp0backend"

call .\venv\Scripts\python.exe -m pip install pyinstaller

if errorlevel 1 (
    echo.
    echo PyInstaller 安装失败。
    pause
    exit /b
)

echo.
echo ================================
echo 4. 正在生成 exe...
echo ================================

cd /d "%~dp0backend"

call .\venv\Scripts\python.exe -m PyInstaller ^
  --noconfirm ^
  --onedir ^
  --name OralCalcSystem ^
  --distpath "%~dp0release" ^
  --workpath "%~dp0build_pyinstaller" ^
  --add-data "dist;dist" ^
  app.py

if errorlevel 1 (
    echo.
    echo exe 打包失败。
    pause
    exit /b
)

echo.
echo ================================
echo 打包完成！
echo.
echo 生成位置：
echo %~dp0release\OralCalcSystem
echo.
echo 把这个 OralCalcSystem 文件夹压缩发给同学。
echo 同学解压后双击 OralCalcSystem.exe 即可。
echo ================================

pause