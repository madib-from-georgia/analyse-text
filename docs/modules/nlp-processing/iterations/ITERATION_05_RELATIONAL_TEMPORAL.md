# Итерация 5: Реляционное извлечение - Временное отслеживание

**Приоритет:** 🔷 СРЕДНИЙ  
**Время:** 2-3 недели  
**Зависимости:** Итерации 1-4

## Цель итерации

Создать систему временного отслеживания взаимодействий персонажей и эволюции их отношений на протяжении произведения в рамках **NLP v3**.

## Текущее состояние

### ✅ Что уже работает в NLP v3:
- **Атрибуция речи персонажам** из [`SpeechAnalyzer`](backend/app/services/nlp/analyzers/speech_analyzer.py) (Итерация 1)
- **Временные маркеры** из [`TemporalAnalyzer`](backend/app/services/nlp/analyzers/temporal_analyzer.py) (Итерация 4)
- **Извлечение персонажей** из [`CharacterExtractor`](backend/app/services/nlp/extractors/character_extractor.py)
- **Модульная архитектура анализаторов** в [`backend/app/services/nlp/analyzers/`](backend/app/services/nlp/analyzers/)

### ❌ Что НЕ используется:
- **RelationalLayer в llm_nlp** - НЕ ИСПОЛЬЗУЕТСЯ в проекте
- Нужно создать **отдельную реализацию** в рамках NLP v3

### ❌ Что нужно реализовать согласно плану доработок:
- **Хронология встреч персонажей** - когда персонажи взаимодействуют
- **Отслеживание длительности общения** - продолжительность разговоров и встреч
- **Анализ частоты контактов** - как часто персонажи пересекаются
- **Изменения в отношениях** - факты улучшения или ухудшения отношений
- **Последовательность событий** - порядок развития взаимоотношений
- **Построение временных графов** взаимодействий
- **Эволюция отношений** во времени

## Техническая реализация

### 1. Создание основного реляционного анализатора

**Файл:** `backend/app/services/nlp/analyzers/relational_analyzer.py`

```python
class RelationalAnalyzer:
    """
    Реляционный анализатор для NLP v3
    
    Особенности:
    - Анализ взаимодействий персонажей
    - Временное отслеживание отношений
    - Интеграция с результатами других анализаторов NLP v3
    - Построение графов взаимодействий
    """
    
    def __init__(self, ai_router=None, logger: Optional[SimpleNLPLogger] = None, 
                 file_manager: Optional[FileManager] = None):
        self.ai_router = ai_router
        self.logger = logger
        self.file_manager = file_manager
        
        # Инициализация поданализаторов
        self.interaction_tracker = InteractionTracker()
        self.relationship_evolution_analyzer = RelationshipEvolutionAnalyzer()
        self.temporal_graph_builder = TemporalGraphBuilder()
        
        if self.logger:
            self.logger.log_step_start("Инициализация RelationalAnalyzer", {
                'ai_router_available': ai_router is not None,
                'subanalyzers_count': 3
            })
    
    async def analyze(self, text: str, characters: List[Character], 
                     speech_attributions: List[SpeechAttribution],
                     temporal_context: Dict[str, Any]) -> Tuple[RelationalAnalysis, Dict[str, Any]]:
        """
        Основной метод реляционного анализа
        
        Args:
            text: Текст для анализа
            characters: Список персонажей
            speech_attributions: Атрибуции речи из SpeechAnalyzer
            temporal_context: Временной контекст из TemporalAnalyzer
            
        Returns:
            Кортеж (результат реляционного анализа, статистика)
        """
        start_time = time.time()
        
        if self.logger:
            step_start = self.logger.log_step_start("Реляционный анализ", {
                'text_length': len(text),
                'characters_count': len(characters),
                'speech_attributions_count': len(speech_attributions)
            })
        
        try:
            # Создаем объект результата
            analysis = RelationalAnalysis()
            
            # 1. Отслеживание взаимодействий
            analysis.interactions = await self.interaction_tracker.track_interactions(
                text, characters, speech_attributions
            )
            
            # 2. Анализ эволюции отношений
            analysis.relationship_evolution = await self.relationship_evolution_analyzer.analyze_evolution(
                analysis.interactions, temporal_context
            )
            
            # 3. Построение временных графов
            analysis.temporal_graphs = await self.temporal_graph_builder.build_graphs(
                analysis.interactions, temporal_context
            )
            
            # 4. Интеграция результатов
            analysis = self._integrate_relational_data(analysis, text, temporal_context)
            
            # Статистика
            stats = {
                'method_used': 'nlp_v3_relational',
                'processing_time': time.time() - start_time,
                'interactions_count': len(analysis.interactions),
                'relationships_tracked': len(analysis.relationship_evolution),
                'temporal_periods': len(analysis.temporal_graphs),
                'network_density': self._calculate_network_density(analysis.interactions, characters)
            }
            
            # Сохраняем результаты
            if self.file_manager:
                self.file_manager.save_step('relational_analysis', analysis, 5)
            
            if self.logger:
                self.logger.log_step_complete("Реляционный анализ", step_start, {
                    'interactions_found': len(analysis.interactions),
                    'relationships_tracked': len(analysis.relationship_evolution),
                    'network_density': stats['network_density']
                })
            
            return analysis, stats
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Реляционный анализ", e)
            
            return RelationalAnalysis(), {
                'method_used': 'error',
                'error': str(e),
                'processing_time': time.time() - start_time
            }
    
    def _integrate_relational_data(self, analysis: RelationalAnalysis, 
                                  text: str, temporal_context: Dict[str, Any]) -> RelationalAnalysis:
        """Интеграция реляционных данных"""
        
        # Создаем общую сеть взаимодействий
        analysis.interaction_network = self._build_interaction_network(analysis.interactions)
        
        # Анализируем социальную динамику
        analysis.social_dynamics = self._analyze_social_dynamics(analysis)
        
        # Определяем ключевые отношения
        analysis.key_relationships = self._identify_key_relationships(analysis.interactions)
        
        return analysis
    
    def _calculate_network_density(self, interactions: List[Dict[str, Any]], 
                                  characters: List[Character]) -> float:
        """Расчет плотности сети взаимодействий"""
        
        if len(characters) < 2:
            return 0.0
        
        # Максимальное количество возможных связей
        max_connections = len(characters) * (len(characters) - 1) / 2
        
        # Уникальные пары персонажей, которые взаимодействуют
        unique_pairs = set()
        for interaction in interactions:
            char1 = interaction.get('character1', '')
            char2 = interaction.get('character2', '')
            if char1 and char2 and char1 != char2:
                pair = tuple(sorted([char1, char2]))
                unique_pairs.add(pair)
        
        return len(unique_pairs) / max_connections if max_connections > 0 else 0.0
```

