# Итерация 3: Семантическое извлечение - Образно-стилистический анализ

**Приоритет:** 🔶 ВЫСОКИЙ  
**Время:** 2-3 недели  
**Зависимости:** Итерации 1-2

## Цель итерации

Создать систему образно-стилистического анализа в рамках **NLP v3** для извлечения метафор, символов, эпитетов и культурных реалий из литературных текстов.

## Текущее состояние

### ✅ Что уже работает в NLP v3:
- **Базовое тематическое моделирование** в [`StructureAnalyzer`](backend/app/services/nlp/analyzers/structure_analyzer.py)
- **KeyBERT для извлечения ключевых слов** в других анализаторах
- **Natasha для морфологического анализа**
- **Модульная архитектура анализаторов** в [`backend/app/services/nlp/analyzers/`](backend/app/services/nlp/analyzers/)

### ❌ Что НЕ используется:
- **SemanticLayer в llm_nlp** - НЕ ИСПОЛЬЗУЕТСЯ в проекте
- Нужно создать **отдельную реализацию** в рамках NLP v3

### ❌ Что нужно реализовать согласно плану доработок:
- **Извлечение метафор и сравнений**
- **Определение символических элементов**
- **Анализ эпитетов и характеристик**
- **Извлечение культурных реалий**
- **Определение исторических контекстов**
- **Анализ специфических понятий эпохи**
- **Расширенная семантическая разметка**

## Техническая реализация

### 1. Создание основного семантического анализатора

**Файл:** `backend/app/services/nlp/analyzers/semantic_analyzer.py`

```python
class SemanticAnalyzer:
    """
    Семантический анализатор для NLP v3
    
    Особенности:
    - Интеграция с KeyBERT и Natasha
    - Модульная архитектура с поданализаторами
    - Совместимость с существующими анализаторами NLP v3
    """
    
    def __init__(self, ai_router=None, logger: Optional[SimpleNLPLogger] = None, 
                 file_manager: Optional[FileManager] = None):
        self.ai_router = ai_router
        self.logger = logger
        self.file_manager = file_manager
        
        # Инициализация поданализаторов
        self.metaphor_analyzer = MetaphorAnalyzer()
        self.symbol_analyzer = SymbolAnalyzer()
        self.epithet_analyzer = EpithetAnalyzer()
        self.cultural_analyzer = CulturalAnalyzer()
        
        if self.logger:
            self.logger.log_step_start("Инициализация SemanticAnalyzer", {
                'ai_router_available': ai_router is not None,
                'subanalyzers_count': 4
            })
    
    async def analyze(self, text: str, characters: List[Character]) -> Tuple[SemanticAnalysis, Dict[str, Any]]:
        """
        Основной метод семантического анализа
        
        Args:
            text: Текст для анализа
            characters: Список персонажей
            
        Returns:
            Кортеж (результат семантического анализа, статистика)
        """
        start_time = time.time()
        
        if self.logger:
            step_start = self.logger.log_step_start("Семантический анализ", {
                'text_length': len(text),
                'characters_count': len(characters)
            })
        
        try:
            # Создаем объект результата
            analysis = SemanticAnalysis()
            
            # 1. Анализ метафор и сравнений
            analysis.metaphors = await self.metaphor_analyzer.analyze_metaphors(text)
            
            # 2. Анализ символических элементов
            analysis.symbols = await self.symbol_analyzer.analyze_symbols(text)
            
            # 3. Анализ эпитетов
            analysis.epithets = await self.epithet_analyzer.analyze_epithets(text)
            
            # 4. Анализ культурных реалий
            analysis.cultural_elements = await self.cultural_analyzer.analyze_cultural_elements(text)
            
            # 5. Интеграция результатов
            analysis = self._integrate_semantic_elements(analysis, text)
            
            # Статистика
            stats = {
                'method_used': 'nlp_v3_semantic',
                'processing_time': time.time() - start_time,
                'metaphors_count': len(analysis.metaphors),
                'symbols_count': len(analysis.symbols),
                'epithets_count': len(analysis.epithets),
                'cultural_elements_count': len(analysis.cultural_elements),
                'semantic_density': self._calculate_semantic_density(analysis, text)
            }
            
            # Сохраняем результаты
            if self.file_manager:
                self.file_manager.save_step('semantic_analysis', analysis, 3)
            
            if self.logger:
                self.logger.log_step_complete("Семантический анализ", step_start, {
                    'total_elements': len(analysis.metaphors) + len(analysis.symbols) + len(analysis.epithets),
                    'semantic_density': stats['semantic_density']
                })
            
            return analysis, stats
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Семантический анализ", e)
            
            return SemanticAnalysis(), {
                'method_used': 'error',
                'error': str(e),
                'processing_time': time.time() - start_time
            }
    
    def _integrate_semantic_elements(self, analysis: SemanticAnalysis, text: str) -> SemanticAnalysis:
        """Интеграция семантических элементов"""
        
        # Создаем семантическую карту текста
        analysis.semantic_map = self._create_semantic_map(analysis, text)
        
        # Определяем доминирующие семантические поля
        analysis.dominant_fields = self._identify_dominant_semantic_fields(analysis)
        
        # Анализируем семантические связи
        analysis.semantic_relations = self._analyze_semantic_relations(analysis)
        
        return analysis
    
    def _calculate_semantic_density(self, analysis: SemanticAnalysis, text: str) -> float:
        """Расчет семантической плотности текста"""
        
        total_elements = (len(analysis.metaphors) + len(analysis.symbols) + 
                         len(analysis.epithets) + len(analysis.cultural_elements))
        
        words_count = len(text.split())
        
        return total_elements / words_count if words_count > 0 else 0.0
```

