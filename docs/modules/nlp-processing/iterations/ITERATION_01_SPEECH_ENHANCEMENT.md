# Итерация 1: Расширение речевого извлечения (до 100% покрытия)

**Приоритет:** 🔥 ВЫСОКИЙ  
**Время:** 1-2 недели  
**Статус:** Дополнение к существующему SpeechAnalyzer

## Цель итерации

Расширить существующий [`SpeechAnalyzer`](backend/app/services/nlp/analyzers/speech_analyzer.py) до полного покрытия всех типов речи и достижения 100% точности атрибуции.

## Текущее состояние

### ✅ Что уже работает:
- Rule-based анализ для пьес (точность 95%+)
- Поддержка форматов: двоеточие, чеховский, тире
- LLM fallback для прозы
- Фильтрация ремарок и речевых маркеров
- Валидация и дедупликация результатов

### ❌ Что нужно добавить:
- Анафорическое разрешение (местоимения → персонажи)
- Извлечение внутренней речи
- Обработка косвенной речи
- Коллективные сущности как персонажи
- Неантропоморфные агенты
- Контекстная разметка речи
- Временная привязка высказываний

## Техническая реализация

### 1. Создание модуля анафорического разрешения

**Файл:** `backend/app/services/nlp/analyzers/anaphora_resolver.py`

### 2. Создание модуля извлечения внутренней речи

**Файл:** `backend/app/services/nlp/analyzers/inner_speech_extractor.py`

### 3. Создание модуля обработки косвенной речи

**Файл:** `backend/app/services/nlp/analyzers/indirect_speech_processor.py`

### 4. Создание модуля коллективных сущностей

**Файл:** `backend/app/services/nlp/analyzers/collective_entities_extractor.py`

### 5. Создание модуля неантропоморфных агентов

**Файл:** `backend/app/services/nlp/analyzers/non_human_agents_extractor.py`

### 6. Расширение SpeechAnalyzer

**Модификации в:** `backend/app/services/nlp/analyzers/speech_analyzer.py`

```python
class SpeechAnalyzer:
    def __init__(self, ai_router=None, logger=None, file_manager=None):
        # Существующий код...
        
        # Новые компоненты
        self.anaphora_resolver = AnaphoraResolver(natasha_analyzer)
        self.inner_speech_extractor = InnerSpeechExtractor()
        self.indirect_speech_processor = IndirectSpeechProcessor()
        self.collective_entities_extractor = CollectiveEntitiesExtractor()
        self.non_human_agents_extractor = NonHumanAgentsExtractor()
    
    async def analyze_speech_enhanced(self, text: str, characters: List[Character]) -> Tuple[List[SpeechAttribution], Dict[str, Any]]:
        """Расширенный анализ речи с новыми возможностями"""
        
        # 1. Базовый анализ (существующий код)
        attributions, stats = await self.analyze_speech(text, characters)
        
        # 2. Извлечение коллективных сущностей
        collective_entities = await self.collective_entities_extractor.extract_collective_entities(text)
        characters.extend(collective_entities)
        
        # 3. Извлечение неантропоморфных агентов
        non_human_agents = await self.non_human_agents_extractor.extract_non_human_agents(text)
        characters.extend(non_human_agents)
        
        # 4. Анафорическое разрешение
        resolved_attributions = await self.anaphora_resolver.resolve_pronouns(text, characters, attributions)
        attributions.extend(resolved_attributions)
        
        # 5. Извлечение внутренней речи
        inner_speech = await self.inner_speech_extractor.extract_inner_speech(text, characters)
        attributions.extend(inner_speech)
        
        # 6. Обработка косвенной речи
        indirect_speech = await self.indirect_speech_processor.extract_indirect_speech(text, characters)
        attributions.extend(indirect_speech)
        
        # 7. Контекстная разметка и временная привязка
        attributions = self._add_contextual_markup(attributions, text)
        attributions = self._add_temporal_markers(attributions, text)
        
        # 8. Финальная дедупликация
        attributions = self._deduplicate_attributions(attributions)
        
        return attributions, stats
    
    def _add_contextual_markup(self, attributions: List[SpeechAttribution], text: str) -> List[SpeechAttribution]:
        """Добавление контекстной разметки"""
        
    def _add_temporal_markers(self, attributions: List[SpeechAttribution], text: str) -> List[SpeechAttribution]:
        """Добавление временных маркеров"""
```

### 7. Создание модуля контекстной разметки

**Файл:** `backend/app/services/nlp/analyzers/contextual_markup.py`

### 8. Создание модуля временной привязки

**Файл:** `backend/app/services/nlp/analyzers/temporal_attribution.py`

## Структура файлов

```
backend/app/services/nlp/analyzers/
├── speech_analyzer.py                    # Существующий, расширяется
├── anaphora_resolver.py                  # Новый
├── inner_speech_extractor.py             # Новый
├── indirect_speech_processor.py          # Новый
├── collective_entities_extractor.py      # Новый
├── non_human_agents_extractor.py         # Новый
├── contextual_markup.py                  # Новый
└── temporal_attribution.py               # Новый
```

## Тестирование

### Модульные тесты

**Файл:** `backend/tests/test_speech_enhancement.py`

### Интеграционные тесты

**Файл:** `backend/tests/test_speech_analyzer_integration.py`

## Метрики успеха

### Количественные метрики:
- **Точность атрибуции:** 100% (было 95%)
- **Покрытие типов речи:** 100% (прямая, косвенная, внутренняя)
- **Анафорическое разрешение:** ≥90% точности
- **Время обработки:** ≤1 сек на 1000 слов

### Качественные метрики:
- Корректное извлечение всех типов персонажей
- Точная контекстная разметка
- Правильная временная последовательность

## Зависимости

### Библиотеки:
- `natasha` - для морфологического анализа
- `keybert` - для семантического анализа
- Существующие зависимости SpeechAnalyzer

## Риски и митигация

### Риски:
1. **Снижение производительности** - много новых анализаторов
2. **Ложные срабатывания** - неточное определение коллективных сущностей
3. **Сложность интеграции** - много новых компонентов

### Митигация:
1. **Кэширование результатов** промежуточных анализов
2. **Настройка порогов уверенности** для каждого анализатора
3. **Поэтапное внедрение** - по одному анализатору за раз

## Критерии готовности

- [ ] Все новые анализаторы реализованы и протестированы
- [ ] Интеграция с существующим SpeechAnalyzer завершена
- [ ] Достигнута 100% точность атрибуции на тестовых данных
- [ ] Производительность не ухудшилась более чем на 50%
- [ ] Все тесты проходят успешно

---

**Статус:** Готов к реализации  
**Ответственный:** Команда NLP  
**Следующий шаг:** Начать с реализации AnaphoraResolver
