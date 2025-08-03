"""
Менеджер отмены LLM запросов для экономии денег
"""

import asyncio
import logging
import signal
import sys
from typing import Set, Dict, Any
from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)


class CancellationManager:
    """
    Менеджер отмены всех активных LLM запросов при остановке приложения
    Критично для экономии денег - предотвращает продолжение запросов после остановки
    """
    
    def __init__(self):
        self.active_tasks: Set[asyncio.Task] = set()
        self.is_shutting_down = False
        self._setup_signal_handlers()
        
        logger.info("🛡️ CancellationManager инициализирован - защита от лишних LLM запросов активна")
    
    def _setup_signal_handlers(self):
        """Настройка обработчиков сигналов для отмены запросов"""
        try:
            # Обработка SIGINT (Ctrl+C)
            signal.signal(signal.SIGINT, self._signal_handler)
            # Обработка SIGTERM (остановка сервиса)
            signal.signal(signal.SIGTERM, self._signal_handler)
            logger.info("🛡️ Обработчики сигналов настроены для отмены LLM запросов")
        except Exception as e:
            logger.warning(f"⚠️ Не удалось настроить обработчики сигналов: {e}")
    
    def _signal_handler(self, signum, frame):
        """Обработчик сигналов остановки"""
        logger.warning(f"🚨 Получен сигнал {signum} - отменяем все LLM запросы!")
        self.cancel_all_requests()
        sys.exit(0)
    
    def cancel_all_requests(self):
        """Отмена всех активных LLM запросов"""
        self.is_shutting_down = True
        cancelled_count = 0
        
        logger.warning(f"🚨 ОТМЕНА ВСЕХ LLM ЗАПРОСОВ! Активных задач: {len(self.active_tasks)}")
        
        for task in self.active_tasks.copy():
            if not task.done():
                task.cancel()
                cancelled_count += 1
                logger.info(f"❌ Отменен LLM запрос: {task.get_name()}")
        
        self.active_tasks.clear()
        
        if cancelled_count > 0:
            logger.warning(f"💰 ЭКОНОМИЯ ДЕНЕГ: Отменено {cancelled_count} LLM запросов!")
        else:
            logger.info("✅ Нет активных LLM запросов для отмены")
    
    @asynccontextmanager
    async def track_request(self, request_name: str = "llm_request"):
        """Контекстный менеджер для отслеживания LLM запроса"""
        if self.is_shutting_down:
            logger.warning(f"🚫 Приложение завершается - отклоняем новый LLM запрос: {request_name}")
            raise asyncio.CancelledError("Application is shutting down")
        
        # Создаем задачу для текущего запроса
        current_task = asyncio.current_task()
        if current_task:
            current_task.set_name(request_name)
            self.active_tasks.add(current_task)
            logger.debug(f"📝 Отслеживаем LLM запрос: {request_name}")
        
        try:
            yield
        except asyncio.CancelledError:
            logger.info(f"❌ LLM запрос отменен: {request_name}")
            raise
        except Exception as e:
            logger.error(f"💥 Ошибка в LLM запросе {request_name}: {e}")
            raise
        finally:
            # Удаляем задачу из отслеживания
            if current_task and current_task in self.active_tasks:
                self.active_tasks.remove(current_task)
                logger.debug(f"✅ Завершен LLM запрос: {request_name}")
    
    def check_cancellation(self):
        """Проверка на отмену - вызывать в длительных операциях"""
        if self.is_shutting_down:
            logger.warning("🚫 Операция прервана - приложение завершается")
            raise asyncio.CancelledError("Application is shutting down")
    
    def get_active_requests_count(self) -> int:
        """Получить количество активных запросов"""
        return len(self.active_tasks)
    
    def get_status(self) -> Dict[str, Any]:
        """Получить статус менеджера"""
        return {
            "active_requests": len(self.active_tasks),
            "is_shutting_down": self.is_shutting_down,
            "request_names": [task.get_name() for task in self.active_tasks if not task.done()]
        }


# Глобальный экземпляр менеджера отмены
cancellation_manager = CancellationManager()


def get_cancellation_manager() -> CancellationManager:
    """Получить глобальный менеджер отмены"""
    return cancellation_manager