### 2. Модель результата семантического анализа

**Файл:** `backend/app/services/nlp/core/models.py` (дополнение)

```python
class SemanticElement:
    """Базовый класс для семантических элементов"""
    
    def __init__(self, element_type: str, text: str, position: int, 
                 confidence: float, metadata: Dict = None):
        self.element_type = element_type  # metaphor, symbol, epithet, cultural
        self.text = text
        self.position = position
        self.confidence = confidence
        self.metadata = metadata or {}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "element_type": self.element_type,
            "text": self.text,
            "position": self.position,
            "confidence": self.confidence,
            "metadata": self.metadata
        }


class SemanticAnalysis:
    """Модель результата семантического анализа"""
    
    def __init__(self):
        self.metaphors: List[SemanticElement] = []
        self.symbols: List[SemanticElement] = []
        self.epithets: List[SemanticElement] = []
        self.cultural_elements: List[SemanticElement] = []
        self.semantic_map: Dict[str, Any] = {}
        self.dominant_fields: List[str] = []
        self.semantic_relations: List[Dict[str, Any]] = []
        self.total_elements: int = 0
        self.metadata: Dict[str, Any] = {}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "metaphors": [m.to_dict() for m in self.metaphors],
            "symbols": [s.to_dict() for s in self.symbols],
            "epithets": [e.to_dict() for e in self.epithets],
            "cultural_elements": [c.to_dict() for c in self.cultural_elements],
            "semantic_map": self.semantic_map,
            "dominant_fields": self.dominant_fields,
            "semantic_relations": self.semantic_relations,
            "total_elements": self.total_elements,
            "metadata": self.metadata
        }
```

### 3. Анализатор метафор (упрощенная версия для NLP v3)

**Файл:** `backend/app/services/nlp/analyzers/metaphor_analyzer.py`

