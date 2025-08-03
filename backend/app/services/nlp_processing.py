"""
NLP модуль с интеграцией NLP v3
Поддерживает как новый NLP v3 (для пьес), так и legacy систему (для других текстов)
"""

import asyncio
import logging
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from enum import Enum
import concurrent.futures

# Импорт упрощенного NLP v3 адаптера
from .nlp_v3_simple_adapter import get_nlp_v3_simple_adapter
# from .ai_router import ai_router  # ВРЕМЕННО ОТКЛЮЧЕНО
ai_router = None  # Заглушка

# Простое логирование
logger = logging.getLogger(__name__)

def log_info(logger, message):
    logger.info(message)

def log_success(logger, message):
    logger.info(f"✅ {message}")

def log_error(logger, message):
    logger.error(f"❌ {message}")

def log_warning(logger, message):
    logger.warning(f"⚠️ {message}")

def start_processing_block(logger, message):
    logger.info(f"🚀 {message}")

def end_processing_block(logger, message):
    logger.info(f"✅ {message} завершен")
# ============================================================================
# СОВМЕСТИМЫЕ ТИПЫ ДАННЫХ (для обратной совместимости)
# ============================================================================

class SpeechType(Enum):
    """Типы речи персонажей (совместимость)"""
    DIALOGUE = "dialogue"
    MONOLOGUE = "monologue"
    INTERNAL = "internal"
    AUTHOR = "author"

@dataclass
class Character:
    """Персонаж произведения (совместимость)"""
    name: str
    aliases: List[str]
    mentions_count: int
    first_mention: int
    importance_score: float

@dataclass
class SpeechAttribution:
    """Атрибуция речи персонажу (совместимость)"""
    character_name: str
    text: str
    position: int
    speech_type: SpeechType
    confidence: float

@dataclass
class EmotionalMarkup:
    """Эмоциональная разметка (совместимость)"""
    text: str
    position: int
    emotion: str
    intensity: float
    confidence: float

@dataclass
class ContextMarkup:
    """Контекстуальная разметка (совместимость)"""
    text: str
    position: int
    context_type: str
    description: str

@dataclass
class QualityMetrics:
    """Метрики качества обработки (совместимость)"""
    character_extraction_accuracy: float
    speech_attribution_accuracy: float
    dialogue_coverage: float
    processing_time: float

@dataclass
class NLPResult:
    """Результат NLP обработки (совместимость)"""
    characters: List[Character]
    speech_attribution: List[SpeechAttribution]
    emotional_markup: List[EmotionalMarkup]
    context_markup: List[ContextMarkup]
    quality_metrics: QualityMetrics

# ============================================================================
# ОСНОВНОЙ КЛАСС NLP ПРОЦЕССОРА
# ============================================================================

class NLPProcessor:
    """
    Упрощенный NLP процессор с поддержкой только NLP v3
    - Использует NLP v3 для всех текстов
    """
    
    def __init__(self):
        """Инициализация процессора"""
        self.nlp_v3_adapter = None
        self._initialize_processors()
        log_success(logger, "Упрощенный NLP Processor инициализирован")
    
    def _initialize_processors(self):
        """Инициализация процессоров"""
        start_processing_block(logger, "Инициализация процессоров")
        
        # Инициализация упрощенного NLP v3 адаптера
        try:
            self.nlp_v3_adapter = get_nlp_v3_simple_adapter(ai_router=None, enable_logging=True)  # ai_router отключен
            log_success(logger, "Упрощенный NLP v3 адаптер инициализирован (без AI router)")
        except Exception as e:
            log_error(logger, f"Ошибка инициализации упрощенного NLP v3 адаптера: {e}")
            self.nlp_v3_adapter = None
        
        end_processing_block(logger, "Инициализация процессоров")
    
    async def process_text(self, text: str, prefer_v3: bool = True) -> NLPResult:
        """
        Основной метод обработки текста
        
        Args:
            text: Текст для обработки
            prefer_v3: Предпочитать NLP v3 (всегда True теперь)
        """
        start_processing_block(logger, "Обработка текста через NLP v3")
        log_info(logger, f"Обработка текста длиной {len(text)} символов")
        
        # Используем только NLP v3 адаптер
        if not self.nlp_v3_adapter:
            log_error(logger, "NLP v3 адаптер недоступен")
            end_processing_block(logger, "Обработка текста через NLP v3")
            return self._create_empty_result()
        
        try:
            log_info(logger, "Используем NLP v3 адаптер")
            result = await self.nlp_v3_adapter.process_text(text, use_v3_for_plays=True)
            log_success(logger, "Текст успешно обработан через NLP v3 адаптер")
            end_processing_block(logger, "Обработка текста через NLP v3")
            return result
        except Exception as e:
            log_error(logger, f"Ошибка обработки через NLP v3 адаптер: {e}")
            end_processing_block(logger, "Обработка текста через NLP v3")
            return self._create_empty_result()
    
    
    def _create_empty_result(self) -> NLPResult:
        """Создание пустого результата при ошибке"""
        start_processing_block(logger, "Создание пустого результата")
        log_warning(logger, "Создается пустой результат из-за ошибки")
        
        empty_result = NLPResult(
            characters=[],
            speech_attribution=[],
            emotional_markup=[],
            context_markup=[],
            quality_metrics=QualityMetrics(0.0, 0.0, 0.0, 0.0)
        )
        
        end_processing_block(logger, "Создание пустого результата")
        return empty_result

# ============================================================================
# ГЛОБАЛЬНЫЕ ФУНКЦИИ И ЭКЗЕМПЛЯРЫ
# ============================================================================