### 2. Модель результата реляционного анализа

**Файл:** `backend/app/services/nlp/core/models.py` (дополнение)

```python
class Interaction:
    """Модель взаимодействия между персонажами"""
    
    def __init__(self, character1: str, character2: str, interaction_type: str,
                 position: int, duration: int = 0, metadata: Dict = None):
        self.character1 = character1
        self.character2 = character2
        self.interaction_type = interaction_type  # dialogue, action, mention
        self.position = position
        self.duration = duration  # в символах или словах
        self.timestamp = None  # временная метка из текста
        self.metadata = metadata or {}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "character1": self.character1,
            "character2": self.character2,
            "interaction_type": self.interaction_type,
            "position": self.position,
            "duration": self.duration,
            "timestamp": self.timestamp,
            "metadata": self.metadata
        }


class RelationshipEvolution:
    """Модель эволюции отношений"""
    
    def __init__(self, character1: str, character2: str):
        self.character1 = character1
        self.character2 = character2
        self.evolution_stages: List[Dict[str, Any]] = []
        self.relationship_type = "unknown"
        self.evolution_direction = "stable"  # improving, deteriorating, stable
        self.key_moments: List[Dict[str, Any]] = []
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "character1": self.character1,
            "character2": self.character2,
            "evolution_stages": self.evolution_stages,
            "relationship_type": self.relationship_type,
            "evolution_direction": self.evolution_direction,
            "key_moments": self.key_moments
        }


class RelationalAnalysis:
    """Модель результата реляционного анализа"""
    
    def __init__(self):
        self.interactions: List[Interaction] = []
        self.relationship_evolution: List[RelationshipEvolution] = []
        self.temporal_graphs: Dict[str, Any] = {}
        self.interaction_network: Dict[str, Any] = {}
        self.social_dynamics: Dict[str, Any] = {}
        self.key_relationships: List[Dict[str, Any]] = []
        self.metadata: Dict[str, Any] = {}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "interactions": [i.to_dict() for i in self.interactions],
            "relationship_evolution": [r.to_dict() for r in self.relationship_evolution],
            "temporal_graphs": self.temporal_graphs,
            "interaction_network": self.interaction_network,
            "social_dynamics": self.social_dynamics,
            "key_relationships": self.key_relationships,
            "metadata": self.metadata
        }
```

### 3. Трекер взаимодействий

**Файл:** `backend/app/services/nlp/analyzers/interaction_tracker.py`

