#!/bin/bash

# Скрипт для остановки всех сервисов проекта AI Chat

echo "================================================"
echo "Остановка AI Chat сервисов"
echo "================================================"

# Функция для безопасной остановки процесса
stop_process() {
    local PID=$1
    local NAME=$2

    if [ -z "$PID" ]; then
        echo "⚠️  PID для $NAME не найден"
        return
    fi

    if ps -p $PID > /dev/null 2>&1; then
        echo "🛑 Остановка $NAME (PID: $PID)..."
        kill $PID
        sleep 2

        # Проверка что процесс завершился
        if ps -p $PID > /dev/null 2>&1; then
            echo "⚠️  Принудительная остановка $NAME..."
            kill -9 $PID
        fi

        echo "✓ $NAME остановлен"
    else
        echo "ℹ️  $NAME уже не запущен (PID: $PID)"
    fi
}

# Остановка Go сервера
if [ -f "logs/go.pid" ]; then
    GO_PID=$(cat logs/go.pid)
    stop_process $GO_PID "Go Backend"
    rm logs/go.pid
else
    echo "ℹ️  Go Backend: PID файл не найден"
fi

# Остановка Python сервиса
if [ -f "logs/python.pid" ]; then
    PYTHON_PID=$(cat logs/python.pid)
    stop_process $PYTHON_PID "Python AI Service"
    rm logs/python.pid
else
    echo "ℹ️  Python AI Service: PID файл не найден"
fi

# Дополнительная очистка - поиск процессов по портам
echo ""
echo "🔍 Проверка процессов на портах..."

# Проверка порта 8080 (Go)
GO_PORT_PID=$(lsof -ti:8080 2>/dev/null)
if [ ! -z "$GO_PORT_PID" ]; then
    echo "⚠️  Найден процесс на порту 8080: $GO_PORT_PID"
    kill $GO_PORT_PID 2>/dev/null
fi

# Проверка порта 5000 (Python)
PYTHON_PORT_PID=$(lsof -ti:5000 2>/dev/null)
if [ ! -z "$PYTHON_PORT_PID" ]; then
    echo "⚠️  Найден процесс на порту 5000: $PYTHON_PORT_PID"
    kill $PYTHON_PORT_PID 2>/dev/null
fi

echo ""
echo "================================================"
echo "✓ Все сервисы остановлены"
echo "================================================"
