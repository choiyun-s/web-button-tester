@echo off
chcp 65001 > nul
cd /d "%~dp0"
python app.py
if errorlevel 1 (
    echo.
    echo 실행 중 오류가 발생했습니다. README.md의 설치 안내를 확인해 주세요.
    pause
)