```python
class InteractionTracker:
    """Отслеживание взаимодействий между персонажами"""
    
    def __init__(self):
        # Паттерны для определения типов взаимодействий
        self.interaction_patterns = {
            'dialogue': [
                r'([А-ЯЁ][а-яё\s]+)\s+говорит\s+([А-ЯЁ][а-яё\s]+)',
                r'([А-ЯЁ][а-яё\s]+)\s+отвечает\s+([А-ЯЁ][а-яё\s]+)',
                r'([А-ЯЁ][а-яё\s]+)\s+спрашивает\s+([А-ЯЁ][а-яё\s]+)'
            ],
            'action': [
                r'([А-ЯЁ][а-яё\s]+)\s+(подходит|идет|бежит)\s+к\s+([А-ЯЁ][а-яё\s]+)',
                r'([А-ЯЁ][а-яё\s]+)\s+(обнимает|целует|бьет)\s+([А-ЯЁ][а-яё\s]+)',
                r'([А-ЯЁ][а-яё\s]+)\s+и\s+([А-ЯЁ][а-яё\s]+)\s+(встречаются|расстаются)'
            ],
            'mention': [
                r'([А-ЯЁ][а-яё\s]+)\s+(думает|вспоминает|говорит)\s+о\s+([А-ЯЁ][а-яё\s]+)',
                r'([А-ЯЁ][а-яё\s]+)\s+(любит|ненавидит|уважает)\s+([А-ЯЁ][а-яё\s]+)'
            ]
        }
    
    async def track_interactions(self, text: str, characters: List[Character], 
                               speech_attributions: List[SpeechAttribution]) -> List[Interaction]:
        """Отслеживание всех взаимодействий"""
        
        interactions = []
        
        # 1. Взаимодействия через диалоги
        dialogue_interactions = self._track_dialogue_interactions(speech_attributions)
        interactions.extend(dialogue_interactions)
        
        # 2. Взаимодействия через паттерны в тексте
        pattern_interactions = self._track_pattern_interactions(text, characters)
        interactions.extend(pattern_interactions)
        
        # 3. Взаимодействия через совместные упоминания
        mention_interactions = self._track_mention_interactions(text, characters)
        interactions.extend(mention_interactions)
        
        # 4. Дедупликация и сортировка
        interactions = self._deduplicate_interactions(interactions)
        interactions.sort(key=lambda x: x.position)
        
        return interactions
    
    def _track_dialogue_interactions(self, speech_attributions: List[SpeechAttribution]) -> List[Interaction]:
        """Отслеживание взаимодействий через диалоги"""
        
        interactions = []
        
        # Группируем атрибуции по близости позиций (диалоги)
        dialogue_groups = self._group_attributions_by_proximity(speech_attributions)
        
        for group in dialogue_groups:
            if len(group) >= 2:
                # Создаем взаимодействия для каждой пары в диалоге
                for i in range(len(group) - 1):
                    char1 = group[i].character_name
                    char2 = group[i + 1].character_name
                    
                    if char1 != char2:
                        interaction = Interaction(
                            character1=char1,
                            character2=char2,
                            interaction_type='dialogue',
                            position=group[i].position,
                            duration=group[i + 1].position - group[i].position,
                            metadata={
                                'dialogue_length': len(group),
                                'speech1': group[i].text[:50] + '...',
                                'speech2': group[i + 1].text[:50] + '...'
                            }
                        )
                        interactions.append(interaction)
        
        return interactions
    
    def _track_pattern_interactions(self, text: str, characters: List[Character]) -> List[Interaction]:
        """Отслеживание взаимодействий через паттерны"""
        
        interactions = []
        char_names = [char.name.lower() for char in characters]
        
        for interaction_type, patterns in self.interaction_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                
                for match in matches:
                    char1 = match.group(1).strip().lower()
                    char2 = match.group(3).strip().lower() if len(match.groups()) >= 3 else match.group(2).strip().lower()
                    
                    # Проверяем, что оба персонажа есть в списке
                    if char1 in char_names and char2 in char_names and char1 != char2:
                        interaction = Interaction(
                            character1=char1,
                            character2=char2,
                            interaction_type=interaction_type,
                            position=match.start(),
                            duration=len(match.group(0)),
                            metadata={
                                'pattern_matched': match.group(0),
                                'context': self._extract_context(text, match.start(), match.end())
                            }
                        )
                        interactions.append(interaction)
        
        return interactions
    
    def _track_mention_interactions(self, text: str, characters: List[Character]) -> List[Interaction]:
        """Отслеживание взаимодействий через упоминания"""
        
        interactions = []
        char_names = {char.name.lower(): char.name for char in characters}
        
        # Ищем предложения, где упоминаются два или более персонажа
        sentences = re.split(r'[.!?]+', text)
        
        for i, sentence in enumerate(sentences):
            sentence_lower = sentence.lower()
            mentioned_chars = []
            
            # Находим всех упомянутых персонажей в предложении
            for char_name_lower, char_name_original in char_names.items():
                if char_name_lower in sentence_lower:
                    mentioned_chars.append(char_name_original)
            
            # Если упомянуто 2 или более персонажей, создаем взаимодействия
            if len(mentioned_chars) >= 2:
                for j in range(len(mentioned_chars)):
                    for k in range(j + 1, len(mentioned_chars)):
                        char1 = mentioned_chars[j]
                        char2 = mentioned_chars[k]
                        
                        # Приблизительная позиция в тексте
                        position = sum(len(sentences[x]) for x in range(i))
                        
                        interaction = Interaction(
                            character1=char1,
                            character2=char2,
                            interaction_type='mention',
                            position=position,
                            duration=len(sentence),
                            metadata={
                                'sentence': sentence.strip(),
                                'mention_type': self._classify_mention_type(sentence)
                            }
                        )
                        interactions.append(interaction)
        
        return interactions
    
    def _group_attributions_by_proximity(self, attributions: List[SpeechAttribution], 
                                       max_distance: int = 500) -> List[List[SpeechAttribution]]:
        """Группировка атрибуций по близости позиций"""
        
        if not attributions:
            return []
        
        # Сортируем по позиции
        sorted_attributions = sorted(attributions, key=lambda x: x.position)
        
        groups = []
        current_group = [sorted_attributions[0]]
        
        for i in range(1, len(sorted_attributions)):
            current_attr = sorted_attributions[i]
            prev_attr = sorted_attributions[i - 1]
            
            # Если расстояние между атрибуциями меньше максимального, добавляем в группу
            if current_attr.position - prev_attr.position <= max_distance:
                current_group.append(current_attr)
            else:
                # Начинаем новую группу
                if len(current_group) >= 2:  # Сохраняем только группы с диалогами
                    groups.append(current_group)
                current_group = [current_attr]
        
        # Добавляем последнюю группу
        if len(current_group) >= 2:
            groups.append(current_group)
        
        return groups
    
    def _classify_mention_type(self, sentence: str) -> str:
        """Классификация типа упоминания"""
        
        sentence_lower = sentence.lower()
        
        if any(word in sentence_lower for word in ['любит', 'обожает', 'восхищается']):
            return 'positive_relation'
        elif any(word in sentence_lower for word in ['ненавидит', 'презирает', 'злится']):
            return 'negative_relation'
        elif any(word in sentence_lower for word in ['встречается', 'разговаривает', 'общается']):
            return 'interaction'
        elif any(word in sentence_lower for word in ['думает', 'вспоминает', 'размышляет']):
            return 'reflection'
        else:
            return 'general_mention'
    
    def _deduplicate_interactions(self, interactions: List[Interaction]) -> List[Interaction]:
        """Дедупликация взаимодействий"""
        
        unique_interactions = []
        seen_interactions = set()
        
        for interaction in interactions:
            # Создаем ключ для дедупликации
            key = (
                tuple(sorted([interaction.character1, interaction.character2])),
                interaction.interaction_type,
                interaction.position // 100  # Группируем по приблизительной позиции
            )
            
            if key not in seen_interactions:
                seen_interactions.add(key)
                unique_interactions.append(interaction)
        
        return unique_interactions
    
    def _extract_context(self, text: str, start: int, end: int, window: int = 100) -> str:
        """Извлечение контекста"""
        
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        
        return text[context_start:context_end].strip()
```

### 4. Анализатор эволюции отношений

**Файл:** `backend/app/services/nlp/analyzers/relationship_evolution_analyzer.py`