```python
class MetaphorAnalyzer:
    """Анализатор метафор для NLP v3"""
    
    def __init__(self):
        # Паттерны для поиска сравнений
        self.comparison_patterns = [
            r'как\s+([^,\.!?]+)',
            r'словно\s+([^,\.!?]+)',
            r'будто\s+([^,\.!?]+)',
            r'точно\s+([^,\.!?]+)',
            r'подобно\s+([^,\.!?]+)',
            r'похож\w*\s+на\s+([^,\.!?]+)'
        ]
        
        # Метафорические конструкции
        self.metaphor_patterns = [
            r'([а-яё]+)\s+—\s+([а-яё\s]+)',
            r'([а-яё]+)\s+это\s+([а-яё\s]+)'
        ]
    
    async def analyze_metaphors(self, text: str) -> List[SemanticElement]:
        """Анализ метафор в тексте"""
        
        metaphors = []
        
        # 1. Поиск сравнений
        comparisons = self._find_comparisons(text)
        metaphors.extend(comparisons)
        
        # 2. Поиск метафорических конструкций
        metaphorical_constructions = self._find_metaphorical_constructions(text)
        metaphors.extend(metaphorical_constructions)
        
        return metaphors
    
    def _find_comparisons(self, text: str) -> List[SemanticElement]:
        """Поиск сравнений"""
        
        comparisons = []
        
        for pattern in self.comparison_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            
            for match in matches:
                comparison = SemanticElement(
                    element_type='comparison',
                    text=match.group(0),
                    position=match.start(),
                    confidence=0.9,
                    metadata={
                        'marker': match.group(0).split()[0],
                        'compared_object': match.group(1).strip(),
                        'context': self._extract_context(text, match.start(), match.end())
                    }
                )
                comparisons.append(comparison)
        
        return comparisons
    
    def _find_metaphorical_constructions(self, text: str) -> List[SemanticElement]:
        """Поиск метафорических конструкций"""
        
        metaphors = []
        
        for pattern in self.metaphor_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            
            for match in matches:
                metaphor = SemanticElement(
                    element_type='metaphor',
                    text=match.group(0),
                    position=match.start(),
                    confidence=0.7,
                    metadata={
                        'subject': match.group(1).strip(),
                        'predicate': match.group(2).strip(),
                        'context': self._extract_context(text, match.start(), match.end())
                    }
                )
                metaphors.append(metaphor)
        
        return metaphors
    
    def _extract_context(self, text: str, start: int, end: int, window: int = 50) -> str:
        """Извлечение контекста"""
        
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        
        return text[context_start:context_end].strip()
```

### 4. Анализатор символов (упрощенная версия)

**Файл:** `backend/app/services/nlp/analyzers/symbol_analyzer.py`

```python
class SymbolAnalyzer:
    """Анализатор символов для NLP v3"""
    
    def __init__(self):
        # Базовый словарь символов
        self.symbols_dict = {
            'солнце': ['жизнь', 'энергия', 'божественность'],
            'луна': ['тайна', 'женственность', 'изменчивость'],
            'звезда': ['судьба', 'надежда', 'недостижимость'],
            'море': ['бесконечность', 'стихия', 'свобода'],
            'дорога': ['жизненный путь', 'выбор', 'судьба'],
            'дом': ['защита', 'семья', 'стабильность'],
            'зеркало': ['отражение', 'истина', 'самопознание'],
            'окно': ['граница', 'возможность', 'взгляд в мир']
        }
    
    async def analyze_symbols(self, text: str) -> List[SemanticElement]:
        """Анализ символов в тексте"""
        
        symbols = []
        text_lower = text.lower()
        
        for symbol, meanings in self.symbols_dict.items():
            # Ищем все вхождения символа
            for match in re.finditer(r'\b' + re.escape(symbol) + r'\b', text_lower):
                context = self._extract_context(text, match.start(), match.end())
                
                # Проверяем символическое использование
                if self._is_symbolic_usage(symbol, context):
                    semantic_element = SemanticElement(
                        element_type='symbol',
                        text=symbol,
                        position=match.start(),
                        confidence=0.8,
                        metadata={
                            'possible_meanings': meanings,
                            'context': context,
                            'symbolic_function': self._determine_symbolic_function(context)
                        }
                    )
                    symbols.append(semantic_element)
        
        return symbols
    
    def _is_symbolic_usage(self, symbol: str, context: str) -> bool:
        """Проверка символического использования"""
        
        # Простые индикаторы символического использования
        symbolic_indicators = ['как', 'словно', 'символ', 'означает', 'выражает']
        
        return any(indicator in context.lower() for indicator in symbolic_indicators)
    
    def _determine_symbolic_function(self, context: str) -> str:
        """Определение функции символа"""
        
        if any(word in context.lower() for word in ['персонаж', 'герой', 'характер']):
            return 'character_symbolism'
        elif any(word in context.lower() for word in ['тема', 'идея', 'смысл']):
            return 'thematic_symbolism'
        else:
            return 'general_symbolism'
    
    def _extract_context(self, text: str, start: int, end: int, window: int = 100) -> str:
        """Извлечение контекста"""
        
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        
        return text[context_start:context_end].strip()
```

