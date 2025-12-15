# API Примеры использования

Примеры взаимодействия с API сервисов проекта AI Chat.

## Python AI Service (Port 5000)

### Проверка здоровья сервиса

**Request:**
```bash
curl http://localhost:5000/health
```

**Response:**
```json
{
  "status": "healthy",
  "model": "google/gemma-2b-it",
  "device": "cuda"
}
```

---

### Получение информации о модели

**Request:**
```bash
curl http://localhost:5000/info
```

**Response:**
```json
{
  "model_name": "google/gemma-2b-it",
  "device": "cuda",
  "cuda_available": true,
  "model_loaded": true
}
```

---

### Генерация ответа (базовый пример)

**Request:**
```bash
curl -X POST http://localhost:5000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Привет! Как дела?"
  }'
```

**Response:**
```json
{
  "response": "Привет! У меня всё отлично, спасибо! Я готов помочь вам с любыми вопросами.",
  "model": "google/gemma-2b-it"
}
```

---

### Генерация с параметрами

**Request:**
```bash
curl -X POST http://localhost:5000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Напиши короткое стихотворение про осень",
    "max_length": 256,
    "temperature": 0.8
  }'
```

**Response:**
```json
{
  "response": "Осень золотая, листья падают с небес...",
  "model": "google/gemma-2b-it"
}
```

---

### Пример программного кода (Python)

```python
import requests
import json

def ask_ai(prompt, max_length=512, temperature=0.7):
    url = "http://localhost:5000/generate"

    payload = {
        "prompt": prompt,
        "max_length": max_length,
        "temperature": temperature
    }

    response = requests.post(url, json=payload)

    if response.status_code == 200:
        data = response.json()
        return data['response']
    else:
        return f"Ошибка: {response.status_code}"

# Использование
answer = ask_ai("Расскажи интересный факт про космос")
print(answer)
```

---

### Пример программного кода (JavaScript/Node.js)

```javascript
const axios = require('axios');

async function askAI(prompt, maxLength = 512, temperature = 0.7) {
    try {
        const response = await axios.post('http://localhost:5000/generate', {
            prompt: prompt,
            max_length: maxLength,
            temperature: temperature
        });

        return response.data.response;
    } catch (error) {
        console.error('Ошибка:', error.message);
        return null;
    }
}

// Использование
(async () => {
    const answer = await askAI('Расскажи интересный факт про космос');
    console.log(answer);
})();
```

---

### Пример программного кода (Go)

```go
package main

import (
    "bytes"
    "encoding/json"
    "fmt"
    "io"
    "net/http"
)

type AIRequest struct {
    Prompt      string  `json:"prompt"`
    MaxLength   int     `json:"max_length"`
    Temperature float64 `json:"temperature"`
}

type AIResponse struct {
    Response string `json:"response"`
    Model    string `json:"model"`
}

func askAI(prompt string) (string, error) {
    url := "http://localhost:5000/generate"

    reqBody := AIRequest{
        Prompt:      prompt,
        MaxLength:   512,
        Temperature: 0.7,
    }

    jsonData, err := json.Marshal(reqBody)
    if err != nil {
        return "", err
    }

    resp, err := http.Post(url, "application/json", bytes.NewBuffer(jsonData))
    if err != nil {
        return "", err
    }
    defer resp.Body.Close()

    body, err := io.ReadAll(resp.Body)
    if err != nil {
        return "", err
    }

    var aiResp AIResponse
    err = json.Unmarshal(body, &aiResp)
    if err != nil {
        return "", err
    }

    return aiResp.Response, nil
}

func main() {
    answer, err := askAI("Расскажи интересный факт про космос")
    if err != nil {
        fmt.Println("Ошибка:", err)
        return
    }

    fmt.Println(answer)
}
```

---

## Go Backend (Port 8080)

### Проверка здоровья сервиса

**Request:**
```bash
curl http://localhost:8080/health
```

**Response:**
```json
{
  "status": "healthy",
  "python_service": "available"
}
```

---

### WebSocket соединение (JavaScript)

```javascript
const ws = new WebSocket('ws://localhost:8080/ws');

ws.onopen = () => {
    console.log('Подключено');

    // Отправка сообщения
    ws.send(JSON.stringify({
        type: 'message',
        content: 'Привет, AI!'
    }));
};

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);

    if (data.type === 'response') {
        console.log('AI ответ:', data.content);
    } else if (data.type === 'error') {
        console.error('Ошибка:', data.content);
    }
};

ws.onerror = (error) => {
    console.error('WebSocket ошибка:', error);
};

ws.onclose = () => {
    console.log('Отключено');
};
```

---

## Параметры генерации

### max_length (длина ответа)

