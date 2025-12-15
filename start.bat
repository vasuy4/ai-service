@echo off
REM Скрипт для запуска всех сервисов проекта AI Chat в Windows

echo ================================================
echo Запуск AI Chat с Gemma
echo ================================================

REM Проверка наличия Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python не найден. Установите Python 3.8+
    pause
    exit /b 1
)

REM Проверка наличия Go
go version >nul 2>&1
if errorlevel 1 (
    echo ❌ Go не найден. Установите Go 1.21+
    pause
    exit /b 1
)

REM Создание директории для логов
if not exist logs mkdir logs

echo.
echo 📦 Запуск Python AI Service...
cd python-ai-service

REM Активация виртуального окружения
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo ⚠️  Виртуальное окружение не найдено
    echo Создание виртуального окружения...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
)

REM Запуск Python сервиса в отдельном окне
start "Python AI Service" cmd /c "python app.py > ..\logs\python-service.log 2>&1"
echo ✓ Python сервис запущен
cd ..

REM Ждем пока Python сервис запустится
echo ⏳ Ожидание готовности Python сервиса...
timeout /t 10 /nobreak >nul

echo.
echo 🚀 Запуск Go Backend...
cd backend
start "Go Backend" cmd /c "go run main.go > ..\logs\go-backend.log 2>&1"
echo ✓ Go сервер запущен
cd ..

echo.
echo ================================================
echo ✓ Все сервисы успешно запущены!
echo ================================================
echo.
echo 📊 Информация о сервисах:
echo   • Python AI Service: http://localhost:5000
echo   • Go Backend:        http://localhost:8080
echo   • Веб-интерфейс:     http://localhost:8080
echo.
echo 📝 Логи:
echo   • Python: logs\python-service.log
echo   • Go:     logs\go-backend.log
echo.
echo 🛑 Для остановки закройте окна сервисов
echo.
echo 🌐 Откройте http://localhost:8080 в браузере
echo ================================================
echo.
pause
