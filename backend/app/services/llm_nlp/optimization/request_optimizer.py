"""
Оптимизация количества LLM запросов для достижения 100% точности
Цель: Снизить с 25-27 до 15-18 запросов
"""

import re
import logging
from typing import Dict, Any, List
from ..core.models import TextComplexity, OptimizedPipeline

logger = logging.getLogger(__name__)


class RequestOptimizer:
    """
    Оптимизация количества LLM запросов для достижения 100% точности
    Цель: Снизить с 25-27 до 15-18 запросов
    """
    
    def __init__(self):
        self.optimization_strategies = {
            'combined_prompts': True,      # Объединение смежных задач
            'local_validation': True,      # Локальная валидация без LLM
            'adaptive_retry': True,        # Умные retry только при необходимости
            'caching': True,              # Кэширование промежуточных результатов
            'progressive_refinement': True # Постепенное улучшение вместо полного retry
        }
        
        # Загружаем конфигурацию
        from ..config import get_nlp_config
        self.config = get_nlp_config()
        
        logger.info("⚡ RequestOptimizer инициализирован")
        logger.info(f"🔧 Стратегии оптимизации: {len(self.optimization_strategies)}")
    
    async def optimize_processing_pipeline(self, text: str) -> OptimizedPipeline:
        """
        Создает оптимизированный пайплайн обработки
        """
        
        logger.info("⚡ Оптимизируем пайплайн обработки...")
        
        # Анализ сложности текста
        complexity = self._analyze_text_complexity(text)
        
        logger.info(f"📊 Сложность текста: {complexity.word_count} слов, "
                   f"{complexity.estimated_characters} персонажей")
        
        # Выбор стратегии на основе сложности
        if complexity.is_simple:
            pipeline = self._create_minimal_pipeline()  # 13-15 запросов
            logger.info("🟢 Выбран минимальный пайплайн (простой текст)")
        elif complexity.is_medium:
            pipeline = self._create_standard_pipeline()  # 15-18 запросов
            logger.info("🟡 Выбран стандартный пайплайн (средний текст)")
        else:
            pipeline = self._create_comprehensive_pipeline()  # 18-22 запроса
            logger.info("🔴 Выбран полный пайплайн (сложный текст)")
        
        logger.info(f"⚡ Оптимизированный пайплайн: {pipeline.total_requests} запросов")
        
        return pipeline
    
    def _analyze_text_complexity(self, text: str) -> TextComplexity:
        """
        Локальный анализ сложности текста без LLM запроса
        """
        
        # Подсчет базовых метрик
        word_count = len(text.split())
        char_count = len(text)
        paragraph_count = len(text.split('\n\n'))
        dialogue_markers = text.count('"') + text.count('«') + text.count('—')
        
        # Оценка количества персонажей (приблизительно)
        potential_names = len(re.findall(r'\b[А-ЯЁ][а-яё]+\b', text))
        pronoun_count = len(re.findall(r'\b(он|она|они|его|её|их)\b', text, re.IGNORECASE))
        
        # Расчет плотности диалогов
        dialogue_density = dialogue_markers / char_count if char_count > 0 else 0
        
        # Структурная сложность
        structural_complexity = paragraph_count / word_count * 1000 if word_count > 0 else 0
        
        # Определение категории сложности
        is_simple = word_count < 1000 and potential_names < 10
        is_medium = 1000 <= word_count < 5000 and potential_names < 20
        is_complex = word_count >= 5000 or potential_names >= 20
        
        return TextComplexity(
            word_count=word_count,
            estimated_characters=min(potential_names // 3, 10),
            dialogue_density=dialogue_density,
            structural_complexity=structural_complexity,
            is_simple=is_simple,
            is_medium=is_medium,
            is_complex=is_complex
        )
    
    def _create_minimal_pipeline(self) -> OptimizedPipeline:
        """Минимальный пайплайн для простых текстов - использует конфигурацию"""
        return OptimizedPipeline(
            structural_requests=self.config.structural.max_requests if self.config.structural.enabled else 0,
            semantic_requests=self.config.semantic.max_requests if self.config.semantic.enabled else 0,
            character_requests=self.config.character.max_requests if self.config.character.enabled else 0,
            contextual_requests=self.config.contextual.max_requests if self.config.contextual.enabled else 0,
            relational_requests=self.config.relational.max_requests if self.config.relational.enabled else 0,
            integration_requests=1
        )
    
    def _create_standard_pipeline(self) -> OptimizedPipeline:
        """Стандартный пайплайн для средних текстов - использует конфигурацию"""
        return OptimizedPipeline(
            structural_requests=self.config.structural.max_requests if self.config.structural.enabled else 0,
            semantic_requests=self.config.semantic.max_requests if self.config.semantic.enabled else 0,
            character_requests=self.config.character.max_requests if self.config.character.enabled else 0,
            contextual_requests=self.config.contextual.max_requests if self.config.contextual.enabled else 0,
            relational_requests=self.config.relational.max_requests if self.config.relational.enabled else 0,
            integration_requests=2
        )
    
    def _create_comprehensive_pipeline(self) -> OptimizedPipeline:
        """Полный пайплайн для сложных текстов - использует конфигурацию"""
        return OptimizedPipeline(
            structural_requests=self.config.structural.max_requests if self.config.structural.enabled else 0,
            semantic_requests=self.config.semantic.max_requests if self.config.semantic.enabled else 0,
            character_requests=self.config.character.max_requests if self.config.character.enabled else 0,
            contextual_requests=self.config.contextual.max_requests if self.config.contextual.enabled else 0,
            relational_requests=self.config.relational.max_requests if self.config.relational.enabled else 0,
            integration_requests=2
        )
    
    def calculate_optimization_score(self, actual_requests: int, 
                                   expected_requests: int) -> float:
        """Расчет оценки оптимизации"""
        
        if actual_requests <= expected_requests:
            return 1.0
        
        # Штраф за превышение ожидаемого количества запросов
        excess_ratio = (actual_requests - expected_requests) / expected_requests
        
        if excess_ratio <= 0.1:  # До 10% превышения
            return 0.9
        elif excess_ratio <= 0.2:  # До 20% превышения
            return 0.8
        elif excess_ratio <= 0.3:  # До 30% превышения
            return 0.7
        else:
            return max(0.5, 1.0 - excess_ratio)
    
    def get_optimization_recommendations(self, pipeline: OptimizedPipeline) -> List[str]:
        """Получение рекомендаций по оптимизации"""
        
        recommendations = []
        
        if pipeline.total_requests > 20:
            recommendations.append("Рассмотреть объединение промптов для снижения запросов")
        
        if pipeline.character_requests > 6:
            recommendations.append("Оптимизировать персонажный слой - слишком много запросов")
        
        if pipeline.integration_requests > 3:
            recommendations.append("Упростить интеграцию результатов")
        
        return recommendations if recommendations else ["Пайплайн оптимален"]
