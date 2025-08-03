"""
Менеджер повторных попыток для достижения 100% точности
Умные retry стратегии для минимизации LLM запросов
"""

import asyncio
import logging
from typing import Dict, Any, Optional, Callable, List
from datetime import datetime, timedelta
from ..core.models import QualityMetrics
from ..core.exceptions import ValidationError, QualityThresholdError

logger = logging.getLogger(__name__)


class RetryManager:
    """
    Менеджер повторных попыток для достижения 100% точности
    Умные retry стратегии для минимизации LLM запросов
    """
    
    def __init__(self):
        self.max_retries = {
            'structural': 2,    # Структурный анализ - простой
            'semantic': 2,      # Семантический анализ - средний
            'character': 4,     # КРИТИЧЕСКИ ВАЖНО - максимум retry
            'contextual': 2,    # Контекстуальный анализ - средний
            'relational': 2,    # Реляционный анализ - средний
            'integration': 3    # Интеграция результатов - важно
        }
        
        self.retry_delays = [1, 2, 5, 10]  # Экспоненциальная задержка
        self.quality_thresholds = {
            'structural': 0.95,
            'semantic': 0.95,
            'character': 1.0,    # 100% для атрибуции речи
            'contextual': 0.95,
            'relational': 0.95,
            'integration': 0.98
        }
        
        self.retry_statistics = {
            'total_retries': 0,
            'successful_retries': 0,
            'failed_retries': 0,
            'layer_retries': {}
        }
        
        logger.info("🔄 RetryManager инициализирован")
        logger.info(f"🎯 Пороги качества: {self.quality_thresholds}")
    
    async def execute_with_retry(self, 
                               layer_name: str,
                               operation: Callable,
                               validation_func: Callable,
                               *args, **kwargs) -> Any:
        """
        Выполнение операции с умными повторными попытками
        """
        
        max_attempts = self.max_retries.get(layer_name, 2)
        quality_threshold = self.quality_thresholds.get(layer_name, 0.95)
        
        logger.info(f"🔄 Начинаем выполнение {layer_name} (макс. {max_attempts} попыток)")
        
        last_error = None
        best_result = None
        best_quality = 0.0
        
        for attempt in range(max_attempts + 1):
            try:
                logger.info(f"🔄 {layer_name}: попытка {attempt + 1}/{max_attempts + 1}")
                
                # Выполняем операцию
                result = await operation(*args, **kwargs)
                
                # Валидируем результат
                quality_metrics = await validation_func(result)
                current_quality = quality_metrics.overall_score
                
                logger.info(f"📊 {layer_name}: качество {current_quality:.3f} "
                           f"(требуется {quality_threshold:.3f})")
                
                # Сохраняем лучший результат
                if current_quality > best_quality:
                    best_result = result
                    best_quality = current_quality
                
                # Проверяем достижение порога качества
                if current_quality >= quality_threshold:
                    logger.info(f"✅ {layer_name}: качество достигнуто за {attempt + 1} попыток")
                    self._update_retry_statistics(layer_name, attempt, True)
                    return result
                
                # Если не последняя попытка, ждем перед retry
                if attempt < max_attempts:
                    delay = self.retry_delays[min(attempt, len(self.retry_delays) - 1)]
                    logger.info(f"⏳ {layer_name}: ждем {delay}с перед следующей попыткой")
                    await asyncio.sleep(delay)
                
            except Exception as e:
                last_error = e
                logger.warning(f"❌ {layer_name}: ошибка в попытке {attempt + 1}: {str(e)}")
                
                if attempt < max_attempts:
                    delay = self.retry_delays[min(attempt, len(self.retry_delays) - 1)]
                    await asyncio.sleep(delay)
        
        # Все попытки исчерпаны
        self._update_retry_statistics(layer_name, max_attempts, False)
        
        # Для критически важного персонажного слоя - строгая проверка
        if layer_name == 'character' and best_quality < 1.0:
            logger.error(f"🚨 КРИТИЧЕСКАЯ ОШИБКА: {layer_name} не достиг 100% точности")
            raise QualityThresholdError(
                f"Персонажный слой не достиг 100% точности после {max_attempts + 1} попыток. "
                f"Лучший результат: {best_quality:.3f}"
            )
        
        # Для других слоев возвращаем лучший результат с предупреждением
        if best_result is not None:
            logger.warning(f"⚠️ {layer_name}: возвращаем лучший результат "
                          f"(качество {best_quality:.3f})")
            return best_result
        
        # Если нет результатов вообще
        error_msg = f"Все попытки {layer_name} завершились неудачей"
        if last_error:
            error_msg += f". Последняя ошибка: {str(last_error)}"
        
        logger.error(f"🚨 {error_msg}")
        raise ValidationError(error_msg)
    
    async def execute_with_progressive_refinement(self,
                                                layer_name: str,
                                                operation: Callable,
                                                validation_func: Callable,
                                                refinement_func: Callable,
                                                *args, **kwargs) -> Any:
        """
        Выполнение с прогрессивным улучшением вместо полного retry
        Экономит LLM запросы за счет улучшения существующего результата
        """
        
        logger.info(f"🔧 Прогрессивное улучшение для {layer_name}")
        
        # Первоначальное выполнение
        result = await operation(*args, **kwargs)
        quality_metrics = await validation_func(result)
        
        quality_threshold = self.quality_thresholds.get(layer_name, 0.95)
        max_refinements = 3
        
        for refinement in range(max_refinements):
            current_quality = quality_metrics.overall_score
            
            logger.info(f"🔧 {layer_name}: улучшение {refinement + 1}, "
                       f"качество {current_quality:.3f}")
            
            if current_quality >= quality_threshold:
                logger.info(f"✅ {layer_name}: качество достигнуто после {refinement} улучшений")
                return result
            
            # Улучшаем результат
            try:
                result = await refinement_func(result, quality_metrics)
                quality_metrics = await validation_func(result)
            except Exception as e:
                logger.warning(f"⚠️ {layer_name}: ошибка улучшения {refinement + 1}: {str(e)}")
                break
        
        # Проверяем финальное качество
        final_quality = quality_metrics.overall_score
        
        if layer_name == 'character' and final_quality < 1.0:
            raise QualityThresholdError(
                f"Персонажный слой не достиг 100% точности после улучшений. "
                f"Финальное качество: {final_quality:.3f}"
            )
        
        logger.info(f"🔧 {layer_name}: завершено с качеством {final_quality:.3f}")
        return result
    
    def _update_retry_statistics(self, layer_name: str, attempts: int, success: bool):
        """Обновление статистики повторных попыток"""
        
        self.retry_statistics['total_retries'] += attempts
        
        if success:
            self.retry_statistics['successful_retries'] += 1
        else:
            self.retry_statistics['failed_retries'] += 1
        
        if layer_name not in self.retry_statistics['layer_retries']:
            self.retry_statistics['layer_retries'][layer_name] = {
                'attempts': 0,
                'successes': 0,
                'failures': 0
            }
        
        layer_stats = self.retry_statistics['layer_retries'][layer_name]
        layer_stats['attempts'] += attempts
        
        if success:
            layer_stats['successes'] += 1
        else:
            layer_stats['failures'] += 1
    
    def get_retry_statistics(self) -> Dict[str, Any]:
        """Получение статистики повторных попыток"""
        
        total_operations = (self.retry_statistics['successful_retries'] + 
                          self.retry_statistics['failed_retries'])
        
        if total_operations == 0:
            return self.retry_statistics
        
        success_rate = self.retry_statistics['successful_retries'] / total_operations
        avg_retries = self.retry_statistics['total_retries'] / total_operations
        
        return {
            **self.retry_statistics,
            'success_rate': success_rate,
            'average_retries_per_operation': avg_retries
        }
    
    def should_use_progressive_refinement(self, layer_name: str, 
                                        current_quality: float) -> bool:
        """
        Определение необходимости прогрессивного улучшения
        """
        
        threshold = self.quality_thresholds.get(layer_name, 0.95)
        
        # Если качество близко к порогу, используем улучшение
        quality_gap = threshold - current_quality
        
        return 0.02 <= quality_gap <= 0.1  # Между 2% и 10% от порога
    
    def reset_statistics(self):
        """Сброс статистики"""
        
        self.retry_statistics = {
            'total_retries': 0,
            'successful_retries': 0,
            'failed_retries': 0,
            'layer_retries': {}
        }
        
        logger.info("🔄 Статистика retry сброшена")
