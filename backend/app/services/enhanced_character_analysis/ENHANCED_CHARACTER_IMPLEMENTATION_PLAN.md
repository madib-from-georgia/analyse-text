# План реализации расширенного экстрактора персонажей

## Этап 1: Создание базовых моделей данных

### Файл: `backend/app/services/enhanced_character_analysis/models.py`

```python
"""
Модели данных для расширенного анализа персонажей
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum

class AnalysisType(str, Enum):
    """Типы анализа персонажей"""
    CHARACTER_EXTRACTION = "character_extraction"
    SPEECH_ATTRIBUTION = "speech_attribution"
    BEHAVIOR_ANALYSIS = "behavior_analysis"
    EMOTION_ANALYSIS = "emotion_analysis"
    INTERACTION_ANALYSIS = "interaction_analysis"

class Gender(str, Enum):
    """Пол персонажа"""
    MALE = "male"
    FEMALE = "female"
    UNKNOWN = "unknown"

class RoleInText(str, Enum):
    """Роль персонажа в тексте"""
    MAIN = "main"
    SECONDARY = "secondary"
    EPISODIC = "episodic"
    COLLECTIVE = "collective"

@dataclass
class EnhancedCharacter:
    """Расширенная модель персонажа"""
    # Базовая информация (совместимость с SimpleCharacter)
    name: str
    aliases: List[str]
    description: str
    importance: float  # 0.0 - 1.0
    first_mention_position: int
    total_mentions: int
    
    # Расширенная информация
    character_id: str
    gender: Gender = Gender.UNKNOWN
    role_in_text: RoleInText = RoleInText.EPISODIC
    social_status: str = ""
    
    # Результаты анализов (заполняются по мере выполнения)
    speech_attributions: List['SpeechAttribution'] = field(default_factory=list)
    behaviors: List['BehaviorAnalysis'] = field(default_factory=list)
    emotions: List['EmotionAnalysis'] = field(default_factory=list)
    interactions: List['CharacterInteraction'] = field(default_factory=list)

@dataclass
class SpeechAttribution:
    """Атрибуция речи персонажу"""
    speech_id: str
    text: str
    character_id: str
    start_position: int
    end_position: int
    confidence: float  # 0.0 - 1.0
    attribution_method: str  # direct_marker, contextual, grammatical, semantic
    speech_markers: List[str] = field(default_factory=list)
    reasoning: str = ""

@dataclass
class BehaviorAnalysis:
    """Анализ поведения персонажа"""
    behavior_id: str
    character_id: str
    action_type: str  # physical_action, mental_state, decision, reaction
    description: str
    context: str
    position: int
    intensity: float = 0.5  # 0.0 - 1.0

@dataclass
class EmotionAnalysis:
    """Анализ эмоций персонажа"""
    emotion_id: str
    character_id: str
    emotion_type: str  # joy, anger, fear, sadness, surprise, disgust, etc.
    intensity: float  # 0.0 - 1.0
    trigger: str
    description: str
    position: int
    duration: str = "momentary"  # momentary, short, extended

@dataclass
class CharacterInteraction:
    """Взаимодействие между персонажами"""
    interaction_id: str
    character1_id: str
    character2_id: str
    interaction_type: str  # dialogue, conflict, cooperation, romantic, familial
    description: str
    context: str
    position: int
    intensity: float = 0.5  # 0.0 - 1.0

@dataclass
class EnhancedAnalysisResult:
    """Результат расширенного анализа персонажей"""
    characters: List[EnhancedCharacter]
    processing_time: float
    success: bool
    analysis_types_completed: List[str]
    total_speech_attributions: int = 0
    total_behaviors: int = 0
    total_emotions: int = 0
    total_interactions: int = 0
    error_message: Optional[str] = None
```

## Этап 2: Создание базового экстрактора персонажей

### Файл: `backend/app/services/enhanced_character_analysis/extractors/__init__.py`

```python
"""
Модульные экстракторы для анализа персонажей
"""

from .character_extractor import CharacterExtractor
from .speech_attributor import SpeechAttributor
from .behavior_analyzer import BehaviorAnalyzer
from .emotion_analyzer import EmotionAnalyzer
from .interaction_analyzer import InteractionAnalyzer

__all__ = [
    'CharacterExtractor',
    'SpeechAttributor', 
    'BehaviorAnalyzer',
    'EmotionAnalyzer',
    'InteractionAnalyzer'
]
```

