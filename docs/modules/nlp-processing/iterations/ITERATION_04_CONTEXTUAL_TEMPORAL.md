# Итерация 4: Контекстуальное извлечение - Временно-культурный анализ

**Приоритет:** 🔷 СРЕДНИЙ  
**Время:** 2 недели  
**Зависимости:** Итерации 1-3

## Цель итерации

Создать систему временно-культурного анализа для извлечения исторического контекста, временных маркеров и социальных реалий из литературных текстов.

## Текущее состояние

### ✅ Что уже работает в NLP v3:
- **Базовый анализ культурных реалий** в [`CulturalAnalyzer`](backend/app/services/nlp/analyzers/cultural_analyzer.py) (из Итерации 3)
- **Тематическое моделирование** в [`StructureAnalyzer`](backend/app/services/nlp/analyzers/structure_analyzer.py)
- **KeyBERT и Natasha** для семантического и морфологического анализа

### ❌ Что нужно реализовать согласно плану доработок:
- **Извлечение временных маркеров** - упоминания дат, исторических событий, эпох
- **Определение исторических событий** - привязка к конкретным историческим периодам
- **Анализ хронологии** - временная последовательность событий в тексте
- **Анализ социальных институтов** - упоминания семьи, церкви, государства, образования
- **Извлечение статусных указателей** - титулы, звания, профессии, социальные роли
- **Определение иерархических отношений** - господство, подчинение, равенство
- **Поиск прямых цитат** - ссылки на других авторов и произведения
- **Анализ культурных отсылок** - упоминания традиций, обрядов, праздников
- **Извлечение языковых заимствований** - иностранные слова, диалектизмы, архаизмы

## Техническая реализация

### 1. Создание основного контекстуального анализатора

**Файл:** `backend/app/services/nlp/analyzers/contextual_analyzer.py`

```python
class ContextualAnalyzer:
    """
    Контекстуальный анализатор для NLP v3
    
    Особенности:
    - Временно-культурный анализ
    - Социальный контекст
    - Интертекстуальные связи
    - Интеграция с существующими анализаторами NLP v3
    """
    
    def __init__(self, ai_router=None, logger: Optional[SimpleNLPLogger] = None, 
                 file_manager: Optional[FileManager] = None):
        self.ai_router = ai_router
        self.logger = logger
        self.file_manager = file_manager
        
        # Инициализация поданализаторов
        self.temporal_analyzer = TemporalAnalyzer()
        self.social_analyzer = SocialAnalyzer()
        self.intertextual_analyzer = IntertextualAnalyzer()
        
        if self.logger:
            self.logger.log_step_start("Инициализация ContextualAnalyzer", {
                'ai_router_available': ai_router is not None,
                'subanalyzers_count': 3
            })
    
    async def analyze(self, text: str, characters: List[Character]) -> Tuple[ContextualAnalysis, Dict[str, Any]]:
        """
        Основной метод контекстуального анализа
        
        Args:
            text: Текст для анализа
            characters: Список персонажей
            
        Returns:
            Кортеж (результат контекстуального анализа, статистика)
        """
        start_time = time.time()
        
        if self.logger:
            step_start = self.logger.log_step_start("Контекстуальный анализ", {
                'text_length': len(text),
                'characters_count': len(characters)
            })
        
        try:
            # Создаем объект результата
            analysis = ContextualAnalysis()
            
            # 1. Временной анализ
            analysis.temporal_context = await self.temporal_analyzer.analyze_temporal_context(text)
            
            # 2. Социальный анализ
            analysis.social_context = await self.social_analyzer.analyze_social_context(text, characters)
            
            # 3. Интертекстуальный анализ
            analysis.intertextual_context = await self.intertextual_analyzer.analyze_intertextual_context(text)
            
            # 4. Интеграция контекстов
            analysis = self._integrate_contexts(analysis, text)
            
            # Статистика
            stats = {
                'method_used': 'nlp_v3_contextual',
                'processing_time': time.time() - start_time,
                'temporal_markers_count': len(analysis.temporal_context.get('temporal_markers', [])),
                'social_indicators_count': len(analysis.social_context.get('social_indicators', [])),
                'intertextual_references_count': len(analysis.intertextual_context.get('references', [])),
                'historical_period': analysis.temporal_context.get('estimated_period', 'unknown')
            }
            
            # Сохраняем результаты
            if self.file_manager:
                self.file_manager.save_step('contextual_analysis', analysis, 4)
            
            if self.logger:
                self.logger.log_step_complete("Контекстуальный анализ", step_start, {
                    'historical_period': stats['historical_period'],
                    'total_context_elements': (stats['temporal_markers_count'] + 
                                             stats['social_indicators_count'] + 
                                             stats['intertextual_references_count'])
                })
            
            return analysis, stats
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Контекстуальный анализ", e)
            
            return ContextualAnalysis(), {
                'method_used': 'error',
                'error': str(e),
                'processing_time': time.time() - start_time
            }
    
    def _integrate_contexts(self, analysis: ContextualAnalysis, text: str) -> ContextualAnalysis:
        """Интеграция различных контекстов"""
        
        # Определяем общий исторический период
        analysis.integrated_period = self._determine_integrated_period(analysis)
        
        # Создаем контекстуальную карту
        analysis.contextual_map = self._create_contextual_map(analysis, text)
        
        # Анализируем контекстуальные связи
        analysis.contextual_relations = self._analyze_contextual_relations(analysis)
        
        return analysis
```

