#!/bin/bash

# Скрипт для запуска всех сервисов проекта AI Chat

echo "================================================"
echo "Запуск AI Chat с Gemma"
echo "================================================"

# Проверка наличия Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python не найден. Установите Python 3.8+"
    exit 1
fi

# Проверка наличия Go
if ! command -v go &> /dev/null; then
    echo "❌ Go не найден. Установите Go 1.21+"
    exit 1
fi

# Проверка виртуального окружения Python
if [ ! -d "python-ai-service/venv" ]; then
    echo "⚠️  Виртуальное окружение не найдено"
    echo "Создание виртуального окружения..."
    cd python-ai-service
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    cd ..
fi

# Создание директории для логов
mkdir -p logs

echo ""
echo "📦 Запуск Python AI Service..."
cd python-ai-service
source venv/bin/activate
nohup python app.py > ../logs/python-service.log 2>&1 &
PYTHON_PID=$!
echo "✓ Python сервис запущен (PID: $PYTHON_PID)"
cd ..

# Ждем пока Python сервис запустится
echo "⏳ Ожидание готовности Python сервиса..."
sleep 5

# Проверка доступности Python сервиса
for i in {1..30}; do
    if curl -s http://localhost:5000/health > /dev/null 2>&1; then
        echo "✓ Python сервис готов"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "❌ Python сервис не отвечает. Проверьте logs/python-service.log"
        exit 1
    fi
    sleep 2
done

echo ""
echo "🚀 Запуск Go Backend..."
cd backend
nohup go run main.go > ../logs/go-backend.log 2>&1 &
GO_PID=$!
echo "✓ Go сервер запущен (PID: $GO_PID)"
cd ..

# Сохранение PID-ов
echo $PYTHON_PID > logs/python.pid
echo $GO_PID > logs/go.pid

echo ""
echo "================================================"
echo "✓ Все сервисы успешно запущены!"
echo "================================================"
echo ""
echo "📊 Информация о сервисах:"
echo "  • Python AI Service: http://localhost:5000"
echo "  • Go Backend:        http://localhost:8080"
echo "  • Веб-интерфейс:     http://localhost:8080"
echo ""
echo "📝 Логи:"
echo "  • Python: logs/python-service.log"
echo "  • Go:     logs/go-backend.log"
echo ""
echo "🛑 Для остановки используйте: ./stop.sh"
echo ""
echo "🌐 Откройте http://localhost:8080 в браузере"
echo "================================================"