### 5. Анализатор эпитетов (упрощенная версия)

**Файл:** `backend/app/services/nlp/analyzers/epithet_analyzer.py`

```python
class EpithetAnalyzer:
    """Анализатор эпитетов для NLP v3"""
    
    def __init__(self):
        # Типы эпитетов
        self.epithet_categories = {
            'color': ['белый', 'черный', 'красный', 'синий', 'зеленый', 'золотой'],
            'size': ['большой', 'маленький', 'огромный', 'крошечный'],
            'emotional': ['грустный', 'веселый', 'печальный', 'радостный', 'мрачный'],
            'aesthetic': ['красивый', 'прекрасный', 'великолепный', 'изящный']
        }
        
        # Паттерн для поиска эпитетов
        self.epithet_pattern = r'([а-яё]+(?:ый|ий|ой|ая|яя|ое|ее|ые|ие))\s+([а-яё]+)'
    
    async def analyze_epithets(self, text: str) -> List[SemanticElement]:
        """Анализ эпитетов в тексте"""
        
        epithets = []
        
        matches = re.finditer(self.epithet_pattern, text, re.IGNORECASE)
        
        for match in matches:
            adjective = match.group(1).lower()
            noun = match.group(2).lower()
            
            # Проверяем, является ли прилагательное эпитетом
            category = self._classify_epithet(adjective)
            
            if category:
                epithet = SemanticElement(
                    element_type='epithet',
                    text=match.group(0),
                    position=match.start(),
                    confidence=0.8,
                    metadata={
                        'adjective': adjective,
                        'noun': noun,
                        'category': category,
                        'context': self._extract_context(text, match.start(), match.end())
                    }
                )
                epithets.append(epithet)
        
        return epithets
    
    def _classify_epithet(self, adjective: str) -> Optional[str]:
        """Классификация эпитета по категориям"""
        
        for category, words in self.epithet_categories.items():
            if any(word in adjective for word in words):
                return category
        
        return None
    
    def _extract_context(self, text: str, start: int, end: int, window: int = 50) -> str:
        """Извлечение контекста"""
        
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        
        return text[context_start:context_end].strip()
```

### 6. Анализатор культурных реалий

**Файл:** `backend/app/services/nlp/analyzers/cultural_analyzer.py`

```python
class CulturalAnalyzer:
    """Анализатор культурных реалий для NLP v3"""
    
    def __init__(self):
        # Словарь культурных реалий по эпохам
        self.cultural_elements = {
            'russian_19th': {
                'social': ['барин', 'крепостной', 'дворянин', 'купец', 'мещанин'],
                'objects': ['самовар', 'тройка', 'изба', 'усадьба', 'карета'],
                'customs': ['именины', 'масленица', 'святки', 'крестины'],
                'titles': ['ваше благородие', 'ваше превосходительство', 'батюшка']
            },
            'general_russian': {
                'folklore': ['домовой', 'леший', 'русалка', 'баба-яга'],
                'religion': ['икона', 'молебен', 'исповедь', 'причастие'],
                'nature': ['березка', 'рябина', 'калина', 'ромашка']
            }
        }
    
    async def analyze_cultural_elements(self, text: str) -> List[SemanticElement]:
        """Анализ культурных реалий в тексте"""
        
        cultural_elements = []
        text_lower = text.lower()
        
        for era, categories in self.cultural_elements.items():
            for category, elements in categories.items():
                for element in elements:
                    # Ищем вхождения культурной реалии
                    for match in re.finditer(r'\b' + re.escape(element) + r'\b', text_lower):
                        cultural_element = SemanticElement(
                            element_type='cultural_element',
                            text=element,
                            position=match.start(),
                            confidence=0.9,
                            metadata={
                                'era': era,
                                'category': category,
                                'context': self._extract_context(text, match.start(), match.end()),
                                'cultural_significance': self._determine_cultural_significance(element, category)
                            }
                        )
                        cultural_elements.append(cultural_element)
        
        return cultural_elements
    
    def _determine_cultural_significance(self, element: str, category: str) -> str:
        """Определение культурной значимости элемента"""
        
        significance_map = {
            'social': 'social_hierarchy',
            'objects': 'material_culture',
            'customs': 'traditions',
            'titles': 'social_etiquette',
            'folklore': 'mythological_worldview',
            'religion': 'spiritual_culture',
            'nature': 'natural_symbolism'
        }
        
        return significance_map.get(category, 'general_cultural')
    
    def _extract_context(self, text: str, start: int, end: int, window: int = 100) -> str:
        """Извлечение контекста"""
        
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        
        return text[context_start:context_end].strip()
```

