"""
Конфигурация моделей и динамическое определение размера чанков
"""

import logging
from typing import Dict, Any, Optional, Tuple
from enum import Enum

logger = logging.getLogger(__name__)

class ModelProvider(str, Enum):
    """Провайдеры AI моделей"""
    YANDEX_GPT = "yandex_gpt"
    CLAUDE = "claude"
    OPENAI = "openai"
    MISTRAL = "mistral"
    META = "meta"

class ModelLimits:
    """Лимиты различных моделей"""
    
    # Лимиты в токенах (примерно 1 токен = 4 символа для русского языка)
    MODEL_LIMITS = {
        ModelProvider.YANDEX_GPT: {
            "context_window": 8000,      # токенов
            "chars_per_token": 4,        # символов на токен
            "safe_margin": 0.75          # используем 75% от лимита для безопасности
        },
        ModelProvider.CLAUDE: {
            "context_window": 200000,    # токенов  
            "chars_per_token": 4,
            "safe_margin": 0.85
        },
        ModelProvider.OPENAI: {
            "context_window": 128000,    # для GPT-4 Turbo
            "chars_per_token": 4,
            "safe_margin": 0.80
        },
        ModelProvider.MISTRAL: {
            "context_window": 32000,     # для Mistral Large
            "chars_per_token": 4,
            "safe_margin": 0.80
        },
        ModelProvider.META: {
            "context_window": 32000,     # для Llama-2
            "chars_per_token": 4,
            "safe_margin": 0.80
        }
    }
    
    @classmethod
    def get_model_provider_from_config(cls, ai_router) -> ModelProvider:
        """
        Определение провайдера модели из конфигурации ai_router
        """
        try:
            logger.info("🔍 Определяем провайдер модели из ai_router")
            
            # Пробуем получить информацию из ai_router
            if hasattr(ai_router, 'config'):
                # Проверяем приоритеты провайдеров
                priorities = getattr(ai_router.config, 'provider_priorities', {})
                logger.info(f"📊 Приоритеты провайдеров: {priorities}")
                
                # Находим провайдера с наивысшим приоритетом (меньшее значение = выше приоритет)
                if priorities:
                    top_provider = min(priorities.items(), key=lambda x: x[1])[0]  # ИСПРАВЛЕНО: min вместо max
                    logger.info(f"🎯 Провайдер с наивысшим приоритетом: {top_provider}")
                    
                    if 'yandex' in top_provider.lower():
                        logger.info("✅ Определен провайдер: YandexGPT")
                        return ModelProvider.YANDEX_GPT
                    elif 'claude' in top_provider.lower() or 'anthropic' in top_provider.lower():
                        logger.info("✅ Определен провайдер: Claude")
                        return ModelProvider.CLAUDE
                    elif 'openai' in top_provider.lower() or 'gpt' in top_provider.lower():
                        logger.info("✅ Определен провайдер: OpenAI")
                        return ModelProvider.OPENAI
                    elif 'mistral' in top_provider.lower():
                        logger.info("✅ Определен провайдер: Mistral")
                        return ModelProvider.MISTRAL
                    elif 'meta' in top_provider.lower() or 'llama' in top_provider.lower():
                        logger.info("✅ Определен провайдер: Meta")
                        return ModelProvider.META
            
            # Если не удалось определить из конфигурации, пробуем через роутинг
            if hasattr(ai_router, 'routing_rules'):
                logger.info("🔍 Ищем провайдера в routing_rules")
                rules = getattr(ai_router, 'routing_rules', {})
                logger.info(f"📋 Доступные правила: {list(rules.keys())}")
                
                # Импортируем AnalysisType из ai_router
                from ..ai_router import AnalysisType
                
                # Берем первый доступный провайдер для character_extraction
                char_extraction_providers = rules.get(AnalysisType.CHARACTER_EXTRACTION, [])  # ИСПРАВЛЕНО: используем enum
                logger.info(f"🎭 Провайдеры для character_extraction: {char_extraction_providers}")
                
                if char_extraction_providers:
                    provider_enum = char_extraction_providers[0]
                    provider_value = str(provider_enum.value).lower()  # ИСПРАВЛЕНО: используем .value из enum
                    logger.info(f"🎯 Первый провайдер для character_extraction: {provider_value}")
                    
                    if 'yandex' in provider_value:
                        logger.info("✅ Определен провайдер через routing_rules: YandexGPT")
                        return ModelProvider.YANDEX_GPT
                    elif 'claude' in provider_value:
                        logger.info("✅ Определен провайдер через routing_rules: Claude")
                        return ModelProvider.CLAUDE
                    elif 'openai' in provider_value or 'gpt' in provider_value:
                        logger.info("✅ Определен провайдер через routing_rules: OpenAI")
                        return ModelProvider.OPENAI
            
            # По умолчанию предполагаем YandexGPT (самые строгие лимиты)
            logger.warning("⚠️ Не удалось определить провайдера модели, используем YandexGPT по умолчанию")
            return ModelProvider.YANDEX_GPT
            
        except Exception as e:
            logger.error(f"❌ Ошибка определения провайдера: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            logger.warning("⚠️ Используем YandexGPT по умолчанию из-за ошибки")
            return ModelProvider.YANDEX_GPT
    
    @classmethod
    def get_optimal_chunk_size(cls, model_provider: ModelProvider, 
                             prompt_overhead: int = 2000) -> int:
        """
        Вычисление оптимального размера чанка для модели
        
        Args:
            model_provider: Провайдер модели
            prompt_overhead: Размер служебной информации в промпте (символы)
            
        Returns:
            Оптимальный размер чанка в символах
        """
        limits = cls.MODEL_LIMITS.get(model_provider)
        if not limits:
            logger.warning(f"⚠️ Неизвестный провайдер {model_provider}, используем YandexGPT")
            limits = cls.MODEL_LIMITS[ModelProvider.YANDEX_GPT]
        
        # Вычисляем максимальный размер контекста в символах
        max_context_chars = limits["context_window"] * limits["chars_per_token"]
        
        # Применяем запас безопасности
        safe_context_chars = int(max_context_chars * limits["safe_margin"])
        
        # Вычитаем служебную информацию промпта
        optimal_chunk_size = safe_context_chars - prompt_overhead
        
        # Минимальный размер чанка - 1000 символов
        optimal_chunk_size = max(optimal_chunk_size, 1000)
        
        logger.info(f"📏 Оптимальный размер чанка для {model_provider.value}: {optimal_chunk_size:,} символов")
        logger.debug(f"  📊 Контекстное окно: {limits['context_window']:,} токенов")
        logger.debug(f"  📊 Макс. символов: {max_context_chars:,}")
        logger.debug(f"  📊 С запасом безопасности: {safe_context_chars:,}")
        logger.debug(f"  📊 Служебная информация: {prompt_overhead:,}")
        
        return optimal_chunk_size
    
    @classmethod
    def should_use_chunking(cls, text_length: int, model_provider: ModelProvider,
                          prompt_overhead: int = 2000) -> Tuple[bool, int]:
        """
        Определение нужно ли разбиение на чанки
        
        Args:
            text_length: Длина текста в символах
            model_provider: Провайдер модели  
            prompt_overhead: Размер служебной информации
            
        Returns:
            Tuple[нужно_ли_чанкинг, размер_чанка]
        """
        optimal_chunk_size = cls.get_optimal_chunk_size(model_provider, prompt_overhead)
        
        # Если текст помещается в один чанк - чанкинг не нужен
        if text_length <= optimal_chunk_size:
            logger.info(f"✅ Текст помещается в один чанк ({text_length:,} <= {optimal_chunk_size:,})")
            return False, optimal_chunk_size
        
        # Вычисляем количество чанков
        estimated_chunks = (text_length + optimal_chunk_size - 1) // optimal_chunk_size
        
        logger.info(f"🔪 Требуется разбиение на чанки:")
        logger.info(f"  📄 Длина текста: {text_length:,} символов")
        logger.info(f"  📏 Размер чанка: {optimal_chunk_size:,} символов")
        logger.info(f"  🔢 Ожидаемое количество чанков: {estimated_chunks}")
        
        return True, optimal_chunk_size

class ChunkingStrategy:
    """Стратегия разбиения на чанки для конкретной модели"""
    
    def __init__(self, ai_router):
        self.ai_router = ai_router
        self.model_provider = ModelLimits.get_model_provider_from_config(ai_router)
        
        logger.info(f"🎯 Определен провайдер модели: {self.model_provider.value}")
    
    def get_chunking_config(self, text_length: int) -> Dict[str, Any]:
        """
        Получение конфигурации разбиения для данного текста
        
        Returns:
            {
                'use_chunking': bool,
                'chunk_size': int,
                'overlap_size': int,
                'estimated_chunks': int,
                'model_provider': str
            }
        """
        # Размер служебной информации в промпте (персонажи + инструкции)
        prompt_overhead = 2000
        
        use_chunking, chunk_size = ModelLimits.should_use_chunking(
            text_length, self.model_provider, prompt_overhead
        )
        
        # Размер перекрытия - 3% от размера чанка, но не менее 100 и не более 500
        overlap_size = max(100, min(500, int(chunk_size * 0.03)))
        
        estimated_chunks = 1
        if use_chunking:
            estimated_chunks = (text_length + chunk_size - 1) // chunk_size
        
        config = {
            'use_chunking': use_chunking,
            'chunk_size': chunk_size,
            'overlap_size': overlap_size,
            'estimated_chunks': estimated_chunks,
            'model_provider': self.model_provider.value,
            'text_length': text_length
        }
        
        logger.info(f"📋 Конфигурация разбиения: {config}")
        
        return config

def get_dynamic_chunking_config(ai_router, text_length: int) -> Dict[str, Any]:
    """
    Быстрая функция для получения конфигурации разбиения
    
    Args:
        ai_router: Роутер AI запросов
        text_length: Длина текста
        
    Returns:
        Конфигурация разбиения
    """
    strategy = ChunkingStrategy(ai_router)
    return strategy.get_chunking_config(text_length)