### Файл: `backend/app/services/enhanced_character_analysis/extractors/character_extractor.py`

```python
"""
Экстрактор для комплексного извлечения персонажей
"""

import logging
import json
from typing import List, Dict, Any
from ..models import EnhancedCharacter, Gender, RoleInText

logger = logging.getLogger(__name__)

class CharacterExtractor:
    """Комплексное извлечение персонажей с расширенной информацией"""
    
    def __init__(self, ai_router):
        self.ai_router = ai_router
        logger.info("🎭 CharacterExtractor инициализирован")
    
    async def extract_characters(self, text: str) -> List[EnhancedCharacter]:
        """Извлечение всех персонажей с полной информацией"""
        
        logger.info("🔍 Начинаем комплексное извлечение персонажей")
        
        prompt = self._create_extraction_prompt(text)
        
        try:
            # Отправляем запрос к LLM
            result = await self.ai_router.route_request(
                analysis_type="character_extraction",
                character_context=prompt,
                character_name="ALL_CHARACTERS"
            )
            
            if not result.get("success", False):
                raise Exception(f"AI роутер вернул ошибку: {result.get('error', 'Неизвестная ошибка')}")
            
            # Извлекаем ответ
            response = result.get("raw_response", "")
            if not response:
                response = str(result.get("data", {}))
            
            # Парсим ответ
            characters = self._parse_characters_response(response, text)
            
            logger.info(f"✅ Извлечено {len(characters)} персонажей")
            return characters
            
        except Exception as e:
            logger.error(f"❌ Ошибка извлечения персонажей: {e}")
            return []
    
    def _create_extraction_prompt(self, text: str) -> str:
        """Создание промпта для извлечения персонажей"""
        
        return f"""
Ты - эксперт-филолог с 20-летним опытом анализа персонажей художественных произведений.

ЗАДАЧА: Найди ВСЕХ персонажей в тексте с максимальной точностью и полной информацией.

ТРЕБОВАНИЯ:
1. Найди ВСЕ упоминания персонажей (прямые и косвенные)
2. Определи основное имя и все альтернативные формы
3. Установи пол персонажа (мужской/женский/неизвестный)
4. Определи роль в тексте (главный/второстепенный/эпизодический)
5. Оцени социальный статус и важность
6. Подсчитай упоминания и найди первое упоминание

АНАЛИЗИРУЙ:
- Имена, фамилии, отчества, прозвища
- Местоимения и их связи с персонажами
- Социальные роли, профессии, титулы
- Родственные связи и отношения
- Коллективные сущности (семья, народ)

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "characters": [
    {{
      "name": "Основное имя персонажа",
      "aliases": ["альтернативные имена", "прозвища"],
      "description": "Краткое описание роли и характеристик",
      "gender": "male/female/unknown",
      "role_in_text": "main/secondary/episodic",
      "social_status": "описание социального положения",
      "importance": 0.9,
      "mentions": ["первое упоминание", "второе упоминание"]
    }}
  ]
}}

ТЕКСТ ДЛЯ АНАЛИЗА:
{text[:3000]}{"..." if len(text) > 3000 else ""}
"""
    
    def _parse_characters_response(self, response: str, original_text: str) -> List[EnhancedCharacter]:
        """Парсинг ответа LLM и создание объектов персонажей"""
        
        try:
            # Извлекаем JSON из ответа
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                logger.error("❌ Не найден JSON в ответе LLM")
                return []
            
            json_str = response[json_start:json_end]
            data = json.loads(json_str)
            
            characters = []
            
            for i, char_data in enumerate(data.get('characters', []), 1):
                # Создаем уникальный ID
                character_id = f"char_{i}_{char_data.get('name', 'unknown').replace(' ', '_').lower()}"
                
                # Определяем пол
                gender_str = char_data.get('gender', 'unknown').lower()
                gender = Gender.MALE if gender_str == 'male' else Gender.FEMALE if gender_str == 'female' else Gender.UNKNOWN
                
                # Определяем роль
                role_str = char_data.get('role_in_text', 'episodic').lower()
                role = RoleInText.MAIN if role_str == 'main' else RoleInText.SECONDARY if role_str == 'secondary' else RoleInText.EPISODIC
                
                # Находим позицию первого упоминания
                first_position = self._find_first_mention_position(
                    original_text, 
                    char_data.get('name', ''),
                    char_data.get('aliases', [])
                )
                
                # Подсчитываем упоминания
                total_mentions = self._count_total_mentions(
                    original_text,
                    char_data.get('name', ''),
                    char_data.get('aliases', [])
                )
                
                character = EnhancedCharacter(
                    name=char_data.get('name', ''),
                    aliases=char_data.get('aliases', []),
                    description=char_data.get('description', ''),
                    importance=float(char_data.get('importance', 0.5)),
                    first_mention_position=first_position,
                    total_mentions=total_mentions,
                    character_id=character_id,
                    gender=gender,
                    role_in_text=role,
                    social_status=char_data.get('social_status', '')
                )
                
                characters.append(character)
                logger.info(f"📝 Персонаж: {character.name} ({character.gender.value}, {character.role_in_text.value})")
            
            # Сортируем по важности
            characters.sort(key=lambda x: x.importance, reverse=True)
            
            return characters
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ Ошибка парсинга JSON: {e}")
            return []
        except Exception as e:
            logger.error(f"❌ Ошибка обработки ответа: {e}")
            return []
    
    def _find_first_mention_position(self, text: str, name: str, aliases: List[str]) -> int:
        """Находит позицию первого упоминания персонажа"""
        all_names = [name] + aliases
        positions = []
        
        for char_name in all_names:
            if char_name:
                pos = text.lower().find(char_name.lower())
                if pos != -1:
                    positions.append(pos)
        
        return min(positions) if positions else -1
    
    def _count_total_mentions(self, text: str, name: str, aliases: List[str]) -> int:
        """Подсчитывает общее количество упоминаний персонажа"""
        all_names = [name] + aliases
        total_count = 0
        text_lower = text.lower()
        
        for char_name in all_names:
            if char_name:
                count = text_lower.count(char_name.lower())
                total_count += count
        
        return total_count
```

