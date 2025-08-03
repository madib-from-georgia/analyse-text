"""
Система мониторинга для LLM-основанного NLP модуля
"""

from .quality_monitor import QualityMonitor
from .metrics_collector import MetricsCollector

# Глобальный экземпляр сборщика метрик
_metrics_collector_instance = None

def get_metrics_collector():
    """Получение глобального экземпляра сборщика метрик"""
    global _metrics_collector_instance
    if _metrics_collector_instance is None:
        _metrics_collector_instance = MetricsCollector()
    return _metrics_collector_instance

# Для обратной совместимости
metrics_collector = get_metrics_collector

__all__ = [
    "QualityMonitor",
    "MetricsCollector",
    "get_metrics_collector",
    "metrics_collector"
]
