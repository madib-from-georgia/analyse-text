"""
Менеджер кэширования для оптимизации LLM запросов
Интеллектуальное кэширование промежуточных результатов
"""

import hashlib
import json
import logging
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime, timedelta
from ..core.models import QualityMetrics

logger = logging.getLogger(__name__)


class CacheManager:
    """
    Менеджер кэширования для оптимизации LLM запросов
    Интеллектуальное кэширование промежуточных результатов
    """
    
    def __init__(self, max_cache_size: int = 1000, ttl_hours: int = 24):
        self.cache = {}  # В продакшене заменить на Redis
        self.access_times = {}
        self.quality_scores = {}
        self.max_cache_size = max_cache_size
        self.ttl = timedelta(hours=ttl_hours)
        
        # Статистика кэширования
        self.cache_stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0,
            'saves': 0
        }
        
        # Настройки кэширования по слоям
        self.layer_cache_config = {
            'structural': {
                'enabled': True,
                'similarity_threshold': 0.85,  # Высокое сходство для кэша
                'quality_threshold': 0.95
            },
            'semantic': {
                'enabled': True,
                'similarity_threshold': 0.80,
                'quality_threshold': 0.95
            },
            'character': {
                'enabled': True,
                'similarity_threshold': 0.90,  # Очень высокое для персонажей
                'quality_threshold': 1.0       # Только 100% результаты
            },
            'contextual': {
                'enabled': True,
                'similarity_threshold': 0.75,
                'quality_threshold': 0.95
            },
            'relational': {
                'enabled': True,
                'similarity_threshold': 0.80,
                'quality_threshold': 0.95
            }
        }
        
        logger.info("💾 CacheManager инициализирован")
        logger.info(f"📊 Максимальный размер кэша: {max_cache_size}")
        logger.info(f"⏰ TTL: {ttl_hours} часов")
    
    def _generate_cache_key(self, layer_name: str, text: str, 
                          additional_params: Dict[str, Any] = None) -> str:
        """
        Генерация ключа кэша на основе слоя, текста и параметров
        """
        
        # Нормализация текста для кэширования
        normalized_text = self._normalize_text_for_cache(text)
        
        # Создание базового ключа
        key_data = {
            'layer': layer_name,
            'text_hash': hashlib.md5(normalized_text.encode()).hexdigest(),
            'text_length': len(text),
            'params': additional_params or {}
        }
        
        # Генерация финального ключа
        key_string = json.dumps(key_data, sort_keys=True)
        cache_key = hashlib.sha256(key_string.encode()).hexdigest()[:16]
        
        return f"{layer_name}:{cache_key}"
    
    def _normalize_text_for_cache(self, text: str) -> str:
        """
        Нормализация текста для более эффективного кэширования
        """
        
        # Удаление лишних пробелов и переносов
        normalized = ' '.join(text.split())
        
        # Приведение к нижнему регистру для структурного анализа
        # (персонажи остаются с заглавными буквами)
        return normalized.strip()
    
    async def get_cached_result(self, layer_name: str, text: str,
                              additional_params: Dict[str, Any] = None) -> Optional[Any]:
        """
        Получение результата из кэша
        """
        
        if not self.layer_cache_config.get(layer_name, {}).get('enabled', False):
            return None
        
        cache_key = self._generate_cache_key(layer_name, text, additional_params)
        
        # Проверка существования в кэше
        if cache_key not in self.cache:
            self.cache_stats['misses'] += 1
            return None
        
        cached_entry = self.cache[cache_key]
        
        # Проверка TTL
        if datetime.now() - cached_entry['timestamp'] > self.ttl:
            logger.info(f"💾 Кэш истек для {layer_name}: {cache_key}")
            del self.cache[cache_key]
            if cache_key in self.access_times:
                del self.access_times[cache_key]
            if cache_key in self.quality_scores:
                del self.quality_scores[cache_key]
            self.cache_stats['misses'] += 1
            return None
        
        # Проверка качества кэшированного результата
        config = self.layer_cache_config[layer_name]
        cached_quality = self.quality_scores.get(cache_key, 0.0)
        
        if cached_quality < config['quality_threshold']:
            logger.info(f"💾 Низкое качество кэша для {layer_name}: {cached_quality:.3f}")
            self.cache_stats['misses'] += 1
            return None
        
        # Обновление времени доступа
        self.access_times[cache_key] = datetime.now()
        self.cache_stats['hits'] += 1
        
        logger.info(f"💾 ✅ Кэш попадание для {layer_name}: качество {cached_quality:.3f}")
        
        return cached_entry['result']
    
    async def save_to_cache(self, layer_name: str, text: str, result: Any,
                          quality_metrics: QualityMetrics,
                          additional_params: Dict[str, Any] = None):
        """
        Сохранение результата в кэш
        """
        
        config = self.layer_cache_config.get(layer_name, {})
        if not config.get('enabled', False):
            return
        
        # Проверка качества перед сохранением
        if quality_metrics.overall_score < config['quality_threshold']:
            logger.info(f"💾 Не сохраняем в кэш {layer_name}: "
                       f"качество {quality_metrics.overall_score:.3f} < "
                       f"{config['quality_threshold']:.3f}")
            return
        
        cache_key = self._generate_cache_key(layer_name, text, additional_params)
        
        # Проверка размера кэша и очистка при необходимости
        if len(self.cache) >= self.max_cache_size:
            self._evict_least_recently_used()
        
        # Сохранение в кэш
        self.cache[cache_key] = {
            'result': result,
            'timestamp': datetime.now(),
            'layer': layer_name,
            'text_length': len(text)
        }
        
        self.access_times[cache_key] = datetime.now()
        self.quality_scores[cache_key] = quality_metrics.overall_score
        self.cache_stats['saves'] += 1
        
        logger.info(f"💾 💿 Сохранено в кэш {layer_name}: "
                   f"качество {quality_metrics.overall_score:.3f}")
    
    def _evict_least_recently_used(self):
        """
        Удаление наименее используемых записей из кэша
        """
        
        if not self.access_times:
            return
        
        # Находим самую старую запись
        oldest_key = min(self.access_times.keys(), 
                        key=lambda k: self.access_times[k])
        
        # Удаляем из всех структур
        if oldest_key in self.cache:
            del self.cache[oldest_key]
        if oldest_key in self.access_times:
            del self.access_times[oldest_key]
        if oldest_key in self.quality_scores:
            del self.quality_scores[oldest_key]
        
        self.cache_stats['evictions'] += 1
        
        logger.info(f"💾 🗑️ Удалена запись из кэша: {oldest_key}")
    
    async def find_similar_cached_results(self, layer_name: str, text: str,
                                        similarity_threshold: float = None) -> List[Tuple[str, Any, float]]:
        """
        Поиск похожих результатов в кэше
        """
        
        config = self.layer_cache_config.get(layer_name, {})
        if not config.get('enabled', False):
            return []
        
        threshold = similarity_threshold or config.get('similarity_threshold', 0.8)
        similar_results = []
        
        # Простая эвристика сходства на основе длины текста
        text_length = len(text)
        
        for cache_key, cached_entry in self.cache.items():
            if not cache_key.startswith(f"{layer_name}:"):
                continue
            
            # Проверка TTL
            if datetime.now() - cached_entry['timestamp'] > self.ttl:
                continue
            
            # Простая оценка сходства по длине
            cached_length = cached_entry['text_length']
            length_similarity = 1.0 - abs(text_length - cached_length) / max(text_length, cached_length)
            
            if length_similarity >= threshold:
                quality = self.quality_scores.get(cache_key, 0.0)
                similar_results.append((cache_key, cached_entry['result'], quality))
        
        # Сортировка по качеству
        similar_results.sort(key=lambda x: x[2], reverse=True)
        
        return similar_results[:3]  # Топ-3 похожих результата
    
    def get_cache_statistics(self) -> Dict[str, Any]:
        """
        Получение статистики кэширования
        """
        
        total_requests = self.cache_stats['hits'] + self.cache_stats['misses']
        hit_rate = self.cache_stats['hits'] / total_requests if total_requests > 0 else 0
        
        # Статистика по слоям
        layer_stats = {}
        for cache_key in self.cache.keys():
            layer = cache_key.split(':')[0]
            if layer not in layer_stats:
                layer_stats[layer] = 0
            layer_stats[layer] += 1
        
        return {
            **self.cache_stats,
            'hit_rate': hit_rate,
            'cache_size': len(self.cache),
            'layer_distribution': layer_stats,
            'average_quality': sum(self.quality_scores.values()) / len(self.quality_scores) 
                             if self.quality_scores else 0.0
        }
    
    def clear_cache(self, layer_name: str = None):
        """
        Очистка кэша (полная или по слою)
        """
        
        if layer_name:
            # Очистка конкретного слоя
            keys_to_remove = [k for k in self.cache.keys() if k.startswith(f"{layer_name}:")]
            for key in keys_to_remove:
                if key in self.cache:
                    del self.cache[key]
                if key in self.access_times:
                    del self.access_times[key]
                if key in self.quality_scores:
                    del self.quality_scores[key]
            
            logger.info(f"💾 🧹 Очищен кэш слоя {layer_name}: {len(keys_to_remove)} записей")
        else:
            # Полная очистка
            cache_size = len(self.cache)
            self.cache.clear()
            self.access_times.clear()
            self.quality_scores.clear()
            
            logger.info(f"💾 🧹 Полная очистка кэша: {cache_size} записей")
    
    def optimize_cache(self):
        """
        Оптимизация кэша - удаление низкокачественных записей
        """
        
        removed_count = 0
        keys_to_remove = []
        
        for cache_key, quality in self.quality_scores.items():
            layer = cache_key.split(':')[0]
            config = self.layer_cache_config.get(layer, {})
            threshold = config.get('quality_threshold', 0.95)
            
            if quality < threshold:
                keys_to_remove.append(cache_key)
        
        for key in keys_to_remove:
            if key in self.cache:
                del self.cache[key]
            if key in self.access_times:
                del self.access_times[key]
            if key in self.quality_scores:
                del self.quality_scores[key]
            removed_count += 1
        
        logger.info(f"💾 ⚡ Оптимизация кэша: удалено {removed_count} записей")