### 2. Модель результата контекстуального анализа

**Файл:** `backend/app/services/nlp/core/models.py` (дополнение)

```python
class ContextualElement:
    """Базовый класс для контекстуальных элементов"""
    
    def __init__(self, element_type: str, text: str, position: int, 
                 confidence: float, metadata: Dict = None):
        self.element_type = element_type  # temporal, social, intertextual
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


class ContextualAnalysis:
    """Модель результата контекстуального анализа"""
    
    def __init__(self):
        self.temporal_context: Dict[str, Any] = {}
        self.social_context: Dict[str, Any] = {}
        self.intertextual_context: Dict[str, Any] = {}
        self.integrated_period: str = ""
        self.contextual_map: Dict[str, Any] = {}
        self.contextual_relations: List[Dict[str, Any]] = []
        self.metadata: Dict[str, Any] = {}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "temporal_context": self.temporal_context,
            "social_context": self.social_context,
            "intertextual_context": self.intertextual_context,
            "integrated_period": self.integrated_period,
            "contextual_map": self.contextual_map,
            "contextual_relations": self.contextual_relations,
            "metadata": self.metadata
        }
```

### 3. Временной анализатор

**Файл:** `backend/app/services/nlp/analyzers/temporal_analyzer.py`

```python
class TemporalAnalyzer:
    """Анализатор временного контекста"""
    
    def __init__(self):
        # Временные маркеры по периодам
        self.temporal_markers = {
            'dates': {
                'patterns': [
                    r'\b(\d{1,2})\s+(января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря)\s+(\d{4})\b',
                    r'\b(\d{4})\s+год[уа]?\b',
                    r'\bв\s+(\d{4})\s+году\b'
                ]
            },
            'historical_events': {
                'russian_history': {
                    'Отечественная война': '1812',
                    'Крымская война': '1853-1856',
                    'отмена крепостного права': '1861',
                    'русско-турецкая война': '1877-1878',
                    'революция': '1905-1917'
                }
            },
            'periods': {
                'эпоха Александра I': '1801-1825',
                'эпоха Николая I': '1825-1855',
                'эпоха Александра II': '1855-1881',
                'эпоха Александра III': '1881-1894',
                'начало XX века': '1900-1917'
            },
            'seasons_times': {
                'patterns': [
                    r'\b(весна|весной|весне)\b',
                    r'\b(лето|летом|лете)\b',
                    r'\b(осень|осенью|осени)\b',
                    r'\b(зима|зимой|зиме)\b',
                    r'\b(утром|утро|утра)\b',
                    r'\b(днем|день|дня)\b',
                    r'\b(вечером|вечер|вечера)\b',
                    r'\b(ночью|ночь|ночи)\b'
                ]
            }
        }
    
    async def analyze_temporal_context(self, text: str) -> Dict[str, Any]:
        """Анализ временного контекста"""
        
        temporal_context = {
            'temporal_markers': [],
            'historical_events': [],
            'estimated_period': '',
            'chronology': [],
            'time_references': []
        }
        
        # 1. Поиск дат
        dates = self._find_dates(text)
        temporal_context['temporal_markers'].extend(dates)
        
        # 2. Поиск исторических событий
        historical_events = self._find_historical_events(text)
        temporal_context['historical_events'].extend(historical_events)
        
        # 3. Поиск временных периодов
        periods = self._find_periods(text)
        temporal_context['temporal_markers'].extend(periods)
        
        # 4. Поиск времен года и времени суток
        time_references = self._find_time_references(text)
        temporal_context['time_references'].extend(time_references)
        
        # 5. Определение общего исторического периода
        temporal_context['estimated_period'] = self._estimate_historical_period(
            dates, historical_events, periods
        )
        
        # 6. Построение хронологии
        temporal_context['chronology'] = self._build_chronology(
            temporal_context['temporal_markers'], text
        )
        
        return temporal_context
    
    def _find_dates(self, text: str) -> List[ContextualElement]:
        """Поиск дат в тексте"""
        
        dates = []
        
        for pattern in self.temporal_markers['dates']['patterns']:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            
            for match in matches:
                date_element = ContextualElement(
                    element_type='date',
                    text=match.group(0),
                    position=match.start(),
                    confidence=0.95,
                    metadata={
                        'date_components': match.groups(),
                        'context': self._extract_context(text, match.start(), match.end())
                    }
                )
                dates.append(date_element)
        
        return dates
    
    def _find_historical_events(self, text: str) -> List[ContextualElement]:
        """Поиск исторических событий"""
        
        events = []
        text_lower = text.lower()
        
        for event, period in self.temporal_markers['historical_events']['russian_history'].items():
            if event.lower() in text_lower:
                # Находим позицию события
                for match in re.finditer(re.escape(event.lower()), text_lower):
                    event_element = ContextualElement(
                        element_type='historical_event',
                        text=event,
                        position=match.start(),
                        confidence=0.9,
                        metadata={
                            'period': period,
                            'event_type': 'russian_history',
                            'context': self._extract_context(text, match.start(), match.end())
                        }
                    )
                    events.append(event_element)
        
        return events
    
    def _find_periods(self, text: str) -> List[ContextualElement]:
        """Поиск временных периодов"""
        
        periods = []
        text_lower = text.lower()
        
        for period_name, period_dates in self.temporal_markers['periods'].items():
            if period_name.lower() in text_lower:
                for match in re.finditer(re.escape(period_name.lower()), text_lower):
                    period_element = ContextualElement(
                        element_type='historical_period',
                        text=period_name,
                        position=match.start(),
                        confidence=0.85,
                        metadata={
                            'period_dates': period_dates,
                            'context': self._extract_context(text, match.start(), match.end())
                        }
                    )
                    periods.append(period_element)
        
        return periods
    
    def _find_time_references(self, text: str) -> List[ContextualElement]:
        """Поиск ссылок на время года и время суток"""
        
        time_refs = []
        
        for pattern in self.temporal_markers['seasons_times']['patterns']:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            
            for match in matches:
                time_ref = ContextualElement(
                    element_type='time_reference',
                    text=match.group(0),
                    position=match.start(),
                    confidence=0.8,
                    metadata={
                        'time_type': self._classify_time_reference(match.group(0)),
                        'context': self._extract_context(text, match.start(), match.end())
                    }
                )
                time_refs.append(time_ref)
        
        return time_refs
    
    def _classify_time_reference(self, time_ref: str) -> str:
        """Классификация временной ссылки"""
        
        time_ref_lower = time_ref.lower()
        
        if any(season in time_ref_lower for season in ['весна', 'лето', 'осень', 'зима']):
            return 'season'
        elif any(time in time_ref_lower for time in ['утро', 'день', 'вечер', 'ночь']):
            return 'time_of_day'
        else:
            return 'general_time'
    
    def _estimate_historical_period(self, dates: List[ContextualElement], 
                                  events: List[ContextualElement], 
                                  periods: List[ContextualElement]) -> str:
        """Определение общего исторического периода"""
        
        # Анализируем найденные даты
        if dates:
            years = []
            for date in dates:
                # Извлекаем год из даты
                date_text = date.text
                year_match = re.search(r'\b(\d{4})\b', date_text)
                if year_match:
                    years.append(int(year_match.group(1)))
            
            if years:
                avg_year = sum(years) / len(years)
                return self._classify_period_by_year(avg_year)
        
        # Анализируем исторические события
        if events:
            event_periods = [event.metadata.get('period', '') for event in events]
            if event_periods:
                return event_periods[0]  # Берем первый найденный период
        
        # Анализируем упоминания периодов
        if periods:
            return periods[0].metadata.get('period_dates', 'unknown')
        
        return 'unknown'
    
    def _classify_period_by_year(self, year: float) -> str:
        """Классификация периода по году"""
        
        if 1800 <= year <= 1825:
            return 'early_19th_century'
        elif 1825 <= year <= 1855:
            return 'mid_19th_century'
        elif 1855 <= year <= 1881:
            return 'reform_era'
        elif 1881 <= year <= 1900:
            return 'late_19th_century'
        elif 1900 <= year <= 1917:
            return 'early_20th_century'
        else:
            return 'unknown'
    
    def _build_chronology(self, temporal_markers: List[ContextualElement], text: str) -> List[Dict[str, Any]]:
        """Построение хронологии событий"""
        
        # Сортируем маркеры по позиции в тексте
        sorted_markers = sorted(temporal_markers, key=lambda x: x.position)
        
        chronology = []
        for i, marker in enumerate(sorted_markers):
            chronology_item = {
                'sequence_number': i + 1,
                'temporal_marker': marker.to_dict(),
                'text_position': marker.position,
                'relative_time': 'unknown'  # Можно развить логику определения относительного времени
            }
            chronology.append(chronology_item)
        
        return chronology
    
    def _extract_context(self, text: str, start: int, end: int, window: int = 100) -> str:
        """Извлечение контекста"""
        
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        
        return text[context_start:context_end].strip()
```

