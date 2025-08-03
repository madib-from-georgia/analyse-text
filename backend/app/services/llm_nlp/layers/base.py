"""
Базовый класс для всех слоев обработки LLM-основанного NLP модуля
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
import logging
import json
import asyncio
from ..core.exceptions import ProcessingError, LLMConnectionError
from ..core.cancellation_manager import get_cancellation_manager
from ..monitoring import get_metrics_collector

logger = logging.getLogger(__name__)


class BaseLayer(ABC):
    """Базовый класс для всех слоев обработки"""
    
    def __init__(self, ai_router):
        self.ai_router = ai_router
        self.layer_name = self.__class__.__name__.lower().replace('layer', '')
        logger.info(f"🔧 Инициализирован {self.layer_name} слой")
    
    @abstractmethod
    async def process(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Основная обработка слоя"""
        pass
    
    @abstractmethod
    async def refine_result(self, result: Dict[str, Any], 
                          suggestions: List[str]) -> Dict[str, Any]:
        """Улучшение результата на основе валидации"""
        pass
    
    @abstractmethod
    def get_prompts(self) -> Dict[str, str]:
        """Получение промптов для слоя"""
        pass
    
    async def _call_llm(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """Вызов LLM с обработкой ошибок и retry механизмом + защита от лишних трат"""
        max_retries = kwargs.get('max_retries', 3)
        base_delay = kwargs.get('base_delay', 1.0)
        
        cancellation_manager = get_cancellation_manager()
        request_name = f"{self.layer_name}_llm_request"
        
        for attempt in range(max_retries):
            try:
                # Проверяем отмену перед каждой попыткой
                cancellation_manager.check_cancellation()
                
                # Отслеживаем LLM запрос для возможности отмены
                async with cancellation_manager.track_request(f"{request_name}_attempt_{attempt+1}"):
                    logger.info(f"💰 Начинаем LLM запрос: {request_name} (попытка {attempt+1})")
                    
                    # Начинаем отслеживание LLM запроса для метрик
                    get_metrics_collector().track_llm_request_start(
                        request_id=f"{request_name}_attempt_{attempt+1}",
                        model_name="unknown",  # Будет определено позже
                        provider="unknown",    # Будет определено позже
                        request_type="nlp_layer_processing"
                    )
                    
                    # Используем ai_router объект
                    response = await self.ai_router.route_request(
                        analysis_type="nlp_layer_processing",
                        character_context=prompt,
                        character_name="System"
                    )
                    
                    logger.info(f"✅ LLM запрос завершен: {request_name}")
                    
                    # Извлекаем информацию о модели и провайдере из ответа
                    model_name = "unknown"
                    provider = "unknown"
                    success = response.get("success", False)
                    if success and "data" in response:
                        data = response["data"]
                        model_name = data.get("model", model_name)
                        provider = data.get("provider", data.get("ai_service", provider))
                    
                    # Обновляем информацию о модели и провайдере для метрик
                    get_metrics_collector().update_llm_request_model_info(
                        request_id=f"{request_name}_attempt_{attempt+1}",
                        model_name=model_name,
                        provider=provider
                    )
                    
                    # Завершаем отслеживание LLM запроса для метрик
                    error_message = response.get("error") if not success else None
                    get_metrics_collector().track_llm_request_end(
                        request_id=f"{request_name}_attempt_{attempt+1}",
                        success=success,
                        error_message=error_message
                    )
                
                if response.get("success") and "data" in response:
                    return response["data"]
                else:
                    error_msg = response.get("error", "Unknown LLM error")
                    logger.warning(f"⚠️ LLM ответ неуспешен в {self.layer_name}: {error_msg}")
                    
                    if attempt < max_retries - 1:
                        delay = base_delay * (2 ** attempt)
                        logger.info(f"⏳ Повторная попытка через {delay:.1f} сек...")
                        await asyncio.sleep(delay)
                        continue
                    else:
                        raise LLMConnectionError(
                            f"LLM не вернул успешный результат после {max_retries} попыток",
                            retry_count=max_retries
                        )
                        
            except json.JSONDecodeError as e:
                # Обновляем информацию о модели и провайдере для метрик (в случае ошибки оставляем unknown)
                get_metrics_collector().update_llm_request_model_info(
                    request_id=f"{request_name}_attempt_{attempt+1}",
                    model_name="unknown",
                    provider="unknown"
                )
                
                # Завершаем отслеживание LLM запроса для метрик при ошибке
                get_metrics_collector().track_llm_request_end(
                    request_id=f"{request_name}_attempt_{attempt+1}",
                    success=False,
                    error_message=str(e)
                )
                
                logger.error(f"❌ Ошибка парсинга JSON в {self.layer_name}: {e}")
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt)
                    await asyncio.sleep(delay)
                    continue
                else:
                    raise ProcessingError(
                        f"Ошибка парсинга JSON после {max_retries} попыток: {e}",
                        layer=self.layer_name,
                        attempt=attempt + 1
                    )
                    
            except asyncio.CancelledError:
                # Обновляем информацию о модели и провайдере для метрик (в случае отмены оставляем unknown)
                get_metrics_collector().update_llm_request_model_info(
                    request_id=f"{request_name}_attempt_{attempt+1}",
                    model_name="unknown",
                    provider="unknown"
                )
                
                # Завершаем отслеживание LLM запроса для метрик при отмене
                get_metrics_collector().track_llm_request_end(
                    request_id=f"{request_name}_attempt_{attempt+1}",
                    success=False,
                    error_message="Cancelled"
                )
                
                logger.warning(f"💰 ЭКОНОМИЯ ДЕНЕГ: LLM запрос {request_name} отменен!")
                raise  # Пробрасываем отмену дальше
            except Exception as e:
                import traceback
                # Обновляем информацию о модели и провайдере для метрик (в случае ошибки оставляем unknown)
                get_metrics_collector().update_llm_request_model_info(
                    request_id=f"{request_name}_attempt_{attempt+1}",
                    model_name="unknown",
                    provider="unknown"
                )
                
                # Завершаем отслеживание LLM запроса для метрик при ошибке
                get_metrics_collector().track_llm_request_end(
                    request_id=f"{request_name}_attempt_{attempt+1}",
                    success=False,
                    error_message=str(e)
                )
                
                logger.error(f"❌ Ошибка LLM вызова в {self.layer_name}, попытка {attempt + 1}: {e}")
                logger.error(f"❌ Полная трассировка: {traceback.format_exc()}")
                logger.error(f"❌ Тип ошибки: {type(e).__name__}")
                logger.error(f"❌ Аргументы ошибки: {e.args}")
                if attempt < max_retries - 1:
                    # Проверяем отмену перед задержкой
                    cancellation_manager.check_cancellation()
                    delay = base_delay * (2 ** attempt)
                    logger.info(f"⏳ Ожидание {delay:.1f} сек перед повторной попыткой...")
                    await asyncio.sleep(delay)
                    continue
                else:
                    raise LLMConnectionError(
                        f"Критическая ошибка LLM после {max_retries} попыток: {e}",
                        retry_count=max_retries
                    )
        
        # Этот код не должен выполняться, но на всякий случай
        raise ProcessingError(f"Неожиданная ошибка в {self.layer_name} слое")
    
    def _validate_json_structure(self, data: Dict[str, Any], required_keys: List[str]) -> bool:
        """Локальная валидация структуры JSON"""
        if not isinstance(data, dict):
            return False
        
        for key in required_keys:
            if key not in data:
                logger.warning(f"⚠️ Отсутствует обязательный ключ '{key}' в {self.layer_name}")
                return False
        
        return True
    
    def _extract_quality_score(self, result: Dict[str, Any]) -> float:
        """Извлечение оценки качества из результата"""
        quality_assessment = result.get('quality_assessment', {})
        
        # Ищем различные варианты названий оценки качества
        quality_keys = [
            f'{self.layer_name}_completeness',
            'completeness',
            'confidence',
            'quality_score',
            'overall_score'
        ]
        
        for key in quality_keys:
            if key in quality_assessment:
                score = quality_assessment[key]
                if isinstance(score, (int, float)) and 0 <= score <= 1:
                    return float(score)
        
        # Если не найдено, возвращаем средний скор
        logger.warning(f"⚠️ Не найдена оценка качества в {self.layer_name}, используем 0.8")
        return 0.8
    
    def _log_processing_start(self, text_length: int, context_keys: List[str]):
        """Логирование начала обработки"""
        logger.info(f"🚀 Начинаем обработку {self.layer_name} слоя")
        logger.info(f"📄 Длина текста: {text_length} символов")
        logger.info(f"🔗 Контекст: {', '.join(context_keys) if context_keys else 'отсутствует'}")
    
    def _log_processing_end(self, result_size: int, quality_score: float):
        """Логирование завершения обработки"""
        logger.info(f"✅ {self.layer_name.capitalize()} слой завершен")
        logger.info(f"📊 Размер результата: {result_size} элементов")
        logger.info(f"🎯 Оценка качества: {quality_score:.2%}")
    
    async def _safe_json_parse(self, response_text: str) -> Dict[str, Any]:
        """Безопасный парсинг JSON с обработкой ошибок"""
        try:
            # Пытаемся парсить как есть
            return json.loads(response_text)
        except json.JSONDecodeError:
            # Пытаемся найти JSON в тексте
            import re
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except json.JSONDecodeError:
                    pass
            
            # Если ничего не получилось, возвращаем ошибку
            raise ProcessingError(
                f"Не удалось распарсить JSON ответ в {self.layer_name} слое",
                layer=self.layer_name
            )