## Этап 3: Создание анализатора речи

### Файл: `backend/app/services/enhanced_character_analysis/extractors/speech_attributor.py`

```python
"""
Анализатор для атрибуции речи персонажам
"""

import logging
import json
from typing import List, Dict, Any
from ..models import EnhancedCharacter, SpeechAttribution

logger = logging.getLogger(__name__)

class SpeechAttributor:
    """Атрибуция речи персонажам"""
    
    def __init__(self, ai_router):
        self.ai_router = ai_router
        logger.info("🗣️ SpeechAttributor инициализирован")
    
    async def attribute_speech(self, text: str, characters: List[EnhancedCharacter]) -> List[SpeechAttribution]:
        """Атрибуция всех реплик персонажам"""
        
        logger.info(f"🗣️ Начинаем атрибуцию речи для {len(characters)} персонажей")
        
        if not characters:
            logger.warning("⚠️ Нет персонажей для атрибуции речи")
            return []
        
        prompt = self._create_attribution_prompt(text, characters)
        
        try:
            result = await self.ai_router.route_request(
                analysis_type="character_extraction",
                character_context=prompt,
                character_name="SPEECH_ATTRIBUTION"
            )
            
            if not result.get("success", False):
                raise Exception(f"AI роутер вернул ошибку: {result.get('error')}")
            
            response = result.get("raw_response", "")
            if not response:
                response = str(result.get("data", {}))
            
            attributions = self._parse_speech_response(response, characters)
            
            logger.info(f"✅ Атрибутировано {len(attributions)} реплик")
            return attributions
            
        except Exception as e:
            logger.error(f"❌ Ошибка атрибуции речи: {e}")
            return []
    
    def _create_attribution_prompt(self, text: str, characters: List[EnhancedCharacter]) -> str:
        """Создание промпта для атрибуции речи"""
        
        # Форматируем список персонажей
        chars_info = []
        for char in characters:
            char_info = f"- {char.name} (ID: {char.character_id})"
            if char.aliases:
                char_info += f" [также: {', '.join(char.aliases)}]"
            char_info += f" - {char.gender.value}, {char.role_in_text.value}"
            chars_info.append(char_info)
        
        characters_list = "\n".join(chars_info)
        
        return f"""
Ты - эксперт по атрибуции речи в художественных текстах.

ЗАДАЧА: Найди ВСЕ реплики в тексте и точно определи, кто их произносит.

ПЕРСОНАЖИ В ТЕКСТЕ:
{characters_list}

ТРЕБОВАНИЯ:
1. Найди все прямые реплики (в кавычках, после тире)
2. Определи говорящего по контекстным маркерам
3. Используй грамматические согласования
4. Учитывай порядок в диалоге
5. Анализируй стиль речи

МЕТОДЫ АТРИБУЦИИ:
- direct_marker: "сказал Иван", "ответила Мария"
- contextual: порядок реплик в диалоге
- grammatical: согласование по роду/числу
- semantic: соответствие стилю персонажа

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "speech_attributions": [
    {{
      "text": "точный текст реплики",
      "character_id": "char_1_ivan",
      "start_position": 150,
      "end_position": 200,
      "confidence": 0.95,
      "attribution_method": "direct_marker",
      "speech_markers": ["сказал Иван"],
      "reasoning": "Прямое указание 'сказал Иван' после реплики"
    }}
  ]
}}

ТЕКСТ ДЛЯ АНАЛИЗА:
{text[:3000]}{"..." if len(text) > 3000 else ""}
"""
    
    def _parse_speech_response(self, response: str, characters: List[EnhancedCharacter]) -> List[SpeechAttribution]:
        """Парсинг ответа LLM для атрибуции речи"""
        
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                logger.error("❌ Не найден JSON в ответе атрибуции речи")
                return []
            
            json_str = response[json_start:json_end]
            data = json.loads(json_str)
            
            attributions = []
            char_ids = {char.character_id for char in characters}
            
            for i, speech_data in enumerate(data.get('speech_attributions', []), 1):
                speech_id = f"speech_{i}"
                character_id = speech_data.get('character_id', '')
                
                # Проверяем, что персонаж существует
                if character_id not in char_ids:
                    logger.warning(f"⚠️ Неизвестный персонаж в атрибуции: {character_id}")
                    continue
                
                attribution = SpeechAttribution(
                    speech_id=speech_id,
                    text=speech_data.get('text', ''),
                    character_id=character_id,
                    start_position=speech_data.get('start_position', 0),
                    end_position=speech_data.get('end_position', 0),
                    confidence=float(speech_data.get('confidence', 0.5)),
                    attribution_method=speech_data.get('attribution_method', 'unknown'),
                    speech_markers=speech_data.get('speech_markers', []),
                    reasoning=speech_data.get('reasoning', '')
                )
                
                attributions.append(attribution)
                logger.debug(f"🗣️ Реплика: '{attribution.text[:50]}...' -> {character_id}")
            
            return attributions
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ Ошибка парсинга JSON атрибуции речи: {e}")
            return []
        except Exception as e:
            logger.error(f"❌ Ошибка обработки атрибуции речи: {e}")
            return []
```