### 4. Социальный анализатор

**Файл:** `backend/app/services/nlp/analyzers/social_analyzer.py`

```python
class SocialAnalyzer:
    """Анализатор социального контекста"""
    
    def __init__(self):
        # Социальные индикаторы
        self.social_indicators = {
            'titles_ranks': {
                'nobility': ['граф', 'князь', 'барон', 'дворянин', 'помещик'],
                'military': ['генерал', 'полковник', 'капитан', 'поручик', 'прапорщик'],
                'civil': ['статский советник', 'коллежский асессор', 'титулярный советник'],
                'clergy': ['архиепископ', 'епископ', 'протоиерей', 'священник', 'дьякон'],
                'merchant': ['купец', 'торговец', 'промышленник']
            },
            'social_classes': {
                'upper': ['аристократия', 'дворянство', 'высший свет'],
                'middle': ['мещанство', 'купечество', 'чиновничество'],
                'lower': ['крестьянство', 'рабочие', 'прислуга']
            },
            'institutions': {
                'family': ['семья', 'род', 'династия', 'родственники'],
                'church': ['церковь', 'храм', 'монастырь', 'приход'],
                'state': ['государство', 'империя', 'правительство', 'министерство'],
                'education': ['университет', 'гимназия', 'училище', 'академия']
            },
            'relationships': {
                'hierarchy': ['господин', 'слуга', 'начальник', 'подчиненный'],
                'family': ['отец', 'мать', 'сын', 'дочь', 'брат', 'сестра'],
                'social': ['друг', 'знакомый', 'сосед', 'товарищ']
            }
        }
    
    async def analyze_social_context(self, text: str, characters: List[Character]) -> Dict[str, Any]:
        """Анализ социального контекста"""
        
        social_context = {
            'social_indicators': [],
            'class_structure': {},
            'institutions': [],
            'hierarchical_relations': [],
            'social_dynamics': {}
        }
        
        # 1. Поиск титулов и званий
        titles = self._find_titles_and_ranks(text)
        social_context['social_indicators'].extend(titles)
        
        # 2. Анализ классовой структуры
        class_structure = self._analyze_class_structure(text, characters)
        social_context['class_structure'] = class_structure
        
        # 3. Поиск социальных институтов
        institutions = self._find_social_institutions(text)
        social_context['institutions'].extend(institutions)
        
        # 4. Анализ иерархических отношений
        hierarchical_relations = self._analyze_hierarchical_relations(text, characters)
        social_context['hierarchical_relations'].extend(hierarchical_relations)
        
        # 5. Анализ социальной динамики
        social_dynamics = self._analyze_social_dynamics(social_context)
        social_context['social_dynamics'] = social_dynamics
        
        return social_context
    
    def _find_titles_and_ranks(self, text: str) -> List[ContextualElement]:
        """Поиск титулов и званий"""
        
        titles = []
        text_lower = text.lower()
        
        for category, title_list in self.social_indicators['titles_ranks'].items():
            for title in title_list:
                for match in re.finditer(r'\b' + re.escape(title) + r'\b', text_lower):
                    title_element = ContextualElement(
                        element_type='social_title',
                        text=title,
                        position=match.start(),
                        confidence=0.9,
                        metadata={
                            'category': category,
                            'social_level': self._determine_social_level(category),
                            'context': self._extract_context(text, match.start(), match.end())
                        }
                    )
                    titles.append(title_element)
        
        return titles
    
    def _analyze_class_structure(self, text: str, characters: List[Character]) -> Dict[str, Any]:
        """Анализ классовой структуры"""
        
        class_structure = {
            'upper_class': [],
            'middle_class': [],
            'lower_class': [],
            'class_interactions': []
        }
        
        text_lower = text.lower()
        
        for class_level, class_terms in self.social_indicators['social_classes'].items():
            for term in class_terms:
                if term in text_lower:
                    class_structure[f'{class_level}_class'].append({
                        'term': term,
                        'mentions': text_lower.count(term),
                        'context': self._find_term_contexts(text, term)
                    })
        
        return class_structure
    
    def _find_social_institutions(self, text: str) -> List[ContextualElement]:
        """Поиск социальных институтов"""
        
        institutions = []
        text_lower = text.lower()
        
        for institution_type, institution_list in self.social_indicators['institutions'].items():
            for institution in institution_list:
                for match in re.finditer(r'\b' + re.escape(institution) + r'\b', text_lower):
                    institution_element = ContextualElement(
                        element_type='social_institution',
                        text=institution,
                        position=match.start(),
                        confidence=0.85,
                        metadata={
                            'institution_type': institution_type,
                            'social_function': self._determine_social_function(institution_type),
                            'context': self._extract_context(text, match.start(), match.end())
                        }
                    )
                    institutions.append(institution_element)
        
        return institutions
    
    def _analyze_hierarchical_relations(self, text: str, characters: List[Character]) -> List[Dict[str, Any]]:
        """Анализ иерархических отношений"""
        
        relations = []
        text_lower = text.lower()
        
        hierarchy_terms = self.social_indicators['relationships']['hierarchy']
        
        for term in hierarchy_terms:
            contexts = self._find_term_contexts(text, term)
            for context in contexts:
                # Пытаемся найти персонажей в контексте
                involved_characters = self._find_characters_in_context(context, characters)
                
                if involved_characters:
                    relation = {
                        'relation_type': term,
                        'characters': involved_characters,
                        'context': context,
                        'hierarchy_level': self._determine_hierarchy_level(term)
                    }
                    relations.append(relation)
        
        return relations
    
    def _analyze_social_dynamics(self, social_context: Dict[str, Any]) -> Dict[str, Any]:
        """Анализ социальной динамики"""
        
        dynamics = {
            'social_mobility': 'unknown',
            'class_conflicts': [],
            'institutional_influence': {},
            'social_tensions': []
        }
        
        # Анализ социальной мобильности
        titles = social_context.get('social_indicators', [])
        if len(set(t.metadata.get('category') for t in titles)) > 2:
            dynamics['social_mobility'] = 'high'
        else:
            dynamics['social_mobility'] = 'low'
        
        # Анализ влияния институтов
        institutions = social_context.get('institutions', [])
        for institution in institutions:
            inst_type = institution.metadata.get('institution_type')
            if inst_type not in dynamics['institutional_influence']:
                dynamics['institutional_influence'][inst_type] = 0
            dynamics['institutional_influence'][inst_type] += 1
        
        return dynamics
    
    def _determine_social_level(self, category: str) -> str:
        """Определение социального уровня по категории"""
        
        level_map = {
            'nobility': 'high',
            'military': 'medium-high',
            'civil': 'medium',
            'clergy': 'medium',
            'merchant': 'medium-low'
        }
        
        return level_map.get(category, 'unknown')
    
    def _determine_social_function(self, institution_type: str) -> str:
        """Определение социальной функции института"""
        
        function_map = {
            'family': 'social_reproduction',
            'church': 'spiritual_guidance',
            'state': 'governance',
            'education': 'knowledge_transmission'
        }
        
        return function_map.get(institution_type, 'unknown')
    
    def _determine_hierarchy_level(self, relation_term: str) -> str:
        """Определение уровня иерархии"""
        
        if relation_term in ['господин', 'начальник']:
            return 'superior'
        elif relation_term in ['слуга', 'подчиненный']:
            return 'subordinate'
        else:
            return 'equal'
    
    def _find_term_contexts(self, text: str, term: str) -> List[str]:
        """Поиск контекстов использования термина"""
        
        contexts = []
        term_lower = term.lower()
        
        for match in re.finditer(r'\b' + re.escape(term_lower) + r'\b', text.lower()):
            context = self._extract_context(text, match.start(), match.end())
            contexts.append(context)
        
        return contexts
    
    def _find_characters_in_context(self, context: str, characters: List[Character]) -> List[str]:
        """Поиск персонажей в контексте"""
        
        found_characters = []
        context_lower = context.lower()
        
        for character in characters:
            if character.name.lower() in context_lower:
                found_characters.append(character.name)
        
        return found_characters
    
    def _extract_context(self, text: str, start: int, end: int, window: int = 100) -> str:
        """Извлечение контекста"""
        
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        
        return text[context_start:context_end].strip()
```

