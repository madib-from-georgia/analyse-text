"""
Монитор качества для отслеживания 100% точности
Реальное время мониторинга всех слоев обработки
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from ..core.models import QualityMetrics, Perfect100NLPResult
from ..core.exceptions import QualityThresholdError

logger = logging.getLogger(__name__)


class QualityMonitor:
    """
    Монитор качества для отслеживания 100% точности
    Реальное время мониторинга всех слоев обработки
    """
    
    def __init__(self):
        # Пороги качества для каждого слоя
        self.quality_thresholds = {
            'structural': 0.95,
            'semantic': 0.95,
            'character': 1.0,    # КРИТИЧЕСКИ ВАЖНО - 100%
            'contextual': 0.95,
            'relational': 0.95,
            'integration': 0.98,
            'overall': 0.98      # Общая точность системы
        }
        
        # История качества
        self.quality_history = []
        self.layer_quality_history = {layer: [] for layer in self.quality_thresholds.keys()}
        
        # Алерты и предупреждения
        self.alert_thresholds = {
            'critical': 0.90,    # Критический уровень
            'warning': 0.95,     # Предупреждение
            'degradation': 0.02  # Деградация качества
        }
        
        # Статистика мониторинга
        self.monitoring_stats = {
            'total_processed': 0,
            'quality_violations': 0,
            'critical_failures': 0,
            'character_layer_failures': 0,  # Особое внимание
            'average_quality': 0.0,
            'uptime_start': datetime.now()
        }
        
        logger.info("📊 QualityMonitor инициализирован")
        logger.info(f"🎯 Пороги качества: {self.quality_thresholds}")
    
    async def monitor_layer_quality(self, layer_name: str, 
                                  quality_metrics: QualityMetrics,
                                  text_length: int = 0) -> bool:
        """
        Мониторинг качества конкретного слоя
        Возвращает True если качество соответствует требованиям
        """
        
        current_quality = quality_metrics.overall_score
        threshold = self.quality_thresholds.get(layer_name, 0.95)
        
        # Запись в историю
        quality_record = {
            'timestamp': datetime.now(),
            'layer': layer_name,
            'quality': current_quality,
            'threshold': threshold,
            'text_length': text_length,
            'meets_threshold': current_quality >= threshold
        }
        
        self.layer_quality_history[layer_name].append(quality_record)
        
        # Ограничение размера истории
        if len(self.layer_quality_history[layer_name]) > 1000:
            self.layer_quality_history[layer_name] = self.layer_quality_history[layer_name][-500:]
        
        # Проверка соответствия порогу
        meets_threshold = current_quality >= threshold
        
        if not meets_threshold:
            self.monitoring_stats['quality_violations'] += 1
            
            # Особая обработка для персонажного слоя
            if layer_name == 'character':
                self.monitoring_stats['character_layer_failures'] += 1
                logger.error(f"🚨 КРИТИЧЕСКАЯ ОШИБКА: Персонажный слой не достиг 100% точности!")
                logger.error(f"📊 Качество: {current_quality:.3f}, требуется: {threshold:.3f}")
                
                # Генерация критического алерта
                await self._generate_critical_alert(layer_name, current_quality, threshold)
            
            # Проверка критического уровня
            if current_quality < self.alert_thresholds['critical']:
                self.monitoring_stats['critical_failures'] += 1
                logger.error(f"🚨 КРИТИЧЕСКИЙ УРОВЕНЬ: {layer_name} качество {current_quality:.3f}")
                await self._generate_critical_alert(layer_name, current_quality, threshold)
            
            # Предупреждение
            elif current_quality < self.alert_thresholds['warning']:
                logger.warning(f"⚠️ ПРЕДУПРЕЖДЕНИЕ: {layer_name} качество {current_quality:.3f}")
                await self._generate_warning_alert(layer_name, current_quality, threshold)
        
        else:
            logger.info(f"✅ {layer_name}: качество {current_quality:.3f} "
                       f"(порог {threshold:.3f})")
        
        return meets_threshold
    
    async def monitor_overall_quality(self, result: Perfect100NLPResult) -> bool:
        """
        Мониторинг общего качества результата
        """
        
        overall_quality = self._calculate_overall_quality(result)
        threshold = self.quality_thresholds['overall']
        
        # Запись в общую историю
        quality_record = {
            'timestamp': datetime.now(),
            'overall_quality': overall_quality,
            'threshold': threshold,
            'character_accuracy': result.quality_metrics.character_accuracy,
            'speech_attribution_accuracy': result.quality_metrics.speech_attribution_accuracy,
            'meets_threshold': overall_quality >= threshold
        }
        
        self.quality_history.append(quality_record)
        self.monitoring_stats['total_processed'] += 1
        
        # Ограничение размера истории
        if len(self.quality_history) > 1000:
            self.quality_history = self.quality_history[-500:]
        
        # Обновление средней статистики
        self._update_average_quality()
        
        meets_threshold = overall_quality >= threshold
        
        if not meets_threshold:
            logger.error(f"🚨 Общее качество не соответствует требованиям: "
                        f"{overall_quality:.3f} < {threshold:.3f}")
            
            # Детальный анализ проблем
            await self._analyze_quality_issues(result)
        
        else:
            logger.info(f"✅ Общее качество: {overall_quality:.3f} "
                       f"(порог {threshold:.3f})")
        
        return meets_threshold
    
    def _calculate_overall_quality(self, result: Perfect100NLPResult) -> float:
        """
        Расчет общего качества результата
        """
        
        metrics = result.quality_metrics
        
        # Веса для разных компонентов качества
        weights = {
            'character_accuracy': 0.4,      # Самый важный компонент
            'speech_attribution_accuracy': 0.3,  # Критически важно
            'structural_accuracy': 0.1,
            'semantic_accuracy': 0.1,
            'contextual_accuracy': 0.05,
            'relational_accuracy': 0.05
        }
        
        # Расчет взвешенного качества
        weighted_quality = (
            metrics.character_accuracy * weights['character_accuracy'] +
            metrics.speech_attribution_accuracy * weights['speech_attribution_accuracy'] +
            metrics.structural_accuracy * weights['structural_accuracy'] +
            metrics.semantic_accuracy * weights['semantic_accuracy'] +
            metrics.contextual_accuracy * weights['contextual_accuracy'] +
            metrics.relational_accuracy * weights['relational_accuracy']
        )
        
        return weighted_quality
    
    async def _analyze_quality_issues(self, result: Perfect100NLPResult):
        """
        Детальный анализ проблем качества
        """
        
        metrics = result.quality_metrics
        issues = []
        
        # Проверка каждого компонента
        if metrics.character_accuracy < 1.0:
            issues.append(f"Персонажи: {metrics.character_accuracy:.3f} (требуется 1.0)")
        
        if metrics.speech_attribution_accuracy < 1.0:
            issues.append(f"Атрибуция речи: {metrics.speech_attribution_accuracy:.3f} (требуется 1.0)")
        
        if metrics.structural_accuracy < 0.95:
            issues.append(f"Структура: {metrics.structural_accuracy:.3f} (требуется 0.95)")
        
        if metrics.semantic_accuracy < 0.95:
            issues.append(f"Семантика: {metrics.semantic_accuracy:.3f} (требуется 0.95)")
        
        if metrics.contextual_accuracy < 0.95:
            issues.append(f"Контекст: {metrics.contextual_accuracy:.3f} (требуется 0.95)")
        
        if metrics.relational_accuracy < 0.95:
            issues.append(f"Связи: {metrics.relational_accuracy:.3f} (требуется 0.95)")
        
        if issues:
            logger.error("🔍 Анализ проблем качества:")
            for issue in issues:
                logger.error(f"  ❌ {issue}")
    
    async def _generate_critical_alert(self, layer_name: str, 
                                     current_quality: float, 
                                     threshold: float):
        """
        Генерация критического алерта
        """
        
        alert = {
            'level': 'CRITICAL',
            'timestamp': datetime.now(),
            'layer': layer_name,
            'quality': current_quality,
            'threshold': threshold,
            'message': f"Критическое снижение качества в слое {layer_name}"
        }
        
        # В продакшене здесь будет отправка в систему алертов
        logger.critical(f"🚨 КРИТИЧЕСКИЙ АЛЕРТ: {alert}")
    
    async def _generate_warning_alert(self, layer_name: str,
                                    current_quality: float,
                                    threshold: float):
        """
        Генерация предупреждения
        """
        
        alert = {
            'level': 'WARNING',
            'timestamp': datetime.now(),
            'layer': layer_name,
            'quality': current_quality,
            'threshold': threshold,
            'message': f"Снижение качества в слое {layer_name}"
        }
        
        logger.warning(f"⚠️ ПРЕДУПРЕЖДЕНИЕ: {alert}")
    
    def _update_average_quality(self):
        """
        Обновление средней статистики качества
        """
        
        if not self.quality_history:
            return
        
        recent_records = self.quality_history[-100:]  # Последние 100 записей
        total_quality = sum(record['overall_quality'] for record in recent_records)
        self.monitoring_stats['average_quality'] = total_quality / len(recent_records)
    
    def get_quality_report(self, hours: int = 24) -> Dict[str, Any]:
        """
        Получение отчета о качестве за указанный период
        """
        
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        # Фильтрация записей по времени
        recent_records = [
            record for record in self.quality_history
            if record['timestamp'] > cutoff_time
        ]
        
        if not recent_records:
            return {
                'period_hours': hours,
                'total_processed': 0,
                'message': 'Нет данных за указанный период'
            }
        
        # Расчет статистики
        total_processed = len(recent_records)
        successful = sum(1 for record in recent_records if record['meets_threshold'])
        success_rate = successful / total_processed
        
        avg_quality = sum(record['overall_quality'] for record in recent_records) / total_processed
        
        # Статистика по слоям
        layer_stats = {}
        for layer_name in self.quality_thresholds.keys():
            if layer_name == 'overall':
                continue
            
            layer_records = [
                record for record in self.layer_quality_history[layer_name]
                if record['timestamp'] > cutoff_time
            ]
            
            if layer_records:
                layer_success = sum(1 for record in layer_records if record['meets_threshold'])
                layer_success_rate = layer_success / len(layer_records)
                layer_avg_quality = sum(record['quality'] for record in layer_records) / len(layer_records)
                
                layer_stats[layer_name] = {
                    'processed': len(layer_records),
                    'success_rate': layer_success_rate,
                    'average_quality': layer_avg_quality,
                    'threshold': self.quality_thresholds[layer_name]
                }
        
        return {
            'period_hours': hours,
            'total_processed': total_processed,
            'success_rate': success_rate,
            'average_quality': avg_quality,
            'layer_statistics': layer_stats,
            'monitoring_stats': self.monitoring_stats.copy()
        }
    
    def get_real_time_status(self) -> Dict[str, Any]:
        """
        Получение статуса в реальном времени
        """
        
        uptime = datetime.now() - self.monitoring_stats['uptime_start']
        
        # Последние качественные показатели
        recent_quality = None
        if self.quality_history:
            recent_quality = self.quality_history[-1]['overall_quality']
        
        # Статус каждого слоя
        layer_status = {}
        for layer_name in self.quality_thresholds.keys():
            if layer_name == 'overall':
                continue
            
            layer_history = self.layer_quality_history[layer_name]
            if layer_history:
                last_record = layer_history[-1]
                layer_status[layer_name] = {
                    'quality': last_record['quality'],
                    'threshold': last_record['threshold'],
                    'status': 'OK' if last_record['meets_threshold'] else 'FAIL',
                    'last_update': last_record['timestamp']
                }
        
        return {
            'uptime_seconds': uptime.total_seconds(),
            'recent_quality': recent_quality,
            'layer_status': layer_status,
            'total_processed': self.monitoring_stats['total_processed'],
            'quality_violations': self.monitoring_stats['quality_violations'],
            'critical_failures': self.monitoring_stats['critical_failures'],
            'character_layer_failures': self.monitoring_stats['character_layer_failures']
        }
    
    def reset_monitoring(self):
        """
        Сброс мониторинга
        """
        
        self.quality_history.clear()
        for layer_history in self.layer_quality_history.values():
            layer_history.clear()
        
        self.monitoring_stats = {
            'total_processed': 0,
            'quality_violations': 0,
            'critical_failures': 0,
            'character_layer_failures': 0,
            'average_quality': 0.0,
            'uptime_start': datetime.now()
        }
        
        logger.info("📊 Мониторинг качества сброшен")