## Этап 4: Создание остальных анализаторов

### Структура остальных анализаторов:

1. **BehaviorAnalyzer** - анализ поведения персонажей
2. **EmotionAnalyzer** - анализ эмоций персонажей  
3. **InteractionAnalyzer** - анализ взаимодействий между персонажами

Каждый следует той же структуре:
- Конструктор с ai_router
- Основной метод анализа
- Создание промпта
- Парсинг ответа LLM
- Возврат структурированных данных

## Этап 5: Главный координатор

### Файл: `backend/app/services/enhanced_character_analysis/enhanced_extractor.py`

```python
"""
Главный класс для комплексного анализа персонажей
"""

import asyncio
import logging
import time
from typing import List, Optional, Dict, Any
from .models import EnhancedAnalysisResult, AnalysisType
from .extractors import (
    CharacterExtractor,
    SpeechAttributor,
    BehaviorAnalyzer, 
    EmotionAnalyzer,
    InteractionAnalyzer
)

logger = logging.getLogger(__name__)

class EnhancedCharacterExtractor:
    """Главный класс для комплексного анализа персонажей"""
    
    def __init__(self, ai_router):
        self.ai_router = ai_router
        
        # Инициализируем все анализаторы
        self.character_extractor = CharacterExtractor(ai_router)
        self.speech_attributor = SpeechAttributor(ai_router)
        self.behavior_analyzer = BehaviorAnalyzer(ai_router)
        self.emotion_analyzer = EmotionAnalyzer(ai_router)
        self.interaction_analyzer = InteractionAnalyzer(ai_router)
        
        logger.info("🎭 EnhancedCharacterExtractor инициализирован")
    
    async def full_analysis(self, text: str, 
                          analysis_types: Optional[List[str]] = None) -> EnhancedAnalysisResult:
        """Полный анализ персонажей с выбранными типами анализа"""
        
        start_time = time.time()
        
        if analysis_types is None:
            analysis_types = [
                AnalysisType.CHARACTER_EXTRACTION,
                AnalysisType.SPEECH_ATTRIBUTION,
                AnalysisType.BEHAVIOR_ANALYSIS,
                AnalysisType.EMOTION_ANALYSIS,
                AnalysisType.INTERACTION_ANALYSIS
            ]
        
        logger.info(f"🚀 Начинаем полный анализ с типами: {analysis_types}")
        
        try:
            # Этап 1: Извлечение персонажей (обязательно)
            characters = await self.character_extractor.extract_characters(text)
            
            if not characters:
                logger.warning("⚠️ Персонажи не найдены, анализ прерван")
                return EnhancedAnalysisResult(
                    characters=[],
                    processing_time=time.time() - start_time,
                    success=False,
                    analysis_types_completed=[],
                    error_message="Персонажи не найдены"
                )
            
            completed_types = [AnalysisType.CHARACTER_EXTRACTION]
            
            # Этап 2: Параллельное выполнение остальных анализов
            tasks = []
            
            if AnalysisType.SPEECH_ATTRIBUTION in analysis_types:
                tasks.append(self._run_speech_attribution(text, characters))
            
            if AnalysisType.BEHAVIOR_ANALYSIS in analysis_types:
                tasks.append(self._run_behavior_analysis(text, characters))
            
            if AnalysisType.EMOTION_ANALYSIS in analysis_types:
                tasks.append(self._run_emotion_analysis(text, characters))
            
            if AnalysisType.INTERACTION_ANALYSIS in analysis_types:
                tasks.append(self._run_interaction_analysis(text, characters))
            
            # Выполняем задачи параллельно
            if tasks:
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Обрабатываем результаты
                for i, result in enumerate(results):
                    if isinstance(result, Exception):
                        logger.error(f"❌ Ошибка в задаче {i}: {result}")
                    else:
                        analysis_type, data = result
                        completed_types.append(analysis_type)
                        self._assign_analysis_to_characters(characters, analysis_type, data)
            
            # Подсчитываем статистику
            total_speech = sum(len(char.speech_attributions) for char in characters)
            total_behaviors = sum(len(char.behaviors) for char in characters)
            total_emotions = sum(len(char.emotions) for char in characters)
            total_interactions = sum(len(char.interactions) for char in characters)
            
            processing_time = time.time() - start_time
            
            logger.info(f"✅ Анализ завершен за {processing_time:.2f}с")
            logger.info(f"📊 Найдено: {len(characters)} персонажей, {total_speech} реплик, "
                       f"{total_behaviors} поведений, {total_emotions} эмоций, {total_interactions} взаимодействий")
            
            return EnhancedAnalysisResult(
                characters=characters,
                processing_time=processing_time,
                success=True,
                analysis_types_completed=completed_types,
                total_speech_attributions=total_speech,
                total_behaviors=total_behaviors,
                total_emotions=total_emotions,
                total_interactions=total_interactions
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"❌ Критическая ошибка анализа: {e}")
            
            return EnhancedAnalysisResult(
                characters=[],
                processing_time=processing_time,
                success=False,
                analysis_types_completed=[],
                error_message=str(e)
            )
    
    # Методы для быстрого анализа
    async def extract_characters_only(self, text: str) -> EnhancedAnalysisResult:
        """Только извлечение персонажей"""
        return await self.full_analysis(text, [AnalysisType.CHARACTER_EXTRACTION])
    
    async def extract_with_speech(self, text: str) -> EnhancedAnalysisResult:
        """Персонажи + атрибуция речи"""
        return await self.full_analysis(text, [
            AnalysisType.CHARACTER_EXTRACTION,
            AnalysisType.SPEECH_ATTRIBUTION
        ])
```

## Этап 6: Тестирование и интеграция

### Создание тестового скрипта
### Обновление документации
### Интеграция с существующей системой

## Следующие шаги

1. Переключиться в режим Code
2. Создать структуру директорий
3. Реализовать модели данных
4. Реализовать CharacterExtractor
5. Реализовать остальные анализаторы
6. Создать главный класс
7. Написать тесты
8. Обновить документацию

Готов к переходу к реализации!