### 5. Интертекстуальный анализатор

**Файл:** `backend/app/services/nlp/analyzers/intertextual_analyzer.py`

```python
class IntertextualAnalyzer:
    """Анализатор интертекстуальных связей"""
    
    def __init__(self):
        # Словарь известных авторов и произведений
        self.literary_references = {
            '

russian_classics': {
                'Пушкин': ['Евгений Онегин', 'Капитанская дочка', 'Пиковая дама'],
                'Лермонтов': ['Герой нашего времени', 'Демон', 'Мцыри'],
                'Гоголь': ['Мертвые души', 'Ревизор', 'Шинель'],
                'Толстой': ['Война и мир', 'Анна Каренина', 'Воскресение'],
                'Достоевский': ['Преступление и наказание', 'Братья Карамазовы', 'Идиот']
            },
            'world_classics': {
                'Шекспир': ['Гамлет', 'Король Лир', 'Отелло'],
                'Данте': ['Божественная комедия'],
                'Гете': ['Фауст'],
                'Байрон': ['Чайльд Гарольд']
            },
            'mythology': {
                'греческая': ['Одиссея', 'Илиада', 'Орестея'],
                'римская': ['Энеида'],
                'библейская': ['Библия', 'Евангелие', 'Псалтирь']
            }
        }
        
        # Культурные отсылки
        self.cultural_references = {
            'traditions': ['масленица', 'святки', 'пасха', 'рождество', 'крещение'],
            'customs': ['именины', 'свадьба', 'похороны', 'крестины'],
            'folklore': ['сказка', 'былина', 'песня', 'пословица', 'поговорка']
        }
        
        # Языковые заимствования
        self.linguistic_borrowings = {
            'french': ['мадам', 'месье', 'бонжур', 'мерси', 'пардон'],
            'german': ['герр', 'фрау', 'данке', 'битте'],
            'english': ['мистер', 'леди', 'джентльмен'],
            'latin': ['per aspera ad astra', 'veni vidi vici', 'carpe diem']
        }
    
    async def analyze_intertextual_context(self, text: str) -> Dict[str, Any]:
        """Анализ интертекстуального контекста"""
        
        intertextual_context = {
            'references': [],
            'cultural_allusions': [],
            'linguistic_borrowings': [],
            'quotations': [],
            'literary_influences': []
        }
        
        # 1. Поиск литературных ссылок
        literary_refs = self._find_literary_references(text)
        intertextual_context['references'].extend(literary_refs)
        
        # 2. Поиск культурных отсылок
        cultural_allusions = self._find_cultural_allusions(text)
        intertextual_context['cultural_allusions'].extend(cultural_allusions)
        
        # 3. Поиск языковых заимствований
        borrowings = self._find_linguistic_borrowings(text)
        intertextual_context['linguistic_borrowings'].extend(borrowings)
        
        # 4. Поиск прямых цитат
        quotations = self._find_quotations(text)
        intertextual_context['quotations'].extend(quotations)
        
        # 5. Анализ литературных влияний
        influences = self._analyze_literary_influences(intertextual_context)
        intertextual_context['literary_influences'] = influences
        
        return intertextual_context
    
    def _find_literary_references(self, text: str) -> List[ContextualElement]:
        """Поиск литературных ссылок"""
        
        references = []
        text_lower = text.lower()
        
        for category, authors_works in self.literary_references.items():
            for author, works in authors_works.items():
                # Поиск упоминаний автора
                if author.lower() in text_lower:
                    for match in re.finditer(r'\b' + re.escape(author.lower()) + r'\b', text_lower):
                        ref_element = ContextualElement(
                            element_type='author_reference',
                            text=author,
                            position=match.start(),
                            confidence=0.9,
                            metadata={
                                'category': category,
                                'author': author,
                                'context': self._extract_context(text, match.start(), match.end())
                            }
                        )
                        references.append(ref_element)
                
                # Поиск упоминаний произведений
                for work in works:
                    if work.lower() in text_lower:
                        for match in re.finditer(re.escape(work.lower()), text_lower):
                            ref_element = ContextualElement(
                                element_type='work_reference',
                                text=work,
                                position=match.start(),
                                confidence=0.95,
                                metadata={
                                    'category': category,
                                    'author': author,
                                    'work': work,
                                    'context': self._extract_context(text, match.start(), match.end())
                                }
                            )
                            references.append(ref_element)
        
        return references
    
    def _find_cultural_allusions(self, text: str) -> List[ContextualElement]:
        """Поиск культурных отсылок"""
        
        allusions = []
        text_lower = text.lower()
        
        for category, items in self.cultural_references.items():
            for item in items:
                if item.lower() in text_lower:
                    for match in re.finditer(r'\b' + re.escape(item.lower()) + r'\b', text_lower):
                        allusion_element = ContextualElement(
                            element_type='cultural_allusion',
                            text=item,
                            position=match.start(),
                            confidence=0.85,
                            metadata={
                                'category': category,
                                'cultural_significance': self._determine_cultural_significance(category),
                                'context': self._extract_context(text, match.start(), match.end())
                            }
                        )
                        allusions.append(allusion_element)
        
        return allusions
    
    def _find_linguistic_borrowings(self, text: str) -> List[ContextualElement]:
        """Поиск языковых заимствований"""
        
        borrowings = []
        
        for language, words in self.linguistic_borrowings.items():
            for word in words:
                # Ищем как точные совпадения, так и в составе фраз
                pattern = r'\b' + re.escape(word.lower()) + r'\b'
                matches = re.finditer(pattern, text.lower())
                
                for match in matches:
                    borrowing_element = ContextualElement(
                        element_type='linguistic_borrowing',
                        text=word,
                        position=match.start(),
                        confidence=0.9,
                        metadata={
                            'source_language': language,
                            'borrowing_type': self._classify_borrowing_type(word, language),
                            'context': self._extract_context(text, match.start(), match.end())
                        }
                    )
                    borrowings.append(borrowing_element)
        
        return borrowings
    
    def _find_quotations(self, text: str) -> List[ContextualElement]:
        """Поиск прямых цитат"""
        
        quotations = []
        
        # Паттерны для поиска цитат
        quote_patterns = [
            r'"([^"]+)"',  # Двойные кавычки
            r'«([^»]+)»',  # Французские кавычки
            r'как\s+сказал\s+([^,]+),?\s*[«"]([^»"]+)[»"]',  # "как сказал X, ..."
            r'по\s+словам\s+([^,]+),?\s*[«"]([^»"]+)[»"]'   # "по словам X, ..."
        ]
        
        for pattern in quote_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            
            for match in matches:
                quote_text = match.group(1) if len(match.groups()) == 1 else match.group(2)
                
                quotation_element = ContextualElement(
                    element_type='quotation',
                    text=quote_text,
                    position=match.start(),
                    confidence=0.8,
                    metadata={
                        'quote_type': self._classify_quote_type(match.group(0)),
                        'attributed_to': match.group(1) if len(match.groups()) > 1 else 'unknown',
                        'context': self._extract_context(text, match.start(), match.end())
                    }
                )
                quotations.append(quotation_element)
        
        return quotations
    
    def _analyze_literary_influences(self, intertextual_context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Анализ литературных влияний"""
        
        influences = []
        
        # Анализируем частоту упоминаний авторов
        author_mentions = {}
        for ref in intertextual_context['references']:
            if ref.element_type == 'author_reference':
                author = ref.metadata.get('author', '')
                if author not in author_mentions:
                    author_mentions[author] = 0
                author_mentions[author] += 1
        
        # Определяем основные влияния
        for author, count in author_mentions.items():
            if count >= 2:  # Если автор упоминается 2 или более раз
                influence = {
                    'author': author,
                    'influence_strength': 'strong' if count >= 3 else 'moderate',
                    'mention_count': count,
                    'influence_type': self._determine_influence_type(author)
                }
                influences.append(influence)
        
        return influences
    
    def _determine_cultural_significance(self, category: str) -> str:
        """Определение культурной значимости"""
        
        significance_map = {
            'traditions': 'religious_cultural',
            'customs': 'social_cultural',
            'folklore': 'mythological_cultural'
        }
        
        return significance_map.get(category, 'general_cultural')
    
    def _classify_borrowing_type(self, word: str, language: str) -> str:
        """Классификация типа заимствования"""
        
        # Простая классификация по языку источника
        type_map = {
            'french': 'gallicism',
            'german': 'germanism',
            'english': 'anglicism',
            'latin': 'latinism'
        }
        
        return type_map.get(language, 'foreign_borrowing')
    
    def _classify_quote_type(self, quote_context: str) -> str:
        """Классификация типа цитаты"""
        
        if 'как сказал' in quote_context.lower():
            return 'attributed_quote'
        elif 'по словам' in quote_context.lower():
            return 'reported_speech'
        else:
            return 'direct_quote'
    
    def _determine_influence_type(self, author: str) -> str:
        """Определение типа литературного влияния"""
        
        # Простая классификация по автору
        influence_types = {
            'Пушкин': 'romantic_realism',
            'Лермонтов': 'romantic_pessimism',
            'Гоголь': 'critical_realism',
            'Толстой': 'psychological_realism',
            'Достоевский': 'philosophical_realism',
            'Шекспир': 'dramatic_psychology'
        }
        
        return influence_types.get(author, 'general_literary')
    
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
        
        # Новый контекстуальный анализатор
        self.contextual_analyzer = ContextualAnalyzer(logger=self.logger, file_manager=self.file_manager)
    
    async def process(self, text: str, session_id: str) -> NLPResult:
        """Расширенная обработка с контекстуальным анализом"""
        
        # Существующая обработка...
        
        # Контекстуальный анализ
        if self.contextual_analyzer:
            self.logger.info("Запуск контекстуального анализа...")
            contextual_analysis, contextual_stats = await self.contextual_analyzer.analyze(text, result.characters)
            result.contextual_analysis = contextual_analysis
            
            self.logger.info(f"Контекстуальный анализ завершен: период {contextual_stats['historical_period']}")
        
        return result
```

