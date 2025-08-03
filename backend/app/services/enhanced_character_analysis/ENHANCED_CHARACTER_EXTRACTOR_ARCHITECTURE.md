# Архитектура расширенного экстрактора персонажей

## Обзор системы

Модульная система для комплексного анализа персонажей в художественных текстах, основанная на принципах простоты и эффективности из `simple_character_extractor.py`, но расширенная функциональностью из `character.py`.

## Принципы архитектуры

### 🎯 Основные принципы
- **Модульность** - каждый тип анализа в отдельном классе
- **Простота** - без сложной валидации и проверок точности
- **Эффективность** - минимум запросов к LLM
- **Расширяемость** - легко добавлять новые типы анализа
- **Совместимость** - работает с существующим AI роутером

### 🚫 Что НЕ включаем
- Сложную многоуровневую валидацию
- Проверки точности и качества
- Retry механизмы (используем базовые из AI роутера)
- Перекрестную валидацию результатов

## Структура модулей

### 1. Базовые модели данных

```python
@dataclass
class EnhancedCharacter:
    # Базовая информация (из simple_character_extractor)
    name: str
    aliases: List[str]
    description: str
    importance: float
    first_mention_position: int
    total_mentions: int
    
    # Расширенная информация
    gender: str
    role_in_text: str
    social_status: str
    character_id: str
    
    # Анализы (заполняются по мере выполнения)
    speech_attributions: List['SpeechAttribution'] = field(default_factory=list)
    behaviors: List['BehaviorAnalysis'] = field(default_factory=list)
    emotions: List['EmotionAnalysis'] = field(default_factory=list)
    interactions: List['CharacterInteraction'] = field(default_factory=list)

@dataclass
class SpeechAttribution:
    speech_id: str
    text: str
    character_id: str
    start_position: int
    end_position: int
    confidence: float
    attribution_method: str
    speech_markers: List[str]

@dataclass
class BehaviorAnalysis:
    behavior_id: str
    character_id: str
    action_type: str  # physical_action, mental_state, decision
    description: str
    context: str
    position: int

@dataclass
class EmotionAnalysis:
    emotion_id: str
    character_id: str
    emotion_type: str
    intensity: float  # 0.0 - 1.0
    trigger: str
    description: str
    position: int

@dataclass
class CharacterInteraction:
    interaction_id: str
    character1_id: str
    character2_id: str
    interaction_type: str  # dialogue, conflict, cooperation, etc.
    description: str
    context: str
    position: int

@dataclass
class EnhancedAnalysisResult:
    characters: List[EnhancedCharacter]
    processing_time: float
    success: bool
    analysis_types_completed: List[str]
    error_message: Optional[str] = None
```

### 2. Модульные анализаторы

#### 2.1 CharacterExtractor
```python
class CharacterExtractor:
    """Извлечение базовой информации о персонажах"""
    
    async def extract_characters(self, text: str) -> List[EnhancedCharacter]:
        """Комплексное извлечение персонажей с расширенной информацией"""
        # Один запрос к LLM для получения всей базовой информации
        # Включает: имена, пол, роль, социальный статус, важность
```

#### 2.2 SpeechAttributor  
```python
class SpeechAttributor:
    """Атрибуция речи персонажам"""
    
    async def attribute_speech(self, text: str, characters: List[EnhancedCharacter]) -> List[SpeechAttribution]:
        """Связывание реплик с персонажами"""
        # Один запрос к LLM для атрибуции всех реплик
        # Использует информацию о персонажах для точной атрибуции
```

#### 2.3 BehaviorAnalyzer
```python
class BehaviorAnalyzer:
    """Анализ поведенческих проявлений персонажей"""
    
    async def analyze_behaviors(self, text: str, characters: List[EnhancedCharacter]) -> List[BehaviorAnalysis]:
        """Извлечение действий, решений, ментальных состояний"""
        # Один запрос к LLM для анализа поведения всех персонажей
```

#### 2.4 EmotionAnalyzer
```python
class EmotionAnalyzer:
    """Анализ эмоциональных состояний персонажей"""
    
    async def analyze_emotions(self, text: str, characters: List[EnhancedCharacter]) -> List[EmotionAnalysis]:
        """Извлечение эмоций, их интенсивности и триггеров"""
        # Один запрос к LLM для анализа эмоций всех персонажей
```

#### 2.5 InteractionAnalyzer
```python
class InteractionAnalyzer:
    """Анализ взаимодействий между персонажами"""
    
    async def analyze_interactions(self, text: str, characters: List[EnhancedCharacter]) -> List[CharacterInteraction]:
        """Извлечение взаимодействий, конфликтов, сотрудничества"""
        # Один запрос к LLM для анализа всех взаимодействий
```

### 3. Главный координатор