- **Описание**: Максимальное количество токенов в ответе
- **Диапазон**: 50 - 2048
- **Рекомендации**:
  - `128-256` - короткие ответы
  - `256-512` - средние ответы (по умолчанию)
  - `512-1024` - длинные ответы
  - `1024-2048` - очень длинные ответы

**Пример:**
```bash
curl -X POST http://localhost:5000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Кратко объясни квантовую физику",
    "max_length": 200
  }'
```

---

### temperature (креативность)

- **Описание**: Контролирует случайность генерации
- **Диапазон**: 0.1 - 2.0
- **Рекомендации**:
  - `0.1-0.3` - очень предсказуемо, фактично
  - `0.4-0.6` - сбалансировано
  - `0.7-0.9` - креативно (по умолчанию)
  - `1.0-2.0` - очень креативно, может быть непредсказуемо

**Примеры:**

**Низкая температура (фактичный ответ):**
```bash
curl -X POST http://localhost:5000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Что такое Python?",
    "temperature": 0.3
  }'
```

**Высокая температура (креативный ответ):**
```bash
curl -X POST http://localhost:5000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Напиши фантастическую историю",
    "temperature": 0.9
  }'
```

---

## Примеры использования

### Вопрос-ответ

```bash
curl -X POST http://localhost:5000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Какая столица Франции?",
    "max_length": 100,
    "temperature": 0.3
  }'
```

---

### Написание кода

```bash
curl -X POST http://localhost:5000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Напиши функцию на Python для сортировки списка",
    "max_length": 300,
    "temperature": 0.5
  }'
```

---

### Креативное письмо

```bash
curl -X POST http://localhost:5000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Напиши короткую сказку про робота",
    "max_length": 500,
    "temperature": 0.8
  }'
```

---

### Объяснение концепций

```bash
curl -X POST http://localhost:5000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Объясни простыми словами, как работает интернет",
    "max_length": 400,
    "temperature": 0.6
  }'
```

---

### Перевод текста

```bash
curl -X POST http://localhost:5000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Переведи на английский: Привет, как дела?",
    "max_length": 100,
    "temperature": 0.3
  }'
```

---

### Суммаризация текста

```bash
curl -X POST http://localhost:5000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Кратко перескажи: [длинный текст]",
    "max_length": 200,
    "temperature": 0.5
  }'
```

---

## Обработка ошибок

### Сервис недоступен

**Request:**
```bash
curl http://localhost:5000/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Test"}'
```

**Response (503):**
```json
{
  "error": "Модель еще не загружена. Пожалуйста, подождите..."
}
```

---

### Отсутствует обязательное поле

**Request:**
```bash
curl -X POST http://localhost:5000/generate \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Response (400):**
```json
{
  "error": "Поле \"prompt\" обязательно"
}
```

---

### Ошибка генерации

**Response (500):**
```json
{
  "error": "Ошибка при генерации ответа: [детали ошибки]"
}
```

---

## Советы по использованию

1. **Четкие промпты**: Чем конкретнее вопрос, тем лучше ответ
2. **Контекст**: Предоставляйте достаточно контекста в промпте
3. **Длина**: Используйте подходящий `max_length` для задачи
4. **Температура**: Настраивайте для баланса между точностью и креативностью
5. **Повторы**: Если ответ не устраивает, попробуйте переформулировать вопрос
6. **Таймауты**: Для больших `max_length` увеличьте таймауты в клиенте

---

## Batch обработка (пример на Python)

```python
import requests
import json

def process_batch(prompts, max_length=512, temperature=0.7):
    url = "http://localhost:5000/generate"
    results = []

    for i, prompt in enumerate(prompts, 1):
        print(f"Обработка {i}/{len(prompts)}...")

        payload = {
            "prompt": prompt,
            "max_length": max_length,
            "temperature": temperature
        }

        try:
            response = requests.post(url, json=payload, timeout=60)
            if response.status_code == 200:
                data = response.json()
                results.append({
                    "prompt": prompt,
                    "response": data['response'],
                    "success": True
                })
            else:
                results.append({
                    "prompt": prompt,
                    "error": f"HTTP {response.status_code}",
                    "success": False
                })
        except Exception as e:
            results.append({
                "prompt": prompt,
                "error": str(e),
                "success": False
            })

    return results

# Использование
prompts = [
    "Что такое машинное обучение?",
    "Расскажи про квантовые компьютеры",
    "Как работает блокчейн?"
]

results = process_batch(prompts)

for result in results:
    print(f"\nВопрос: {result['prompt']}")
    if result['success']:
        print(f"Ответ: {result['response']}")
    else:
        print(f"Ошибка: {result['error']}")
```

---

**Документация обновлена: 2024**