## Структура файлов

```
backend/app/services/nlp/analyzers/
├── contextual_analyzer.py        # Новый - основной анализатор
├── temporal_analyzer.py          # Новый
├── social_analyzer.py            # Новый
├── intertextual_analyzer.py      # Новый
├── semantic_analyzer.py          # Из итерации 3
├── speech_analyzer.py            # Существующий
├── structure_analyzer.py         # Существующий
├── behavior_analyzer.py          # Существующий
└── emotion_analyzer.py           # Существующий
```

## Тестирование

### Модульные тесты

**Файл:** `backend/tests/test_contextual_analysis.py`

```python
class TestContextualAnalysis:
    
    def test_temporal_markers_detection(self):
        """Тест обнаружения временных маркеров"""
        
    def test_historical_period_estimation(self):
        """Тест определения исторического периода"""
        
    def test_social_hierarchy_analysis(self):
        """Тест анализа социальной иерархии"""
        
    def test_intertextual_references_detection(self):
        """Тест обнаружения интертекстуальных ссылок"""
        
    def test_cultural_allusions_analysis(self):
        """Тест анализа культурных отсылок"""
        
    def test_linguistic_borrowings_detection(self):
        """Тест обнаружения языковых заимствований"""
```

### Интеграционные тесты

**Файл:** `backend/tests/test_contextual_integration.py`

