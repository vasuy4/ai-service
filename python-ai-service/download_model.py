#!/usr/bin/env python3
"""
Скрипт для предварительной загрузки модели Gemma.
Это позволит скачать модель один раз и использовать ее локально.
"""

import sys
import logging
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def download_model(model_name="google/gemma-2b-it"):
    """
    Загружает модель Gemma и сохраняет ее локально.

    Args:
        model_name: Название модели на HuggingFace
    """
    try:
        logger.info("=" * 60)
        logger.info(f"Загрузка модели: {model_name}")
        logger.info("=" * 60)

        # Проверяем доступность CUDA
        device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Используемое устройство: {device}")

        if device == "cuda":
            logger.info(f"GPU: {torch.cuda.get_device_name(0)}")
            logger.info(f"CUDA версия: {torch.version.cuda}")

        # Загружаем токенизатор
        logger.info("\n1. Загрузка токенизатора...")
        tokenizer = AutoTokenizer.from_pretrained(
            model_name,
            trust_remote_code=True
        )
        logger.info("✓ Токенизатор загружен успешно")

        # Загружаем модель
        logger.info("\n2. Загрузка модели (это может занять некоторое время)...")
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            device_map="auto" if device == "cuda" else None,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32,
            trust_remote_code=True,
            low_cpu_mem_usage=True
        )
        logger.info("✓ Модель загружена успешно")

        # Тестовая генерация
        logger.info("\n3. Тестовая генерация...")
        test_prompt = "<start_of_turn>user\nПривет! Как дела?<end_of_turn>\n<start_of_turn>model\n"

        inputs = tokenizer(test_prompt, return_tensors="pt").to(device)

        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=50,
                temperature=0.7,
                do_sample=True
            )

        response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        logger.info(f"Тестовый ответ: {response}")

        logger.info("\n" + "=" * 60)
        logger.info("✓ Модель успешно загружена и протестирована!")
        logger.info("=" * 60)
        logger.info("\nТеперь вы можете запустить AI сервис командой:")
        logger.info("  python app.py")

        return True

    except Exception as e:
        logger.error(f"\n✗ Ошибка при загрузке модели: {e}")
        logger.error("\nВозможные причины:")
        logger.error("1. Нет доступа к интернету")
        logger.error("2. Недостаточно места на диске")
        logger.error("3. Требуется аутентификация на HuggingFace")
        logger.error("\nДля доступа к Gemma моделям может потребоваться:")
        logger.error("  huggingface-cli login")
        return False

if __name__ == "__main__":
    model_name = "google/gemma-2b-it"

    if len(sys.argv) > 1:
        model_name = sys.argv[1]

    logger.info("Доступные модели Gemma:")
    logger.info("  - google/gemma-2b-it (рекомендуется, ~5GB)")
    logger.info("  - google/gemma-7b-it (большая, ~14GB)")
    logger.info(f"\nИспользуется: {model_name}")
    logger.info("Для выбора другой модели: python download_model.py <model_name>\n")

    success = download_model(model_name)
    sys.exit(0 if success else 1)
