from flask import Flask, request, jsonify
from flask_cors import CORS
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

class GemmaModel:
    def __init__(self, model_name="google/gemma-2b-it"):
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Используется устройство: {self.device}")

    def load_model(self):
        """Загрузка модели Gemma"""
        try:
            logger.info(f"Загрузка модели {self.model_name}...")

            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                trust_remote_code=True
            )

            logger.info("Токенизатор загружен успешно")

            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                device_map="auto" if self.device == "cuda" else None,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                trust_remote_code=True,
                low_cpu_mem_usage=True
            )

            if self.device == "cpu":
                self.model = self.model.to(self.device)

            self.model.eval()

            logger.info(f"Модель успешно загружена на {self.device}")
            return True

        except Exception as e:
            logger.error(f"Ошибка при загрузке модели: {e}")
            return False

    def generate_response(self, prompt, max_length=512, temperature=0.7):
        """Генерация ответа от модели"""
        if self.model is None or self.tokenizer is None:
            raise Exception("Модель не загружена")

        try:
            # Формируем промпт в формате чата
            chat_prompt = f"<start_of_turn>user\n{prompt}<end_of_turn>\n<start_of_turn>model\n"

            inputs = self.tokenizer(
                chat_prompt,
                return_tensors="pt",
                truncation=True,
                max_length=1024
            ).to(self.device)

            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_length,
                    temperature=temperature,
                    do_sample=True,
                    top_p=0.9,
                    top_k=50,
                    pad_token_id=self.tokenizer.pad_token_id,
                    eos_token_id=self.tokenizer.eos_token_id
                )

            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

            # Извлекаем только ответ модели
            if "<start_of_turn>model" in response:
                response = response.split("<start_of_turn>model")[-1].strip()

            # Убираем промпт пользователя из ответа
            if prompt in response:
                response = response.replace(prompt, "").strip()

            return response

        except Exception as e:
            logger.error(f"Ошибка при генерации ответа: {e}")
            raise

# Инициализация модели
gemma = GemmaModel()
model_loaded = False

@app.route('/health', methods=['GET'])
def health_check():
    """Проверка состояния сервиса"""
    return jsonify({
        'status': 'healthy' if model_loaded else 'loading',
        'model': gemma.model_name,
        'device': gemma.device
    }), 200

@app.route('/generate', methods=['POST'])
def generate():
    """Эндпоинт для генерации ответа"""
    if not model_loaded:
        return jsonify({
            'error': 'Модель еще не загружена. Пожалуйста, подождите...'
        }), 503

    try:
        data = request.get_json()

        if not data or 'prompt' not in data:
            return jsonify({
                'error': 'Поле "prompt" обязательно'
            }), 400

        prompt = data['prompt']
        max_length = data.get('max_length', 512)
        temperature = data.get('temperature', 0.7)

        logger.info(f"Получен запрос: {prompt[:50]}...")

        response = gemma.generate_response(prompt, max_length, temperature)

        logger.info(f"Ответ сгенерирован: {response[:50]}...")

        return jsonify({
            'response': response,
            'model': gemma.model_name
        }), 200

    except Exception as e:
        logger.error(f"Ошибка при обработке запроса: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@app.route('/info', methods=['GET'])
def info():
    """Информация о модели"""
    return jsonify({
        'model_name': gemma.model_name,
        'device': gemma.device,
        'cuda_available': torch.cuda.is_available(),
        'model_loaded': model_loaded
    }), 200

def initialize():
    """Инициализация приложения"""
    global model_loaded

    logger.info("=" * 50)
    logger.info("Запуск AI сервиса с моделью Gemma")
    logger.info("=" * 50)

    model_loaded = gemma.load_model()

    if model_loaded:
        logger.info("✓ Модель успешно загружена и готова к работе")
    else:
        logger.error("✗ Не удалось загрузить модель")
        logger.error("Сервис будет запущен, но генерация будет недоступна")

if __name__ == '__main__':
    initialize()

    port = 5000
    logger.info(f"🚀 Запуск Flask сервера на порту {port}")
    logger.info(f"📡 Эндпоинты:")
    logger.info(f"  - POST http://localhost:{port}/generate - генерация ответа")
    logger.info(f"  - GET  http://localhost:{port}/health - проверка здоровья")
    logger.info(f"  - GET  http://localhost:{port}/info - информация о модели")

    app.run(host='0.0.0.0', port=port, debug=False)