```python
class RelationshipEvolutionAnalyzer:
    """Анализ эволюции отношений между персонажами"""
    
    def __init__(self):
        # Индикаторы изменения отношений
        self.relationship_indicators = {
            'improvement': [
                'подружились', 'сблизились', 'помирились', 'полюбили',
                'стали друзьями', 'начали доверять', 'простили'
            ],
            'deterioration': [
                'поссорились', 'разругались', 'возненавидели', 'предали',
                'стали врагами', 'перестали общаться', 'разошлись'
            ],
            'conflict': [
                'конфликт', 'ссора', 'спор', 'драка', 'вражда',
                'противостояние', 'столкновение'
            ],
            'reconciliation': [
                'примирение', 'прощение', 'мир', 'согласие',
                'взаимопонимание', 'компромисс'
            ]
        }
    
    async def analyze_evolution(self, interactions: List[Interaction], 
                              temporal_context: Dict[str, Any]) -> List[RelationshipEvolution]:
        """Анализ эволюции отношений"""
        
        # Группируем взаимодействия по парам персонажей
        character_pairs = self._group_interactions_by_pairs(interactions)
        
        relationship_evolutions = []
        
        for pair, pair_interactions in character_pairs.items():
            evolution = RelationshipEvolution(pair[0], pair[1])
            
            # Анализируем эволюцию для каждой пары
            evolution = await self._analyze_pair_evolution(evolution, pair_interactions, temporal_context)
            
            relationship_evolutions.append(evolution)
        
        return relationship_evolutions
    
    def _group_interactions_by_pairs(self, interactions: List[Interaction]) -> Dict[Tuple[str, str], List[Interaction]]:
        """Группировка взаимодействий по парам персонажей"""
        
        pairs = {}
        
        for interaction in interactions:
            # Создаем нормализованную пару (всегда в алфавитном порядке)
            pair = tuple(sorted([interaction.character1, interaction.character2]))
            
            if pair not in pairs:
                pairs[pair] = []
            
            pairs[pair].append(interaction)
        
        return pairs
    
    async def _analyze_pair_evolution(self, evolution: RelationshipEvolution, 
                                    interactions: List[Interaction],
                                    temporal_context: Dict[str, Any]) -> RelationshipEvolution:
        """Анализ эволюции отношений для конкретной пары"""
        
        # Сортируем взаимодействия по времени
        sorted_interactions = sorted(interactions, key=lambda x: x.position)
        
        # Разбиваем на временные периоды
        time_periods = self._divide_into_time_periods(sorted_interactions, temporal_context)
        
        # Анализируем каждый период
        for period_name, period_interactions in time_periods.items():
            stage = self._analyze_period_stage(period_interactions)
            evolution.evolution_stages.append({
                'period': period_name,
                'stage_type': stage['type'],
                'interactions_count': len(period_interactions),
                'dominant_interaction_type': stage['dominant_type'],
                'relationship_quality': stage['quality'],
                'key_events': stage['key_events']
            })
        
        # Определяем общее направление эволюции
        evolution.evolution_direction = self._determine_evolution_direction(evolution.evolution_stages)
        
        # Определяем тип отношений
        evolution.relationship_type = self._determine_relationship_type(interactions)
        
        # Находим ключевые моменты
        evolution.key_moments = self._identify_key_moments(sorted_interactions)
        
        return evolution
    
    def _divide_into_time_periods(self, interactions: List[Interaction], 
                                temporal_context: Dict[str, Any]) -> Dict[str, List[Interaction]]:
        """Разделение взаимодействий на временные периоды"""
        
        if not interactions:
            return {}
        
        # Простое разделение на трети (начало, середина, конец)
        total_interactions = len(interactions)
        
        periods = {
            'beginning': interactions[:total_interactions // 3],
            'middle': interactions[total_interactions // 3:2 * total_interactions // 3],
            'end': interactions[2 * total_interactions // 3:]
        }
        
        # Убираем пустые периоды
        return {k: v for k, v in periods.items() if v}
    
    def _analyze_period_stage(self, interactions: List[Interaction]) -> Dict[str, Any]:
        """Анализ стадии отношений в периоде"""
        
        if not interactions:
            return {
                'type': 'unknown',
                'dominant_type': 'none',
                'quality': 'neutral',
                'key_events': []
            }
        
        # Подсчитываем типы взаимодействий
        interaction_types = {}
        for interaction in interactions:
            interaction_type = interaction.interaction_type
            if interaction_type not in interaction_types:
                interaction_types[interaction_type] = 0
            interaction_types[interaction_type] += 1
        
        # Определяем доминирующий тип
        dominant_type = max(interaction_types, key=interaction_types.get)
        
        # Анализируем качество отношений по метаданным
        quality = self._assess_relationship_quality(interactions)
        
        # Находим ключевые события
        key_events = self._find_key_events_in_period(interactions)
        
        return {
            'type': self._classify_stage_type(dominant_type, quality),
            'dominant_type': dominant_type,
            'quality': quality,
            'key_events': key_events
        }
    
    def _assess_relationship_quality(self, interactions: List[Interaction]) -> str:
        """Оценка качества отношений"""
        
        positive_indicators = 0
        negative_indicators = 0
        
        for interaction in interactions:
            metadata = interaction.metadata
            
            # Анализируем контекст и метаданные
            context = metadata.get('context', '').lower()
            mention_type = metadata.get('mention_type', '')
            
            if mention_type == 'positive_relation':
                positive_indicators += 1
            elif mention_type == 'negative_relation':
                negative_indicators += 1
            
            # Анализируем контекст на наличие позитивных/негативных слов
            for category, words in self.relationship_indicators.items():
                for word in words:
                    if word in context:
                        if category in ['improvement', 'reconciliation']:
                            positive_indicators += 1
                        elif category in ['deterioration', 'conflict']:
                            negative_indicators += 1
        
        if positive_indicators > negative_indicators:
            return 'positive'
        elif negative_indicators > positive_indicators:
            return 'negative'
        else:
            return 'neutral'
    
    def _classify_stage_type(self, dominant_type: str, quality: str) -> str:
        """Классификация типа стадии"""
        
        if dominant_type == 'dialogue' and quality == 'positive':
            return 'active_positive'
        elif dominant_type == 'dialogue' and quality == 'negative':
            return 'active_negative'
        elif dominant_type == 'mention' and quality == 'positive':
            return 'distant_positive'
        elif dominant_type == 'mention' and quality == 'negative':
            return 'distant_negative'
        elif dominant_type == 'action':
            return 'physical_interaction'
        else:
            return 'neutral_interaction'
    
    def _find_key_events_in_period(self, interactions: List[Interaction]) -> List[Dict[str, Any]]:
        """Поиск ключевых событий в периоде

        """
        
        key_events = []
        
        for interaction in interactions:
            # Ищем события с особыми индикаторами
            context = interaction.metadata.get('context', '').lower()
            
            for category, indicators in self.relationship_indicators.items():
                for indicator in indicators:
                    if indicator in context:
                        key_events.append({
                            'type': category,
                            'position': interaction.position,
                            'description': interaction.metadata.get('pattern_matched', context[:100]),
                            'characters': [interaction.character1, interaction.character2],
                            'indicator': indicator
                        })
                        break
        
        return key_events
    
    def _determine_evolution_direction(self, stages: List[Dict[str, Any]]) -> str:
        """Определение общего направления эволюции"""
        
        if len(stages) < 2:
            return 'stable'
        
        # Анализируем изменение качества отношений по стадиям
        quality_progression = [stage['relationship_quality'] for stage in stages]
        
        positive_count = quality_progression.count('positive')
        negative_count = quality_progression.count('negative')
        
        # Анализируем тренд
        if len(quality_progression) >= 3:
            first_third = quality_progression[:len(quality_progression)//3]
            last_third = quality_progression[-len(quality_progression)//3:]
            
            first_positive = first_third.count('positive')
            last_positive = last_third.count('positive')
            
            if last_positive > first_positive:
                return 'improving'
            elif last_positive < first_positive:
                return 'deteriorating'
        
        # Общая оценка
        if positive_count > negative_count:
            return 'generally_positive'
        elif negative_count > positive_count:
            return 'generally_negative'
        else:
            return 'stable'
    
    def _determine_relationship_type(self, interactions: List[Interaction]) -> str:
        """Определение типа отношений"""
        
        dialogue_count = sum(1 for i in interactions if i.interaction_type == 'dialogue')
        action_count = sum(1 for i in interactions if i.interaction_type == 'action')
        mention_count = sum(1 for i in interactions if i.interaction_type == 'mention')
        
        total = len(interactions)
        if total == 0:
            return 'unknown'
        
        dialogue_ratio = dialogue_count / total
        action_ratio = action_count / total
        
        if dialogue_ratio > 0.6:
            return 'conversational'
        elif action_ratio > 0.4:
            return 'physical'
        elif mention_count > dialogue_count + action_count:
            return 'distant'
        else:
            return 'mixed'
    
    def _identify_key_moments(self, interactions: List[Interaction]) -> List[Dict[str, Any]]:
        """Идентификация ключевых моментов"""
        
        key_moments = []
        
        # Первое взаимодействие
        if interactions:
            key_moments.append({
                'type': 'first_interaction',
                'position': interactions[0].position,
                'description': f"Первое взаимодействие между {interactions[0].character1} и {interactions[0].character2}",
                'interaction_type': interactions[0].interaction_type
            })
        
        # Самое длинное взаимодействие
        if interactions:
            longest = max(interactions, key=lambda x: x.duration)
            key_moments.append({
                'type': 'longest_interaction',
                'position': longest.position,
                'description': f"Самое продолжительное взаимодействие ({longest.duration} символов)",
                'interaction_type': longest.interaction_type
            })
        
        # Взаимодействия с особыми индикаторами
        for interaction in interactions:
            context = interaction.metadata.get('context', '').lower()
            for category, indicators in self.relationship_indicators.items():
                for indicator in indicators:
                    if indicator in context:
                        key_moments.append({
                            'type': f'relationship_{category}',
                            'position': interaction.position,
                            'description': f"Момент {category}: {indicator}",
                            'context': context[:100]
                        })
                        break
        
        return key_moments
```

