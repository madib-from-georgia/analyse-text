"""
Сборщик метрик для анализа производительности и качества
Детальная аналитика работы LLM-based NLP модуля
"""

import time
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from ..core.models import QualityMetrics, Perfect100NLPResult

from .log_formatter import (
    start_analysis_block,
    end_analysis_block,
    log_step,
    log_error,
    log_warning,
    log_success,
    log_info
)
logger = logging.getLogger(__name__)


@dataclass
class ProcessingMetrics:
    """Метрики обработки одного запроса"""
    request_id: str
    timestamp: datetime
    text_length: int
    total_processing_time: float
    layer_processing_times: Dict[str, float]
    llm_request_count: int
    cache_hits: int
    cache_misses: int
    retry_count: int
    quality_scores: Dict[str, float]
    success: bool
    error_message: Optional[str] = None

@dataclass
class LLMRequestMetrics:
    """Метрики отдельного LLM запроса"""
    request_id: str
    timestamp: datetime
    model_name: str
    provider: str
    processing_time: float
    success: bool
    error_message: Optional[str] = None
    request_type: Optional[str] = None


class MetricsCollector:
    """
    Сборщик метрик для анализа производительности и качества
    Детальная аналитика работы LLM-based NLP модуля
    """
    
    def __init__(self):
            self.metrics_history: List[ProcessingMetrics] = []
            self.current_session_metrics = {}
            
            # Новые метрики для LLM запросов
            self.llm_request_history: List[LLMRequestMetrics] = []
            self.llm_model_stats: Dict[str, Dict[str, Any]] = {}
            self.llm_provider_stats: Dict[str, Dict[str, Any]] = {}
            
            # Агрегированные метрики
            self.aggregated_metrics = {
                'total_requests': 0,
                'successful_requests': 0,
                'failed_requests': 0,
                'total_processing_time': 0.0,
                'total_llm_requests': 0,
                'successful_llm_requests': 0,
                'failed_llm_requests': 0,
                'total_cache_hits': 0,
                'total_cache_misses': 0,
                'total_retries': 0,
                'average_text_length': 0.0,
                'average_processing_time': 0.0,
                'average_llm_requests_per_text': 0.0,
                'cache_hit_rate': 0.0,
                'success_rate': 0.0
            }
            
            # Метрики по слоям
            self.layer_metrics = {
                'structural': {'total_time': 0.0, 'count': 0, 'avg_quality': 0.0},
                'semantic': {'total_time': 0.0, 'count': 0, 'avg_quality': 0.0},
                'character': {'total_time': 0.0, 'count': 0, 'avg_quality': 0.0},
                'contextual': {'total_time': 0.0, 'count': 0, 'avg_quality': 0.0},
                'relational': {'total_time': 0.0, 'count': 0, 'avg_quality': 0.0}
            }
            
            # Метрики качества
            self.quality_metrics = {
                'character_accuracy_avg': 0.0,
                'speech_attribution_accuracy_avg': 0.0,
                'structural_accuracy_avg': 0.0,
                'semantic_accuracy_avg': 0.0,
                'contextual_accuracy_avg': 0.0,
                'relational_accuracy_avg': 0.0,
                'overall_accuracy_avg': 0.0,
                'quality_violations': 0,
                'critical_failures': 0
            }
            
            # Временные метрики для текущего запроса
            self.current_request_start_time = None
            self.current_request_id = None
            self.current_layer_times = {}
            
            start_analysis_block(logger, "Инициализация MetricsCollector")
            log_info(logger, "📊 Агрегированные метрики инициализированы")
            log_info(logger, "📊 Метрики слоев инициализированы")
            log_info(logger, "📊 Метрики качества инициализированы")
            log_success(logger, "📈 MetricsCollector инициализирован")
            end_analysis_block(logger, "Инициализация MetricsCollector")
    
    def start_request_tracking(self, request_id: str, text_length: int):
        """
        Начало отслеживания обработки запроса
        """
        
        self.current_request_id = request_id
        self.current_request_start_time = time.time()
        self.current_layer_times = {}
        
        
        self.current_session_metrics[request_id] = {
            'text_length': text_length,
            'start_time': self.current_request_start_time,
            'llm_requests': 0,
            'cache_hits': 0,
            'cache_misses': 0,
            'retries': 0,
            'layer_times': {},
            'quality_scores': {}
        }
        
        start_analysis_block(logger, f"Отслеживание запроса {request_id}")
        log_info(logger, f"📄 Длина текста: {text_length}")
    def track_layer_processing(self, layer_name: str, processing_time: float,
                             quality_score: float):
        """
        Отслеживание обработки слоя
        """
        
        if not self.current_request_id:
            log_warning(logger, "📈 Попытка отследить слой без активного запроса")
            return
        
        request_metrics = self.current_session_metrics[self.current_request_id]
        request_metrics['layer_times'][layer_name] = processing_time
        request_metrics['quality_scores'][layer_name] = quality_score
        
        # Обновление метрик слоя
        if layer_name in self.layer_metrics:
            layer_stats = self.layer_metrics[layer_name]
            layer_stats['total_time'] += processing_time
            layer_stats['count'] += 1
            
            # Обновление средней качества
            current_avg = layer_stats['avg_quality']
            count = layer_stats['count']
            layer_stats['avg_quality'] = (current_avg * (count - 1) + quality_score) / count
        
        start_analysis_block(logger, f"Обработка слоя {layer_name}")
        log_info(logger, f"⏱️ Время обработки: {processing_time:.3f}с")
        log_info(logger, f"📊 Качество: {quality_score:.3f}")
        end_analysis_block(logger, f"Обработка слоя {layer_name}")
    
    def track_llm_request(self):
        """
        Отслеживание LLM запроса
        """
        
        if self.current_request_id:
            self.current_session_metrics[self.current_request_id]['llm_requests'] += 1
        
        self.aggregated_metrics['total_llm_requests'] += 1
    
    def track_cache_hit(self):
        """
        Отслеживание попадания в кэш
        """
        
        if self.current_request_id:
            self.current_session_metrics[self.current_request_id]['cache_hits'] += 1
        
        self.aggregated_metrics['total_cache_hits'] += 1
    
    def track_cache_miss(self):
        """
        Отслеживание промаха кэша
        """
        
        if self.current_request_id:
            self.current_session_metrics[self.current_request_id]['cache_misses'] += 1
        
        self.aggregated_metrics['total_cache_misses'] += 1
    
    def track_retry(self, layer_name: str):
        """
        Отслеживание повторной попытки
        """
        
        if self.current_request_id:
            self.current_session_metrics[self.current_request_id]['retries'] += 1
        
        self.aggregated_metrics['total_retries'] += 1
        
        log_info(logger, f"📈 Retry в слое {layer_name}")
    
    def track_llm_request_start(self, request_id: str, model_name: str, provider: str, request_type: Optional[str] = None):
        """
        Начало отслеживания LLM запроса
        """
        if request_id not in self.current_session_metrics:
            self.current_session_metrics[request_id] = {
                'llm_requests_details': []
            }
        
        llm_request_detail = {
            'request_id': request_id,
            'start_time': time.time(),
            'model_name': model_name,
            'provider': provider,
            'request_type': request_type
        }
        
        self.current_session_metrics[request_id]['llm_requests_details'].append(llm_request_detail)
        
        start_analysis_block(logger, f"LLM запрос {request_id}")
        log_info(logger, f"📍 Провайдер/Модель: {provider}/{model_name}")

    def track_llm_request_end(self, request_id: str, success: bool, error_message: Optional[str] = None):
        """
        Завершение отслеживания LLM запроса
        """
        if request_id not in self.current_session_metrics:
            log_warning(logger, f"📈 Попытка завершить отслеживание LLM запроса {request_id} без активной сессии")
            return
        
        session_metrics = self.current_session_metrics[request_id]
        if 'llm_requests_details' not in session_metrics:
            log_warning(logger, f"📈 Нет деталей LLM запросов для сессии {request_id}")
            return
        
        # Находим последний активный запрос
        llm_requests = session_metrics['llm_requests_details']
        if not llm_requests:
            log_warning(logger, f"📈 Нет активных LLM запросов для сессии {request_id}")
            return
        
        # Получаем последний запрос (предполагаем, что он активный)
        current_llm_request = llm_requests[-1]
        if 'end_time' in current_llm_request:
            log_warning(logger, f"📈 LLM запрос {request_id} уже завершен")
            return
        
        # Завершаем отслеживание
        end_time = time.time()
        processing_time = end_time - current_llm_request['start_time']
        
        current_llm_request['end_time'] = end_time
        current_llm_request['processing_time'] = processing_time
        current_llm_request['success'] = success
        current_llm_request['error_message'] = error_message
        
        # Создаем метрики LLM запроса
        llm_metrics = LLMRequestMetrics(
            request_id=request_id,
            timestamp=datetime.now(),
            model_name=current_llm_request['model_name'],
            provider=current_llm_request['provider'],
            processing_time=processing_time,
            success=success,
            error_message=error_message,
            request_type=current_llm_request['request_type']
        )
        
        # Добавляем в историю LLM запросов
        self.llm_request_history.append(llm_metrics)
        
        # Ограничение размера истории
        if len(self.llm_request_history) > 10000:
            self.llm_request_history = self.llm_request_history[-5000:]
        
        # Обновляем статистику по моделям
        self._update_model_stats(llm_metrics)
        
        # Обновляем агрегированные метрики
        self._update_aggregated_llm_metrics(llm_metrics)
        
        log_success(logger, f"📈 Завершено отслеживание LLM запроса: {request_id} "
                   f"({processing_time:.3f}с, успех: {success})")
        end_analysis_block(logger, f"LLM запрос {request_id}")

    def update_llm_request_model_info(self, request_id: str, model_name: str, provider: str):
        """
        Обновление информации о модели и провайдере для уже начатого LLM запроса
        
        Args:
            request_id: ID запроса
            model_name: Название модели
            provider: Название провайдера
        """
        if request_id not in self.current_session_metrics:
            log_warning(logger, f"📈 Попытка обновить информацию о модели для несуществующего запроса {request_id}")
            return
        
        session_metrics = self.current_session_metrics[request_id]
        if 'llm_requests_details' not in session_metrics:
            logger.warning(f"📈 Нет деталей LLM запросов для сессии {request_id}")
            return
        
        # Находим последний активный запрос
        llm_requests = session_metrics['llm_requests_details']
        if not llm_requests:
            log_warning(logger, f"📈 Нет активных LLM запросов для сессии {request_id}")
            return
        
        # Получаем последний запрос (предполагаем, что он активный)
        current_llm_request = llm_requests[-1]
        if 'end_time' in current_llm_request:
            log_warning(logger, f"📈 LLM запрос {request_id} уже завершен, нельзя обновить информацию о модели")
            return
        
        # Обновляем информацию о модели и провайдере
        current_llm_request['model_name'] = model_name
        current_llm_request['provider'] = provider
        
        log_info(logger, f"📈 Обновлена информация о модели для LLM запроса {request_id}: {provider}/{model_name}")

    def _update_model_stats(self, llm_metrics: LLMRequestMetrics):
        """
        Обновление статистики по моделям
        """
        model_key = f"{llm_metrics.provider}/{llm_metrics.model_name}"
        
        if model_key not in self.llm_model_stats:
            self.llm_model_stats[model_key] = {
                'total_requests': 0,
                'successful_requests': 0,
                'failed_requests': 0,
                'total_processing_time': 0.0,
                'average_processing_time': 0.0,
                'min_processing_time': float('inf'),
                'max_processing_time': 0.0
            }
        
        model_stats = self.llm_model_stats[model_key]
        model_stats['total_requests'] += 1
        
        if llm_metrics.success:
            model_stats['successful_requests'] += 1
        else:
            model_stats['failed_requests'] += 1
        
        model_stats['total_processing_time'] += llm_metrics.processing_time
        model_stats['min_processing_time'] = min(model_stats['min_processing_time'], llm_metrics.processing_time)
        model_stats['max_processing_time'] = max(model_stats['max_processing_time'], llm_metrics.processing_time)
        
        # Пересчитываем среднее время
        model_stats['average_processing_time'] = (
            model_stats['total_processing_time'] / model_stats['total_requests']
        )

    def _update_aggregated_llm_metrics(self, llm_metrics: LLMRequestMetrics):
        """
        Обновление агрегированных метрик LLM
        """
        self.aggregated_metrics['total_llm_requests'] += 1
        
        if llm_metrics.success:
            self.aggregated_metrics['successful_llm_requests'] += 1
        else:
            self.aggregated_metrics['failed_llm_requests'] += 1

    def finish_request_tracking(self, success: bool,
                              result: Optional[Perfect100NLPResult] = None,
                              error_message: Optional[str] = None):
        """
        Завершение отслеживания запроса
        """
        
        if not self.current_request_id or not self.current_request_start_time:
            log_warning(logger, "📈 Попытка завершить отслеживание без активного запроса")
            return
        
        total_time = time.time() - self.current_request_start_time
        request_metrics = self.current_session_metrics[self.current_request_id]
        
        # Создание метрик обработки
        processing_metrics = ProcessingMetrics(
            request_id=self.current_request_id,
            timestamp=datetime.now(),
            text_length=request_metrics['text_length'],
            total_processing_time=total_time,
            layer_processing_times=request_metrics['layer_times'].copy(),
            llm_request_count=request_metrics['llm_requests'],
            cache_hits=request_metrics['cache_hits'],
            cache_misses=request_metrics['cache_misses'],
            retry_count=request_metrics['retries'],
            quality_scores=request_metrics['quality_scores'].copy(),
            success=success,
            error_message=error_message
        )
        
        # Добавление в историю
        self.metrics_history.append(processing_metrics)
        
        # Ограничение размера истории
        if len(self.metrics_history) > 10000:
            self.metrics_history = self.metrics_history[-5000:]
        
        # Обновление агрегированных метрик
        self._update_aggregated_metrics(processing_metrics)
        
        # Обновление метрик качества
        if result:
            self._update_quality_metrics(result.quality_metrics)
        
        # Очистка текущих метрик
        del self.current_session_metrics[self.current_request_id]
        self.current_request_id = None
        self.current_request_start_time = None
        
        log_success(logger, f"📈 Завершено отслеживание: время {total_time:.3f}с, "
                   f"LLM запросов {processing_metrics.llm_request_count}, "
                   f"успех {success}")
        end_analysis_block(logger, f"Отслеживание запроса {self.current_request_id}")

    def _update_aggregated_metrics(self, metrics: ProcessingMetrics):
        """
        Обновление агрегированных метрик
        """
        
        self.aggregated_metrics['total_requests'] += 1
        
        if metrics.success:
            self.aggregated_metrics['successful_requests'] += 1
        else:
            self.aggregated_metrics['failed_requests'] += 1
        
        self.aggregated_metrics['total_processing_time'] += metrics.total_processing_time
        
        # Пересчет средних значений
        total_requests = self.aggregated_metrics['total_requests']
        
        # Средняя длина текста
        current_avg_length = self.aggregated_metrics['average_text_length']
        self.aggregated_metrics['average_text_length'] = (
            (current_avg_length * (total_requests - 1) + metrics.text_length) / total_requests
        )
        
        # Среднее время обработки
        self.aggregated_metrics['average_processing_time'] = (
            self.aggregated_metrics['total_processing_time'] / total_requests
        )
        
        # Среднее количество LLM запросов
        self.aggregated_metrics['average_llm_requests_per_text'] = (
            self.aggregated_metrics['total_llm_requests'] / total_requests
        )
        
        # Коэффициент попаданий в кэш
        total_cache_requests = (self.aggregated_metrics['total_cache_hits'] +
                              self.aggregated_metrics['total_cache_misses'])
        if total_cache_requests > 0:
            self.aggregated_metrics['cache_hit_rate'] = (
                self.aggregated_metrics['total_cache_hits'] / total_cache_requests
            )
        
        # Коэффициент успеха
        self.aggregated_metrics['success_rate'] = (
            self.aggregated_metrics['successful_requests'] / total_requests
        )

    def _update_quality_metrics(self, quality_metrics: QualityMetrics):
        """
        Обновление метрик качества
        """
        
        total_requests = self.aggregated_metrics['total_requests']
        
        # Обновление средних значений качества
        quality_fields = [
            'character_accuracy',
            'speech_attribution_accuracy',
            'structural_accuracy',
            'semantic_accuracy',
            'contextual_accuracy',
            'relational_accuracy',
            'overall_score'
        ]
        
        for field in quality_fields:
            current_value = getattr(quality_metrics, field)
            avg_field = f"{field}_avg" if field != 'overall_score' else 'overall_accuracy_avg'
            
            current_avg = self.quality_metrics[avg_field]
            self.quality_metrics[avg_field] = (
                (current_avg * (total_requests - 1) + current_value) / total_requests
            )
        
        # Подсчет нарушений качества
        if quality_metrics.character_accuracy < 1.0:
            self.quality_metrics['critical_failures'] += 1
        
        if quality_metrics.overall_score < 0.95:
            self.quality_metrics['quality_violations'] += 1

    def get_performance_report(self, hours: int = 24) -> Dict[str, Any]:
        """
        Получение отчета о производительности
        """
        
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        # Фильтрация метрик по времени
        recent_metrics = [
            m for m in self.metrics_history
            if m.timestamp > cutoff_time
        ]
        
        if not recent_metrics:
            return {
                'period_hours': hours,
                'message': 'Нет данных за указанный период'
            }
        
        start_analysis_block(logger, f"Генерация отчета о производительности за {hours} часов")
        # Расчет статистики
        total_requests = len(recent_metrics)
        successful_requests = sum(1 for m in recent_metrics if m.success)
        
        avg_processing_time = sum(m.total_processing_time for m in recent_metrics) / total_requests
        avg_llm_requests = sum(m.llm_request_count for m in recent_metrics) / total_requests
        avg_text_length = sum(m.text_length for m in recent_metrics) / total_requests
        
        total_cache_requests = sum(m.cache_hits + m.cache_misses for m in recent_metrics)
        cache_hit_rate = (sum(m.cache_hits for m in recent_metrics) / total_cache_requests
                         if total_cache_requests > 0 else 0)
        
        # Статистика по слоям
        layer_stats = {}
        for layer_name in self.layer_metrics.keys():
            layer_times = [
                m.layer_processing_times.get(layer_name, 0)
                for m in recent_metrics
                if layer_name in m.layer_processing_times
            ]
            
            layer_qualities = [
                m.quality_scores.get(layer_name, 0)
                for m in recent_metrics
                if layer_name in m.quality_scores
            ]
            
            if layer_times:
                layer_stats[layer_name] = {
                    'avg_processing_time': sum(layer_times) / len(layer_times),
                    'avg_quality': sum(layer_qualities) / len(layer_qualities) if layer_qualities else 0,
                    'processed_count': len(layer_times)
                }
        
        report = {
            'period_hours': hours,
            'total_requests': total_requests,
            'successful_requests': successful_requests,
            'success_rate': successful_requests / total_requests,
            'average_processing_time': avg_processing_time,
            'average_llm_requests': avg_llm_requests,
            'average_text_length': avg_text_length,
            'cache_hit_rate': cache_hit_rate,
            'layer_statistics': layer_stats,
            'optimization_score': self._calculate_optimization_score(recent_metrics)
        }
        
        log_info(logger, f"📊 Всего запросов: {total_requests}")
        log_success(logger, f"✅ Успешных запросов: {successful_requests}")
        log_info(logger, f"📈 Коэффициент успеха: {successful_requests / total_requests:.2%}")
        end_analysis_block(logger, f"Генерация отчета о производительности за {hours} часов")
        
        return report

    def _calculate_optimization_score(self, metrics: List[ProcessingMetrics]) -> float:
        """
        Расчет оценки оптимизации
        """
        start_analysis_block(logger, "Расчет показателя оптимизации")
        
        if not metrics:
            log_warning(logger, "Нет метрик для расчета оптимизации")
            end_analysis_block(logger, "Расчет показателя оптимизации")
            return 0.0
        
        # Факторы оптимизации
        avg_llm_requests = sum(m.llm_request_count for m in metrics) / len(metrics)
        cache_hit_rate = self._get_cache_hit_rate(metrics)
        success_rate = sum(1 for m in metrics if m.success) / len(metrics)
        avg_retries = sum(m.retry_count for m in metrics) / len(metrics)
        
        # Целевые значения
        target_llm_requests = 18  # Целевое количество запросов
        target_cache_hit_rate = 0.3  # Целевой коэффициент попаданий
        target_success_rate = 0.98  # Целевой коэффициент успеха
        target_retries = 1.0  # Целевое количество retry
        
        # Расчет оценок
        llm_score = max(0, 1 - abs(avg_llm_requests - target_llm_requests) / target_llm_requests)
        cache_score = min(cache_hit_rate / target_cache_hit_rate, 1.0)
        success_score = success_rate / target_success_rate
        retry_score = max(0, 1 - max(0, avg_retries - target_retries) / target_retries)
        
        # Взвешенная оценка
        optimization_score = (
            llm_score * 0.3 +
            cache_score * 0.2 +
            success_score * 0.4 +
            retry_score * 0.1
        )
        
        log_success(logger, f"📊 Показатель оптимизации: {optimization_score:.2f}")
        log_info(logger, f"🤖 Среднее количество запросов к LLM: {avg_llm_requests:.2f}")
        log_info(logger, f"キャッシング: {cache_hit_rate:.2%}")
        log_success(logger, f"✅ Коэффициент успеха: {success_rate:.2%}")
        log_info(logger, f"🔁 Среднее количество повторов: {avg_retries:.2f}")
        end_analysis_block(logger, "Расчет показателя оптимизации")
        
        return min(optimization_score, 1.0)

    def _get_cache_hit_rate(self, metrics: List[ProcessingMetrics]) -> float:
        """
        Расчет коэффициента попаданий в кэш
        """
        start_analysis_block(logger, "Расчет коэффициента попаданий в кэш")
        
        total_hits = sum(m.cache_hits for m in metrics)
        total_requests = sum(m.cache_hits + m.cache_misses for m in metrics)
        
        cache_hit_rate = total_hits / total_requests if total_requests > 0 else 0.0
        
        log_info(logger, f"📊 Коэффициент попаданий в кэш: {cache_hit_rate:.2%}")
        log_info(logger, f"🎯 Попаданий: {total_hits}, Всего запросов: {total_requests}")
        end_analysis_block(logger, "Расчет коэффициента попаданий в кэш")
        
        return cache_hit_rate

    def get_current_metrics(self) -> Dict[str, Any]:
        """
        Получение текущих метрик
        """
        start_analysis_block(logger, "Получение текущих метрик")
        
        metrics = {
            'aggregated_metrics': self.aggregated_metrics.copy(),
            'layer_metrics': self.layer_metrics.copy(),
            'quality_metrics': self.quality_metrics.copy(),
            'active_requests': len(self.current_session_metrics),
            'history_size': len(self.metrics_history)
        }
        
        log_info(logger, f"📊 Активных запросов: {metrics['active_requests']}")
        log_info(logger, f"📈 Размер истории: {metrics['history_size']}")
        end_analysis_block(logger, "Получение текущих метрик")
        
        return metrics

    def export_metrics(self, format: str = 'json') -> Dict[str, Any]:
        """
        Экспорт всех метрик
        """
        start_analysis_block(logger, "Экспорт всех метрик")
        
        if format == 'json':
            metrics = {
                'aggregated_metrics': self.aggregated_metrics,
                'layer_metrics': self.layer_metrics,
                'quality_metrics': self.quality_metrics,
                'recent_history': [
                    asdict(m) for m in self.metrics_history[-100:]
                ]
            }
            log_success(logger, "📊 Метрики экспортированы в формате JSON")
            end_analysis_block(logger, "Экспорт всех метрик")
            return metrics
        
        # Другие форматы можно добавить позже
        log_warning(logger, f"Формат {format} не поддерживается")
        end_analysis_block(logger, "Экспорт всех метрик")
        return {}

    def reset_metrics(self):
        """
        Сброс всех метрик
        """
        
        self.metrics_history.clear()
        self.current_session_metrics.clear()
        
        # Сброс агрегированных метрик
        for key in self.aggregated_metrics:
            self.aggregated_metrics[key] = 0.0
        
        # Сброс метрик слоев
        for layer_stats in self.layer_metrics.values():
            layer_stats['total_time'] = 0.0
            layer_stats['count'] = 0
            layer_stats['avg_quality'] = 0.0
        
        # Сброс метрик качества
        for key in self.quality_metrics:
            self.quality_metrics[key] = 0.0
        
        start_analysis_block(logger, "Сброс всех метрик")
        log_success(logger, "📈 Все метрики сброшены")
        end_analysis_block(logger, "Сброс всех метрик")

    def get_llm_statistics(self) -> Dict[str, Any]:
        """
        Получение статистики по LLM моделям
        
        Returns:
            Словарь со статистикой по моделям и провайдерам
        """
        start_analysis_block(logger, "Получение статистики по LLM моделям")
        
        # Статистика по моделям
        model_stats = {}
        for model_key, stats in self.llm_model_stats.items():
            model_stats[model_key] = {
                'total_requests': stats['total_requests'],
                'successful_requests': stats['successful_requests'],
                'failed_requests': stats['failed_requests'],
                'success_rate': stats['successful_requests'] / stats['total_requests'] if stats['total_requests'] > 0 else 0,
                'average_processing_time': stats['average_processing_time'],
                'min_processing_time': stats['min_processing_time'] if stats['min_processing_time'] != float('inf') else 0,
                'max_processing_time': stats['max_processing_time'],
                'total_processing_time': stats['total_processing_time']
            }
        
        # Статистика по провайдерам (агрегированная)
        provider_stats = {}
        for model_key, stats in self.llm_model_stats.items():
            provider = model_key.split('/')[0]
            if provider not in provider_stats:
                provider_stats[provider] = {
                    'total_requests': 0,
                    'successful_requests': 0,
                    'failed_requests': 0,
                    'total_processing_time': 0.0,
                    'request_count': 0
                }
            
            provider_stats[provider]['total_requests'] += stats['total_requests']
            provider_stats[provider]['successful_requests'] += stats['successful_requests']
            provider_stats[provider]['failed_requests'] += stats['failed_requests']
            provider_stats[provider]['total_processing_time'] += stats['total_processing_time']
            provider_stats[provider]['request_count'] += 1
        
        # Рассчитываем средние значения для провайдеров
        for provider, stats in provider_stats.items():
            if stats['total_requests'] > 0:
                provider_stats[provider]['success_rate'] = stats['successful_requests'] / stats['total_requests']
                provider_stats[provider]['average_processing_time'] = stats['total_processing_time'] / stats['total_requests']
            else:
                provider_stats[provider]['success_rate'] = 0
                provider_stats[provider]['average_processing_time'] = 0
        
        stats = {
            'model_statistics': model_stats,
            'provider_statistics': provider_stats,
            'total_llm_requests': self.aggregated_metrics['total_llm_requests'],
            'successful_llm_requests': self.aggregated_metrics['successful_llm_requests'],
            'failed_llm_requests': self.aggregated_metrics['failed_llm_requests'],
            'overall_success_rate': (
                self.aggregated_metrics['successful_llm_requests'] / self.aggregated_metrics['total_llm_requests']
                if self.aggregated_metrics['total_llm_requests'] > 0 else 0
            ),
            'total_processing_time': sum(stats['total_processing_time'] for stats in self.llm_model_stats.values())
        }
        
        log_info(logger, f"📊 Всего LLM запросов: {stats['total_llm_requests']}")
        log_success(logger, f"✅ Успешных LLM запросов: {stats['successful_llm_requests']}")
        log_error(logger, f"❌ Неудачных LLM запросов: {stats['failed_llm_requests']}")
        end_analysis_block(logger, "Получение статистики по LLM моделям")
        
        return stats

    def get_detailed_llm_requests(self) -> List[Dict[str, Any]]:
        """
        Получение детальной информации по каждому LLM запросу
        
        Returns:
            Список словарей с информацией по каждому запросу
        """
        start_analysis_block(logger, "Получение детальной информации по LLM запросам")
        
        detailed_requests = []
        for llm_request in self.llm_request_history:
            detailed_requests.append({
                'request_id': llm_request.request_id,
                'timestamp': llm_request.timestamp.isoformat(),
                'model_name': llm_request.model_name,
                'provider': llm_request.provider,
                'processing_time': llm_request.processing_time,
                'success': llm_request.success,
                'error_message': llm_request.error_message,
                'request_type': llm_request.request_type
            })
        
        # Сортируем по времени
        detailed_requests.sort(key=lambda x: x['timestamp'], reverse=True)
        
        log_info(logger, f"📊 Получено деталей по {len(detailed_requests)} LLM запросам")
        end_analysis_block(logger, "Получение детальной информации по LLM запросам")
        
        return detailed_requests

    def export_llm_statistics_to_file(self, filename: str = "llm_statistics_report.txt"):
        """
        Экспорт статистики по LLM запросам в текстовый файл
        
        Args:
            filename: Имя файла для экспорта (может включать путь)
        """
        import json
        from datetime import datetime
        import os
        
        start_analysis_block(logger, "Экспорт статистики LLM запросов в файл")
        
        # Получаем статистику
        llm_stats = self.get_llm_statistics()
        detailed_requests = self.get_detailed_llm_requests()
        
        # Создаем полный путь к файлу в директории reports/llm_statistics
        if not os.path.isabs(filename):
            # Если путь относительный, создаем его в reports/llm_statistics в корне проекта
            # Определяем корень проекта (на 5 уровней выше от текущего файла)
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))))
            reports_dir = os.path.join(project_root, "reports", "llm_statistics")
            full_path = os.path.join(reports_dir, filename)
        else:
            # Если путь абсолютный, используем его как есть
            full_path = filename
        
        # Создаем директории, если они не существуют
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        
        # Создаем отчет
        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("ОТЧЕТ ПО СТАТИСТИКЕ LLM ЗАПРОСОВ")
        report_lines.append("=" * 80)
        report_lines.append(f"Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        # Общая статистика
        report_lines.append("ОБЩАЯ СТАТИСТИКА")
        report_lines.append("-" * 40)
        report_lines.append(f"Всего LLM запросов: {llm_stats['total_llm_requests']}")
        report_lines.append(f"Успешных запросов: {llm_stats['successful_llm_requests']}")
        report_lines.append(f"Неудачных запросов: {llm_stats['failed_llm_requests']}")
        report_lines.append(f"Общий коэффициент успеха: {llm_stats['overall_success_rate']:.2%}")
        report_lines.append(f"Общее время обработки: {llm_stats['total_processing_time']:.2f} секунд")
        report_lines.append("")
        
        # Статистика по провайдерам
        report_lines.append("СТАТИСТИКА ПО ПРОВАЙДЕРАМ")
        report_lines.append("-" * 40)
        for provider, stats in llm_stats['provider_statistics'].items():
            report_lines.append(f"Провайдер: {provider}")
            report_lines.append(f"  Всего запросов: {stats['total_requests']}")
            report_lines.append(f"  Успешных запросов: {stats['successful_requests']}")
            report_lines.append(f"  Неудачных запросов: {stats['failed_requests']}")
            report_lines.append(f"  Коэффициент успеха: {stats['success_rate']:.2%}")
            report_lines.append(f"  Среднее время обработки: {stats['average_processing_time']:.2f} секунд")
            report_lines.append("")
        
        # Статистика по моделям
        report_lines.append("СТАТИСТИКА ПО МОДЕЛЯМ")
        report_lines.append("-" * 40)
        for model, stats in llm_stats['model_statistics'].items():
            report_lines.append(f"Модель: {model}")
            report_lines.append(f"  Всего запросов: {stats['total_requests']}")
            report_lines.append(f"  Успешных запросов: {stats['successful_requests']}")
            report_lines.append(f"  Неудачных запросов: {stats['failed_requests']}")
            report_lines.append(f"  Коэффициент успеха: {stats['success_rate']:.2%}")
            report_lines.append(f"  Среднее время обработки: {stats['average_processing_time']:.2f} секунд")
            report_lines.append(f"  Минимальное время: {stats['min_processing_time']:.2f} секунд")
            report_lines.append(f"  Максимальное время: {stats['max_processing_time']:.2f} секунд")
            report_lines.append("")
        
        # Детальная информация по запросам
        report_lines.append("ДЕТАЛЬНАЯ ИНФОРМАЦИЯ ПО ЗАПРОСАМ")
        report_lines.append("-" * 40)
        report_lines.append(f"Всего запросов в истории: {len(detailed_requests)}")
        report_lines.append("")
        
        # Выводим последние 50 запросов
        recent_requests = detailed_requests[:50]
        for i, request in enumerate(recent_requests, 1):
            report_lines.append(f"{i}. Запрос ID: {request['request_id']}")
            report_lines.append(f"   Время: {request['timestamp']}")
            report_lines.append(f"   Модель: {request['model_name']}")
            report_lines.append(f"   Провайдер: {request['provider']}")
            report_lines.append(f"   Время обработки: {request['processing_time']:.2f} секунд")
            report_lines.append(f"   Успех: {'Да' if request['success'] else 'Нет'}")
            if request['error_message']:
                report_lines.append(f"   Ошибка: {request['error_message']}")
            if request['request_type']:
                report_lines.append(f"   Тип запроса: {request['request_type']}")
            report_lines.append("")
        
        # Записываем отчет в файл
        try:
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(report_lines))
            log_success(logger, f"📊 Статистика LLM экспортирована в файл: {full_path}")
        except Exception as e:
            log_error(logger, f"❌ Ошибка при экспорте статистики LLM в файл: {e}")
            end_analysis_block(logger, "Экспорт статистики LLM запросов в файл")
            raise
        
        end_analysis_block(logger, "Экспорт статистики LLM запросов в файл")