## Интеграция с NLP v3 Pipeline

**Модификации в:** `backend/app/services/nlp/core/pipeline.py`

```python
class NLPv3Pipeline:
    def __init__(self, enable_cache: bool = True):
        # Существующие анализаторы...
        
        # Новый семантический анализатор
        self.semantic_analyzer = SemanticAnalyzer(logger=self.logger, file_manager=self.file_manager)
    
    async def process(self, text: str, session_id: str) -> NLPResult:
        """Расширенная обработка с семантическим анализом"""
        
        # Существующая обработка...
        
        # Семантический анализ
        if self.semantic_analyzer:
            self.logger.info("Запуск семантического анализа...")
            semantic_analysis, semantic_stats = await self.semantic_analyzer.analyze(text, result.characters)
            result.semantic_analysis = semantic_analysis
            
            self.logger.info(f"Семантический анализ завершен: {semantic_analysis.total_elements} элементов")
        
        return result
```

## Структура файлов

```
backend/app/services/nlp/analyzers/
├── semantic_analyzer.py           # Новый - основной анализатор
├── metaphor_analyzer.py           # Новый
├── symbol_analyzer.py             # Новый
├── epithet_analyzer.py            # Новый
├── cultural_analyzer.py           # Новый
├── speech_analyzer.py             # Существующий
├── structure_analyzer.py          # Существующий
├── behavior_analyzer.py           # Существующий
└── emotion_analyzer.py            # Существующий
```

## Тестирование

### Модульные тесты

**Файл:** `backend/tests/test_semantic_analysis.py`

```python
class TestSemanticAnalysis:
    
    def test_metaphor_detection(self):
        """Тест обнаружения метафор"""
        
    def test_symbol_analysis(self):
        """Тест анализа символов"""
        
    def test_epithet_extraction(self):
        """Тест извлечения эпитетов"""
        
    def test_cultural_elements_detection(self):
        """Тест обнаружения культурных реалий"""
        
    def test_semantic_integration(self):
        """Тест интеграции семантических элементов"""
```

## Метрики успеха

### Количественные метрики:
- **Точность обнаружения метафор:** ≥80%
- **Полнота извлечения символов:** ≥75%
- **Точность классификации эпитетов:** ≥85%
- **Покрытие культурных реалий:** ≥90% для известных элементов
- **Производительность:** ≤3 сек на 1000 слов

### Качественные метрики:
- Корректная классификация семантических элементов
- Точная контекстуальная интерпретация
- Правильная интеграция с другими анализаторами

## Зависимости

### Библиотеки:
- Существующие зависимости NLP v3 (KeyBERT, Natasha)
- Дополнительных библиотек не требуется

### Интеграция:
- Обновление [`NLPv3Pipeline`](backend/app/services/nlp/core/pipeline.py)
- Расширение [`NLPResult`](backend/app/services/nlp/core/models.py)

## Критерии готовности

- [ ] Все семантические анализаторы реализованы и протестированы
- [ ] Интеграция с NLP v3 Pipeline завершена
- [ ] Достигнуты целевые метрики точности
- [ ] Производительность соответствует требованиям
- [ ] Все тесты проходят успешно

---

**Статус:** Готов к реализации  
**Ответственный:** Команда NLP  
**Следующий шаг:** Начать с реализации SemanticAnalyzer и MetaphorAnalyzer