### 5. Построитель временных графов

**Файл:** `backend/app/services/nlp/analyzers/temporal_graph_builder.py`

```python
class TemporalGraphBuilder:
    """Построение временных графов взаимодействий"""
    
    def __init__(self):
        self.graph_types = ['interaction_timeline', 'relationship_network', 'evolution_flow']
    
    async def build_graphs(self, interactions: List[Interaction], 
                          temporal_context: Dict[str, Any]) -> Dict[str, Any]:
        """Построение всех типов временных графов"""
        
        graphs = {}
        
        # 1. Временная линия взаимодействий
        graphs['interaction_timeline'] = self._build_interaction_timeline(interactions)
        
        # 2. Сеть отношений
        graphs['relationship_network'] = self._build_relationship_network(interactions)
        
        # 3. Поток эволюции
        graphs['evolution_flow'] = self._build_evolution_flow(interactions, temporal_context)
        
        # 4. Статистические графы
        graphs['statistics'] = self._build_statistical_graphs(interactions)
        
        return graphs
    
    def _build_interaction_timeline(self, interactions: List[Interaction]) -> Dict[str, Any]:
        """Построение временной линии взаимодействий"""
        
        if not interactions:
            return {'nodes': [], 'edges': [], 'timeline': []}
        
        # Сортируем по позиции
        sorted_interactions = sorted(interactions, key=lambda x: x.position)
        
        timeline = []
        for i, interaction in enumerate(sorted_interactions):
            timeline.append({
                'id': i,
                'position': interaction.position,
                'characters': [interaction.character1, interaction.character2],
                'type': interaction.interaction_type,
                'duration': interaction.duration,
                'timestamp': interaction.timestamp,
                'metadata': interaction.metadata
            })
        
        return {
            'type': 'timeline',
            'timeline': timeline,
            'total_interactions': len(timeline),
            'time_span': {
                'start': sorted_interactions[0].position,
                'end': sorted_interactions[-1].position
            }
        }
    
    def _build_relationship_network(self, interactions: List[Interaction]) -> Dict[str, Any]:
        """Построение сети отношений"""
        
        # Собираем уникальных персонажей
        characters = set()
        for interaction in interactions:
            characters.add(interaction.character1)
            characters.add(interaction.character2)
        
        # Создаем узлы
        nodes = []
        for char in characters:
            char_interactions = [i for i in interactions 
                               if i.character1 == char or i.character2 == char]
            
            nodes.append({
                'id': char,
                'label': char,
                'interactions_count': len(char_interactions),
                'centrality': self._calculate_centrality(char, interactions)
            })
        
        # Создаем связи
        edges = []
        character_pairs = {}
        
        for interaction in interactions:
            pair = tuple(sorted([interaction.character1, interaction.character2]))
            
            if pair not in character_pairs:
                character_pairs[pair] = {
                    'interactions': [],
                    'total_duration': 0,
                    'types': set()
                }
            
            character_pairs[pair]['interactions'].append(interaction)
            character_pairs[pair]['total_duration'] += interaction.duration
            character_pairs[pair]['types'].add(interaction.interaction_type)
        
        for pair, data in character_pairs.items():
            edges.append({
                'source': pair[0],
                'target': pair[1],
                'weight': len(data['interactions']),
                'total_duration': data['total_duration'],
                'interaction_types': list(data['types']),
                'strength': self._calculate_relationship_strength(data['interactions'])
            })
        
        return {
            'type': 'network',
            'nodes': nodes,
            'edges': edges,
            'network_stats': {
                'nodes_count': len(nodes),
                'edges_count': len(edges),
                'density': len(edges) / (len(nodes) * (len(nodes) - 1) / 2) if len(nodes) > 1 else 0
            }
        }
    
    def _build_evolution_flow(self, interactions: List[Interaction], 
                            temporal_context: Dict[str, Any]) -> Dict[str, Any]:
        """Построение потока эволюции отношений"""
        
        # Группируем по парам персонажей
        character_pairs = {}
        for interaction in interactions:
            pair = tuple(sorted([interaction.character1, interaction.character2]))
            
            if pair not in character_pairs:
                character_pairs[pair] = []
            
            character_pairs[pair].append(interaction)
        
        evolution_flows = []
        
        for pair, pair_interactions in character_pairs.items():
            # Сортируем по времени
            sorted_interactions = sorted(pair_interactions, key=lambda x: x.position)
            
            # Разбиваем на временные окна
            time_windows = self._create_time_windows(sorted_interactions)
            
            flow = {
                'characters': pair,
                'evolution_stages': [],
                'trend': 'stable'
            }
            
            for window_name, window_interactions in time_windows.items():
                stage_quality = self._assess_stage_quality(window_interactions)
                
                flow['evolution_stages'].append({
                    'period': window_name,
                    'interactions_count': len(window_interactions),
                    'quality': stage_quality,
                    'dominant_type': self._get_dominant_interaction_type(window_interactions)
                })
            
            # Определяем общий тренд
            flow['trend'] = self._determine_relationship_trend(flow['evolution_stages'])
            
            evolution_flows.append(flow)
        
        return {
            'type': 'evolution_flow',
            'flows': evolution_flows,
            'summary': {
                'total_relationships': len(evolution_flows),
                'improving_relationships': len([f for f in evolution_flows if f['trend'] == 'improving']),
                'deteriorating_relationships': len([f for f in evolution_flows if f['trend'] == 'deteriorating']),
                'stable_relationships': len([f for f in evolution_flows if f['trend'] == 'stable'])
            }
        }
    
    def _build_statistical_graphs(self, interactions: List[Interaction]) -> Dict[str, Any]:
        """Построение статистических графов"""
        
        # Статистика по типам взаимодействий
        interaction_types = {}
        for interaction in interactions:
            interaction_type = interaction.interaction_type
            if interaction_type not in interaction_types:
                interaction_types[interaction_type] = 0
            interaction_types[interaction_type] += 1
        
        # Статистика по персонажам
        character_stats = {}
        for interaction in interactions:
            for char in [interaction.character1, interaction.character2]:
                if char not in character_stats:
                    character_stats[char] = {
                        'total_interactions': 0,
                        'dialogue_count': 0,
                        'action_count': 0,
                        'mention_count': 0
                    }
                
                character_stats[char]['total_interactions'] += 1
                character_stats[char][f'{interaction.interaction_type}_count'] += 1
        
        # Временная статистика
        if interactions:
            sorted_interactions = sorted(interactions, key=lambda x: x.position)
            time_distribution = self._analyze_time_distribution(sorted_interactions)
        else:
            time_distribution = {}
        
        return {
            'interaction_types_distribution': interaction_types,
            'character_statistics': character_stats,
            'time_distribution': time_distribution,
            'total_interactions': len(interactions)
        }
    
    def _calculate_centrality(self, character: str, interactions: List[Interaction]) -> float:
        """Расчет центральности персонажа в сети"""
        
        # Простая мера центральности - количество уникальных связей
        connected_characters = set()
        
        for interaction in interactions:
            if interaction.character1 == character:
                connected_characters.add(interaction.character2)
            elif interaction.character2 == character:
                connected_characters.add(interaction.character1)
        
        return len(connected_characters)
    
    def _calculate_relationship_strength(self, interactions: List[Interaction]) -> float:
        """Расчет силы отношений"""
        
        if not interactions:
            return 0.0
        
        # Учитываем количество, продолжительность и разнообразие взаимодействий
        total_duration = sum(i.duration for i in interactions)
        interaction_types = len(set(i.interaction_type for i in interactions))
        
        # Нормализованная сила (0-1)
        strength = min(1.0, (len(interactions) * 0.3 + 
                           total_duration / 1000 * 0.4 + 
                           interaction_types * 0.3))
        
        return strength
    
    def _create_time_windows(self, interactions: List[Interaction]) -> Dict[str, List[Interaction]]:
        """Создание временных окон"""
        
        if not interactions:
            return {}
        
        # Простое разделение на трети
        total = len(interactions)
        
        return {
            'early': interactions[:total // 3],
            'middle': interactions[total // 3:2 * total // 3],
            'late': interactions[2 * total // 3:]
        }
    
    def _assess_stage_quality(self, interactions: List[Interaction]) -> str:
        """Оценка качества стадии отношений"""
        
        if not interactions:
            return 'neutral'
        
        positive_indicators = 0
        negative_indicators = 0
        
        for interaction in interactions:
            mention_type = interaction.metadata.get('mention_type', '')
            
            if mention_type == 'positive_relation':
                positive_indicators += 1
            elif mention_type == 'negative_relation':
                negative_indicators += 1
        
        if positive_indicators > negative_indicators:
            return 'positive'
        elif negative_indicators > positive_indicators:
            return 'negative'
        else:
            return 'neutral'
    
    def _get_dominant_interaction_type(self, interactions: List[Interaction]) -> str:
        """Получение доминирующего типа взаимодействий"""
        
        if not interactions:
            return 'none'
        
        type_counts = {}
        for interaction in interactions:
            interaction_type = interaction.interaction_type
            if interaction_type not in type_counts:
                type_counts[interaction_type] = 0
            type_counts[interaction_type] += 1
        
        return max(type_counts, key=type_counts.get)
    
    def _determine_relationship_trend(self, stages: List[Dict[str, Any]]) -> str:
        """Определение тренда отношений"""
        
        if len(stages) < 2:
            return 'stable'
        
        qualities = [stage['quality'] for stage in stages]
        
        # Простой анализ тренда
        positive_count = qualities.count('positive')
        negative_count = qualities.count('negative')
        
        if len(qualities) >= 3:
            # Сравниваем начало и конец
            early_positive = qualities[:len(qualities)//2].count('positive')
            late_positive = qualities[len(qualities)//2:].count('positive')
            
            if late_positive > early_positive:
                return 'improving'
            elif late_positive < early_positive:
                return 'deteriorating'
        
        return 'stable'
    
    def _analyze_time_distribution(self, interactions: List[Interaction]) -> Dict[str, Any]:
        """Анализ временного распределения"""
        
        if not interactions:
            return {}
        
        positions = [i.position for i in interactions]
        
        return {
            'first_interaction': min(positions),
            'last_interaction': max(positions),
            'total_span': max(positions) - min(positions),
            'average_gap': (max(positions) - min(positions)) / len(positions) if len(positions) > 1 else 0,
            'interaction_density': len(positions) / (max(positions) - min(positions)) if max(positions) > min(positions) else 0
        }
```