#### 3.1 EnhancedCharacterExtractor
```python
class EnhancedCharacterExtractor:
    """Главный класс для комплексного анализа персонажей"""
    
    def __init__(self):
        self.character_extractor = CharacterExtractor()
        self.speech_attributor = SpeechAttributor()
        self.behavior_analyzer = BehaviorAnalyzer()
        self.emotion_analyzer = EmotionAnalyzer()
        self.interaction_analyzer = InteractionAnalyzer()
    
    async def full_analysis(self, text: str, analysis_types: List[str] = None) -> EnhancedAnalysisResult:
        """Полный анализ персонажей с выбранными типами анализа"""
        
    async def extract_characters_only(self, text: str) -> EnhancedAnalysisResult:
        """Только извлечение персонажей (быстрый режим)"""
        
    async def extract_with_speech(self, text: str) -> EnhancedAnalysisResult:
        """Персонажи + атрибуция речи"""
        
    async def extract_with_behavior(self, text: str) -> EnhancedAnalysisResult:
        """Персонажи + поведенческий анализ"""
        
    async def extract_with_emotions(self, text: str) -> EnhancedAnalysisResult:
        """Персонажи + эмоциональный анализ"""
        
    async def extract_with_interactions(self, text: str) -> EnhancedAnalysisResult:
        """Персонажи + анализ взаимодействий"""
```

## Структура файлов

```
backend/app/services/enhanced_character_analysis/
├── __init__.py
├── models.py                    # Все модели данных
├── extractors/
│   ├── __init__.py
│   ├── character_extractor.py   # CharacterExtractor
│   ├── speech_attributor.py     # SpeechAttributor  
│   ├── behavior_analyzer.py     # BehaviorAnalyzer
│   ├── emotion_analyzer.py      # EmotionAnalyzer
│   └── interaction_analyzer.py  # InteractionAnalyzer
├── enhanced_extractor.py        # EnhancedCharacterExtractor
└── utils.py                     # Вспомогательные функции
```

## Промпты для LLM

### 4.1 Принципы создания промптов
- **Специализация** - каждый промпт решает одну задачу
- **Структурированность** - четкий JSON формат ответа
- **Контекстность** - используем информацию о персонажах из предыдущих этапов
- **Эффективность** - минимум слов, максимум информации

### 4.2 Примеры промптов

#### Извлечение персонажей
```
Найди ВСЕХ персонажей в тексте. Для каждого определи:
- Основное имя и альтернативные формы
- Пол (мужской/женский/неизвестный)  
- Роль в тексте (главный/второстепенный/эпизодический)
- Социальный статус
- Важность (0.0-1.0)

Формат ответа: JSON с массивом characters
```

#### Атрибуция речи
```
Персонажи: [список персонажей]

Найди ВСЕ реплики в тексте и определи, кто их произносит.
Используй контекстные маркеры, грамматические согласования, порядок в диалоге.

Формат ответа: JSON с массивом speech_attributions
```

## Интеграция с существующей системой

### 5.1 Совместимость с AI роутером
- Используем существующий `ai_router` для всех LLM запросов
- Тип анализа: `"character_extraction"` для всех запросов
- Обработка ошибок через стандартные механизмы

### 5.2 Обратная совместимость
```python
# Функции-обертки для совместимости с simple_character_extractor
async def extract_characters_simple_format(text: str) -> CharacterExtractionResult:
    """Возвращает результат в формате simple_character_extractor"""
    
def convert_to_simple_characters(enhanced_chars: List[EnhancedCharacter]) -> List[SimpleCharacter]:
    """Конвертация в простой формат"""
```

## Производительность и оптимизация

### 6.1 Количество LLM запросов
- **Минимальный режим**: 1 запрос (только персонажи)
- **Полный анализ**: 5 запросов максимум
  1. Извлечение персонажей
  2. Атрибуция речи  
  3. Анализ поведения
  4. Анализ эмоций
  5. Анализ взаимодействий

### 6.2 Параллельное выполнение
```python
# Независимые анализы можно выполнять параллельно
async def parallel_analysis(text: str, characters: List[EnhancedCharacter]):
    tasks = [
        behavior_analyzer.analyze_behaviors(text, characters),
        emotion_analyzer.analyze_emotions(text, characters),
        interaction_analyzer.analyze_interactions(text, characters)
    ]
    return await asyncio.gather(*tasks)
```

## Тестирование

### 7.1 Тестовые сценарии
- Тест базового извлечения персонажей
- Тест атрибуции речи
- Тест поведенческого анализа  
- Тест эмоционального анализа
- Тест анализа взаимодействий
- Тест полного анализа
- Тест производительности

### 7.2 Сравнение с оригинальными модулями
- Сравнение с `simple_character_extractor.py`
- Сравнение с `character.py` (без валидации)
- Метрики: количество найденных персонажей, время обработки, качество результатов

## Развертывание

### 8.1 Поэтапное внедрение
1. **Фаза 1**: Базовое извлечение персонажей (расширенная версия simple)
2. **Фаза 2**: Добавление атрибуции речи
3. **Фаза 3**: Добавление поведенческого анализа
4. **Фаза 4**: Добавление эмоционального анализа  
5. **Фаза 5**: Добавление анализа взаимодействий

### 8.2 Конфигурация
```python
class AnalysisConfig:
    enable_speech_attribution: bool = True
    enable_behavior_analysis: bool = True
    enable_emotion_analysis: bool = True
    enable_interaction_analysis: bool = True
    parallel_execution: bool = True
    max_characters_limit: int = 50
```

## Заключение

Данная архитектура обеспечивает:
- ✅ **Модульность** - легко добавлять/убирать анализы
- ✅ **Простоту** - без сложной валидации
- ✅ **Эффективность** - минимум LLM запросов
- ✅ **Расширяемость** - новые типы анализа
- ✅ **Совместимость** - с существующей системой
- ✅ **Производительность** - параллельное выполнение
- ✅ **Тестируемость** - четкое разделение ответственности

Система готова к поэтапной реализации и интеграции в существующий проект.