```python
class TestContextualIntegration:
    
    async def test_full_contextual_analysis_19th_century(self):
        """Тест полного контекстуального анализа произведения XIX века"""
        
    async def test_social_context_accuracy(self):
        """Тест точности определения социального контекста"""
        
    async def test_temporal_chronology_building(self):
        """Тест построения временной хронологии"""
```

## Метрики успеха

### Количественные метрики:
- **Точность определения исторического периода:** ≥85%
- **Полнота извлечения временных маркеров:** ≥80%
- **Точность классификации социальных ролей:** ≥80%
- **Покрытие интертекстуальных ссылок:** ≥75% для известных произведений
- **Производительность:** ≤2 сек на 1000 слов

### Качественные метрики:
- Корректная интеграция различных контекстов
- Точная хронология событий
- Правильная классификация социальных отношений
- Качественное определение культурных влияний

## Зависимости

### Библиотеки:
- Существующие зависимости NLP v3 (KeyBERT, Natasha)
- Дополнительных библиотек не требуется

### Интеграция:
- Обновление [`NLPv3Pipeline`](backend/app/services/nlp/core/pipeline.py)
- Расширение [`NLPResult`](backend/app/services/nlp/core/models.py)
- Интеграция с результатами семантического анализа (Итерация 3)

## Риски и митигация