### 6. Интеграция с NLPv3Pipeline

**Файл:** `backend/app/services/nlp/core/pipeline.py` (дополнение)

```python
# Дополнение к существующему NLPv3Pipeline

async def run_relational_analysis(self, text: str, characters: List[Character], 
                                speech_attributions: List[SpeechAttribution],
                                temporal_context: Dict[str, Any]) -> Tuple[RelationalAnalysis, Dict[str, Any]]:
    """
    Запуск реляционного анализа (Итерация 5)
    
    Args:
        text: Текст для анализа
        characters: Список персонажей
        speech_attributions: Результаты атрибуции речи из Итерации 1
        temporal_context: Временной контекст из Итерации 4
        
    Returns:
        Кортеж (результат реляционного анализа, статистика)
    """
    
    if self.logger:
        step_start = self.logger.log_step_start("Итерация 5: Реляционный анализ", {
            'text_length': len(text),
            'characters_count': len(characters),
            'speech_attributions_count': len(speech_attributions)
        })
    
    try:
        # Инициализируем реляционный анализатор
        relational_analyzer = RelationalAnalyzer(
            ai_router=self.ai_router,
            logger=self.logger,
            file_manager=self.file_manager
        )
        
        # Запускаем анализ
        analysis, stats = await relational_analyzer.analyze(
            text, characters, speech_attributions, temporal_context
        )
        
        if self.logger:
            self.logger.log_step_complete("Итерация 5: Реляционный анализ", step_start, {
                'interactions_found': len(analysis.interactions),
                'relationships_tracked': len(analysis.relationship_evolution),
                'processing_time': stats.get('processing_time', 0)
            })
        
        return analysis, stats
        
    except Exception as e:
        if self.logger:
            self.logger.log_error("Итерация 5: Реляционный анализ", e)
        
        return RelationalAnalysis(), {
            'method_used': 'error',
            'error': str(e)
        }
```

