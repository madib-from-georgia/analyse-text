#!/usr/bin/env python3
"""
Демонстрация системы отмены LLM запросов
"""

import asyncio
import logging
import signal
import sys
from app.services.llm_nlp.core.cancellation_manager import get_cancellation_manager

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def simulate_llm_request(request_id: int, duration: float = 3.0):
    """Имитация LLM запроса"""
    cancellation_manager = get_cancellation_manager()
    
    try:
        async with cancellation_manager.track_request(f"demo_request_{request_id}"):
            logger.info(f"🚀 Запуск LLM запроса {request_id} (длительность: {duration}s)")
            
            # Имитируем обработку с проверками отмены
            for i in range(int(duration * 10)):
                await asyncio.sleep(0.1)
                cancellation_manager.check_cancellation()
                
                if i % 10 == 0:  # Каждую секунду
                    logger.info(f"📊 Запрос {request_id}: обработка... ({i/10:.1f}s)")
            
            logger.info(f"✅ LLM запрос {request_id} завершен успешно!")
            return f"Результат запроса {request_id}"
            
    except asyncio.CancelledError:
        logger.warning(f"❌ LLM запрос {request_id} отменен!")
        raise


async def demo_multiple_requests():
    """Демонстрация нескольких параллельных запросов"""
    logger.info("🎯 ДЕМОНСТРАЦИЯ: Запуск нескольких LLM запросов")
    
    # Запускаем несколько параллельных запросов
    tasks = []
    for i in range(3):
        task = asyncio.create_task(simulate_llm_request(i + 1, duration=5.0))
        tasks.append(task)
    
    try:
        # Ждем завершения всех задач
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        logger.info("📋 Результаты:")
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"  Запрос {i+1}: ОШИБКА - {result}")
            else:
                logger.info(f"  Запрос {i+1}: {result}")
                
    except asyncio.CancelledError:
        logger.warning("🚨 Все запросы отменены!")


async def demo_cancellation_on_signal():
    """Демонстрация отмены по сигналу"""
    logger.info("🛡️ ДЕМОНСТРАЦИЯ: Система отмены LLM запросов")
    logger.info("💡 Нажмите Ctrl+C для отмены всех запросов")
    
    cancellation_manager = get_cancellation_manager()
    
    # Показываем статус
    status = cancellation_manager.get_status()
    logger.info(f"📊 Начальный статус: {status}")
    
    try:
        await demo_multiple_requests()
    except KeyboardInterrupt:
        logger.warning("🚨 Получен сигнал прерывания!")
    except Exception as e:
        logger.error(f"💥 Ошибка: {e}")
    finally:
        # Показываем финальный статус
        final_status = cancellation_manager.get_status()
        logger.info(f"📊 Финальный статус: {final_status}")


def main():
    """Главная функция демонстрации"""
    logger.info("🎬 НАЧАЛО ДЕМОНСТРАЦИИ СИСТЕМЫ ОТМЕНЫ LLM ЗАПРОСОВ")
    logger.info("=" * 60)
    
    try:
        # Запускаем демонстрацию
        asyncio.run(demo_cancellation_on_signal())
        
    except KeyboardInterrupt:
        logger.warning("🚨 Демонстрация прервана пользователем")
    except Exception as e:
        logger.error(f"💥 Критическая ошибка: {e}")
    finally:
        logger.info("=" * 60)
        logger.info("🎬 КОНЕЦ ДЕМОНСТРАЦИИ")
        logger.info("💰 Система отмены защищает от лишних трат на LLM!")


if __name__ == "__main__":
    main()
