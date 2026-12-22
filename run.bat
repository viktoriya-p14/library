@echo off
chcp 65001 >nul
cd /d "%~dp0"
rem Настройки для запуска без PostgreSQL. Они важнее файла .env
set DATABASE_URL=sqlite:///library.db
set SERVER_PORT=8000
echo Сервер запускается. Swagger: http://localhost:8000/docs
echo Чтобы остановить сервер, закройте это окно или нажмите Ctrl+C
".venv\Scripts\python.exe" -m app.main
pause
