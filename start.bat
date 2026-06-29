@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo 正在启动小学口算系统...

if not exist backend\app.py (
    echo 找不到 backend\app.py，请确认 backend 文件夹里有 app.py
    pause
    exit /b
)

start "" http://127.0.0.1:5000

cd backend
python app.py

pause