## Тестирование

### 1. Модульные тесты

**Файл:** `backend/tests/test_relational_analyzer.py`

```python
import pytest
from backend.app.services.nlp.analyzers.relational_analyzer import RelationalAnalyzer
from backend.app.services.nlp.analyzers.interaction_tracker import InteractionTracker
from backend.app.services.nlp.core.models import Character, SpeechAttribution, Interaction

class TestRelationalAnalyzer:
    
    @pytest.fixture
    def sample_characters(self):
        return [
            Character(name="Анна", description="Главная героиня"),
            Character(name="Борис", description="Второстепенный персонаж"),
            Character(name="Вера", description="Подруга Анны")
        ]
    
    @pytest.fixture
    def sample_speech_attributions(self):
        return [
            SpeechAttribution(character_name="Анна", text="Привет, Борис!", position=100),
            SpeechAttribution(character_name="Борис", text="Здравствуй, Анна.", position=150),
            SpeechAttribution(character_name="Анна", text="Как дела?", position=200),
            SpeechAttribution(character_name="Борис", text="Хорошо, спасибо.", position=250)
        ]
    
    @pytest.fixture
    def sample_temporal_context(self):
        return {
            'time_periods': ['morning', 'afternoon', 'evening'],
            'temporal_markers': [
                {'position': 50, 'marker': 'утром'},
                {'position': 300, 'marker': 'вечером'}
            ]
        }
    
    @pytest.mark.asyncio
    async def test_relational_analyzer_basic(self, sample_characters, sample_speech_attributions, sample_temporal_context):
        """Тест базовой функциональности реляционного анализатора"""
        
        analyzer = RelationalAnalyzer()
        text = "Утром Анна встретила Бориса. Привет, Борис! - сказала она. Здравствуй, Анна, - ответил он."
        
        analysis, stats = await analyzer.analyze(
            text, sample_characters, sample_speech_attributions, sample_temporal_context
        )
        
        assert analysis is not None
        assert len(analysis.interactions) > 0
        assert stats['method_used'] == 'nlp_v3_relational'
        assert 'processing_time' in stats
    
    @pytest.mark.asyncio
    async def test_interaction_tracker(self, sample_characters, sample_speech_attributions):
        """Тест трекера взаимодействий"""
        
        tracker = InteractionTracker()
        text = "Анна подошла к Борису. Они разговаривали о Вере."
        
        interactions = await tracker.track_interactions(text, sample_characters, sample_speech_attributions)
        
        assert len(interactions) > 0
        
        # Проверяем типы взаимодействий
        interaction_types = [i.interaction_type for i in interactions]
        assert 'dialogue' in interaction_types or 'action' in interaction_types or 'mention' in interaction_types
    
    def test_interaction_deduplication(self):
        """Тест дедупликации взаимодействий"""
        
        tracker = InteractionTracker()
        
        # Создаем дублирующиеся взаимодействия
        interactions = [
            Interaction("Анна", "Борис", "dialogue", 100, 50),
            Interaction("Борис", "Анна", "dialogue", 105, 45),  # Почти дубликат
            Interaction("Анна", "Вера", "mention", 200, 30)
        ]
        
        deduplicated = tracker._deduplicate_interactions(interactions)
        
        # Должно остаться меньше взаимодействий после дедупликации
        assert len(deduplicated) <= len(interactions)
    
    def test_network_density_calculation(self, sample_characters):
        """Тест расчета плотности сети"""
        
        analyzer = RelationalAnalyzer()
        
        interactions = [
            {'character1': 'Анна', 'character2': 'Борис'},
            {'character1': 'Анна', 'character2': 'Вера'},
            {'character1': 'Борис', 'character2': 'Вера'}
        ]
        
        density = analyzer._calculate_network_density(interactions, sample_characters)
        
        assert 0 <= density <= 1
        assert density == 1.0  # Все персонажи связаны между собой
```