# Глобальный экземпляр процессора
_nlp_processor_instance = None

def get_nlp_processor():
    """Получение глобального экземпляра NLP процессора"""
    global _nlp_processor_instance
    if _nlp_processor_instance is None:
        _nlp_processor_instance = NLPProcessor()
    return _nlp_processor_instance

# Для обратной совместимости
nlp_processor = get_nlp_processor

async def process_text_for_analysis_async(text: str) -> NLPResult:
    """Асинхронная функция для анализа текста"""
    start_processing_block(logger, "Асинхронная обработка текста для анализа")
    log_info(logger, f"📄 Обработка текста длиной {len(text)} символов")
    
    result = await get_nlp_processor().process_text(text)
    
    log_success(logger, "✅ Асинхронная обработка текста завершена")
    end_processing_block(logger, "Асинхронная обработка текста для анализа")
    return result

def process_text_for_analysis(text: str) -> NLPResult:
    """
    Синхронная функция-обертка для обработки текста
    """
    start_processing_block(logger, "Синхронная обработка текста")
    try:
        # Проверяем, есть ли уже запущенный event loop
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # Если loop уже запущен, создаем задачу в отдельном потоке
            def run_in_thread():
                new_loop = asyncio.new_event_loop()
                asyncio.set_event_loop(new_loop)
                try:
                    return new_loop.run_until_complete(get_nlp_processor().process_text(text))
                finally:
                    new_loop.close()
            
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(run_in_thread)
                result = future.result()
                end_processing_block(logger, "Синхронная обработка текста")
                return result
        else:
            # Если нет активного loop, используем существующий
            result = loop.run_until_complete(get_nlp_processor().process_text(text))
            end_processing_block(logger, "Синхронная обработка текста")
            return result
    except RuntimeError:
        # Fallback: создаем новый loop в отдельном потоке
        def run_in_thread():
            new_loop = asyncio.new_event_loop()
            asyncio.set_event_loop(new_loop)
            try:
                return new_loop.run_until_complete(get_nlp_processor().process_text(text))
            finally:
                new_loop.close()
        
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future = executor.submit(run_in_thread)
            result = future.result()
            end_processing_block(logger, "Синхронная обработка текста")
            return result

def deserialize_nlp_result(nlp_json_data: dict) -> NLPResult:
    """Десериализация NLP результатов из JSON обратно в объект NLPResult"""
    start_processing_block(logger, "Десериализация NLP результатов")
    
    # Восстанавливаем персонажей
    characters = []
    for char_data in nlp_json_data.get('characters', []):
        character = Character(
            name=char_data.get('name', ''),
            aliases=char_data.get('aliases', []),
            mentions_count=char_data.get('mentions_count', 0),
            first_mention=char_data.get('first_mention', 0),
            importance_score=char_data.get('importance_score', 0.0)
        )
        characters.append(character)
    
    log_info(logger, f"👥 Восстановлено {len(characters)} персонажей")
    
    # Восстанавливаем атрибуцию речи
    speech_attribution = []
    for speech_data in nlp_json_data.get('speech_attribution', []):
        speech_type = SpeechType(speech_data.get('speech_type', 'dialogue'))
        speech = SpeechAttribution(
            character_name=speech_data.get('character_name', ''),
            text=speech_data.get('text', ''),
            position=speech_data.get('position', 0),
            speech_type=speech_type,
            confidence=speech_data.get('confidence', 0.0)
        )
        speech_attribution.append(speech)
    
    log_info(logger, f"🗣 Восстановлено {len(speech_attribution)} атрибуций речи")
    
    # Восстанавливаем эмоциональную разметку
    emotional_markup = []
    for emotion_data in nlp_json_data.get('emotional_markup', []):
        emotion = EmotionalMarkup(
            text=emotion_data.get('text', ''),
            position=emotion_data.get('position', 0),
            emotion=emotion_data.get('emotion', ''),
            intensity=emotion_data.get('intensity', 0.0),
            confidence=emotion_data.get('confidence', 0.0)
        )
        emotional_markup.append(emotion)
    
    log_info(logger, f"😊 Восстановлено {len(emotional_markup)} эмоциональных разметок")
    
    # Восстанавливаем контекстуальную разметку
    context_markup = []
    for context_data in nlp_json_data.get('context_markup', []):
        context = ContextMarkup(
            text=context_data.get('text', ''),
            position=context_data.get('position', 0),
            context_type=context_data.get('context_type', ''),
            description=context_data.get('description', '')
        )
        context_markup.append(context)
    
    log_info(logger, f"📋 Восстановлено {len(context_markup)} контекстуальных разметок")
    
    # Восстанавливаем метрики качества
    quality_data = nlp_json_data.get('quality_metrics', {})
    quality_metrics = QualityMetrics(
        character_extraction_accuracy=quality_data.get('character_extraction_accuracy', 0.0),
        speech_attribution_accuracy=quality_data.get('speech_attribution_accuracy', 0.0),
        dialogue_coverage=quality_data.get('dialogue_coverage', 0.0),
        processing_time=quality_data.get('processing_time', 0.0)
    )
    
    # Создаем объект результата
    nlp_result = NLPResult(
        characters=characters,
        speech_attribution=speech_attribution,
        emotional_markup=emotional_markup,
        context_markup=context_markup,
        quality_metrics=quality_metrics
    )
    
    log_success(logger, "✅ Десериализация NLP результатов завершена")
    end_processing_block(logger, "Десериализация NLP результатов")
    return nlp_result