### Риски:
1. **Сложность определения исторического периода** - неточные временные маркеры
2. **Субъективность социального анализа** - различные интерпретации социальных ролей
3. **Неполнота словарей** - ограниченный набор культурных реалий

### Митигация:
1. **Множественные источники данных** для определения периода
2. **Настройка порогов уверенности** для социальных классификаций
3. **Расширяемые словари** с возможностью добавления новых элементов
4. **Fallback на общие категории** при неопределенности

## Критерии готовности

- [ ] Все контекстуальные анализаторы реализованы и протестированы
- [ ] Интеграция с NLP v3 Pipeline завершена
- [ ] Достигнуты целевые метрики точности
- [ ] Словари культурных реалий заполнены базовым набором
- [ ] Производительность соответствует требованиям
- [ ] Все тесты проходят успешно

## Примеры использования

### Анализ исторического контекста

```python
# Инициализация контекстуального анализатора
analyzer = ContextualAnalyzer(logger=logger)

# Контекстуальный анализ
contextual_analysis, stats = await analyzer.analyze(text, characters)

# Результаты
print(f"Исторический период: {stats['historical_period']}")
print(f"Временных маркеров: {stats['temporal_markers_count']}")
print(f"Социальных индикаторов: {stats['social_indicators_count']}")

# Временной контекст
temporal_context = contextual_analysis.temporal_context
for marker in temporal_context['temporal_markers']:
    print(f"- {marker.text} ({marker.element_type})")
```

### Анализ социальной структуры

```python
# Социальный контекст
social_context = contextual_analysis.social_context
class_structure = social_context['class_structure']

for class_level, members in class_structure.items():
    if members:
        print(f"{class_level}: {len(members)} упоминаний")
```

---

**Статус:** Готов к реализации  
**Ответственный:** Команда NLP  
**Следующий шаг:** Начать с реализации ContextualAnalyzer и TemporalAnalyzer