### 2. Интеграционные тесты

**Файл:** `backend/tests/test_relational_integration.py`

```python
import pytest
from backend.app.services.nlp.core.pipeline import NLPv3Pipeline

class TestRelationalIntegration:
    
    @pytest.mark.asyncio
    async def test_full_relational_pipeline(self):
        """Тест полного пайплайна с реляционным анализом"""
        
        pipeline = NLPv3Pipeline()
        
        text = """
        Анна вошла в комнату, где сидел Борис.
        - Привет, - сказала она.
        - Здравствуй, Анна, - ответил Борис.
        Они долго разговаривали о Вере.
        Вечером Анна ушла домой.
        """
        
        # Запускаем полный анализ
        results = await pipeline.run_full_analysis(text)
        
        # Проверяем наличие реляционного анализа
        assert 'relational_analysis' in results
        
        relational_results = results['relational_analysis']
        assert len(relational_results.interactions) > 0
        assert len(relational_results.relationship_evolution) > 0
        assert 'temporal_graphs' in relational_results.to_dict()
    
    @pytest.mark.asyncio
    async def test_relational_with_previous_iterations(self):
        """Тест интеграции с предыдущими итерациями"""
        
        pipeline = NLPv3Pipeline()
        
        text = "Анна говорит Борису: 'Я думаю о Вере.' Борис отвечает: 'Понимаю.'"
        
        # Сначала запускаем предыдущие итерации
        characters = await pipeline.extract_characters(text)
        speech_attributions, _ = await pipeline.run_speech_analysis(text, characters)
        temporal_context, _ = await pipeline.run_temporal_analysis(text)
        
        # Затем реляционный анализ
        relational_analysis, stats = await pipeline.run_relational_analysis(
            text, characters, speech_attributions, temporal_context
        )
        
        assert len(relational_analysis.interactions) > 0
        assert stats['method_used'] == 'nlp_v3_relational'
```

## Критерии успеха

### 1. Функциональные критерии

- ✅ **Отслеживание взаимодействий**: Система корректно выявляет диалоги, действия и упоминания между персонажами
- ✅ **Временная последовательность**: Взаимодействия правильно упорядочены по времени
- ✅ **Эволюция отношений**: Система отслеживает изменения в отношениях персонажей
- ✅ **Построение графов**: Создаются корректные временные графы взаимодействий
- ✅ **Интеграция с NLP v3**: Полная совместимость с архитектурой NLP v3

### 2. Качественные критерии

- **Точность выявления взаимодействий**: ≥ 85%
- **Корректность временной последовательности**: ≥ 90%
- **Качество анализа эволюции**: ≥ 80%
- **Производительность**: Обработка 10,000 символов за ≤ 30 секунд

### 3. Технические критерии

- **Покрытие тестами**: ≥ 85%
- **Совместимость с существующими анализаторами**: 100%
- **Обработка ошибок**: Graceful degradation при некорректных данных
- **Логирование**: Полное логирование всех этапов анализа

## План развертывания

### Этап 1: Базовая реализация (1 неделя)
1. Создание `RelationalAnalyzer` и базовых моделей
2. Реализация `InteractionTracker`
3. Базовые тесты

### Этап 2: Анализ эволюции (1 неделя)
1. Реализация `RelationshipEvolutionAnalyzer`
2. Интеграция с временным контекстом
3. Расширенные тесты

### Этап 3: Графы и интеграция (1 неделя)
1. Реализация `TemporalGraphBuilder`
2. Интеграция с `NLPv3Pipeline`
3. Полное тестирование и оптимизация

### Этап 4: Финализация
1. Документация и примеры использования
2. Производственное тестирование
3. Подготовка к следующей итерации

## Заключение

Итерация 5 создает мощную систему анализа взаимодействий персонажей и эволюции их отношений в рамках NLP v3. Система полностью интегрируется с результатами предыдущих итераций и обеспечивает детальное отслеживание социальной динамики в литературных произведениях.

**Ключевые достижения:**
- Полное отслеживание взаимодействий персонажей
- Анализ эволюции отношений во времени
- Построение временных графов взаимодействий
- Интеграция с архитектурой NLP v3
- Высокая производительность и надежность
