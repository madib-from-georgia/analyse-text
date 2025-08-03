# Итерация 2: Структурное извлечение - Жанровое детектирование и навигация

**Приоритет:** 🔶 ВЫСОКИЙ  
**Время:** 2 недели  
**Зависимости:** Итерация 1

## Цель итерации

Расширить существующий [`StructureAnalyzer`](backend/app/services/nlp/analyzers/structure_analyzer.py) для создания полной системы навигационного картирования и детального жанрового анализа.

## Текущее состояние

### ✅ Что уже работает в StructureAnalyzer:
- **Базовое определение типа композиции** (play, novel, story)
- **Rule-based анализ структурных элементов** (акты, сцены, главы)
- **Тематическая сегментация** с 10 базовыми темами
- **LLM fallback** для сложных случаев
- **Модели данных**: `StructuralElement`, `ThematicSegment`, `StructureAnalysis`
- **Интеграция с логированием и файловым менеджером**

### ❌ Что нужно добавить согласно плану доработок:
- **Поджанровая специфика** (драма, роман, повесть, комедия, трагедия)
- **Адаптация алгоритмов под жанры** - разные подходы для разных жанров
- **Гибридная обработка** смешанных жанров
- **Навигационная карта текста** - структурная иерархия (части → главы → сцены → абзацы)
- **Точное позиционирование элементов** - координаты всех текстовых элементов
- **Определение границ сегментов** - четкое разделение структурных единиц
- **Извлечение метаданных структуры** - заголовки, нумерация, служебная информация

## Техническая реализация

### 1. Создание детального классификатора жанров и поджанров

**Файл:** `backend/app/services/nlp/analyzers/genre_classifier.py`

```python
class GenreClassifier:
    """Детальная классификация жанров и поджанров"""
    
    def __init__(self):
        self.genre_hierarchy = {
            'drama': {
                'subgenres': {
                    'tragedy': {
                        'keywords': ['трагедия', 'смерть', 'гибель', 'катастрофа', 'рок', 'судьба'],
                        'patterns': [r'погибает', r'умирает', r'трагический\s+конец'],
                        'structure_indicators': ['монологи', 'хор', 'катарсис']
                    },
                    'comedy': {
                        'keywords': ['комедия', 'смех', 'юмор', 'веселье', 'шутка', 'забава'],
                        'patterns': [r'смеется', r'шутит', r'комический'],
                        'structure_indicators': ['интрига', 'недоразумение', 'счастливый конец']
                    },
                    'drama': {
                        'keywords': ['драма', 'конфликт', 'страдание', 'борьба'],
                        'patterns': [r'конфликт', r'противостояние'],
                        'structure_indicators': ['социальные проблемы', 'психологизм']
                    },
                    'vaudeville': {
                        'keywords': ['водевиль', 'легкость', 'развлечение', 'куплеты'],
                        'patterns': [r'поет', r'танцует', r'куплеты'],
                        'structure_indicators': ['музыкальные номера', 'легкая интрига']
                    }
                }
            },
            'prose': {
                'subgenres': {
                    'novel': {
                        'keywords': ['роман', 'эпопея', 'сага'],
                        'patterns': [r'Том\s+\d+', r'Книга\s+\d+', r'Часть\s+\d+'],
                        'structure_indicators': ['множество персонажей', 'сложная фабула', 'большой объем']
                    },
                    'novella': {
                        'keywords': ['повесть', 'новелла'],
                        'patterns': [r'Глава\s+\d+'],
                        'structure_indicators': ['средний объем', 'ограниченное число персонажей']
                    },
                    'short_story': {
                        'keywords': ['рассказ', 'новелла', 'очерк'],
                        'patterns': [r'^\s*\*\s*\*\s*\*\s*$'],
                        'structure_indicators': ['один эпизод', 'малый объем', 'концентрированность']
                    },
                    'epic': {
                        'keywords': ['эпопея', 'былина', 'сказание'],
                        'patterns': [r'исторические\s+события', r'народ', r'эпоха'],
                        'structure_indicators': ['исторический размах', 'народность']
                    }
                }
            },
            'poetry': {
                'subgenres': {
                    'lyric': {
                        'keywords': ['лирика', 'чувства', 'эмоции', 'душа', 'сердце'],
                        'patterns': [r'я\s+(чувствую|люблю|страдаю)', r'моя\s+душа'],
                        'structure_indicators': ['субъективность', 'эмоциональность']
                    },
                    'epic': {
                        'keywords': ['эпос', 'повествование', 'события', 'герой'],
                        'patterns': [r'рассказывает', r'повествует', r'былое'],
                        'structure_indicators': ['объективность', 'событийность']
                    },
                    'dramatic': {
                        'keywords': ['драматическая поэзия', 'диалоги', 'монологи'],
                        'patterns': [r'говорит', r'отвечает', r'диалог'],
                        'structure_indicators': ['диалогичность', 'сценичность']
                    }
                }
            }
        }
    
    def classify_detailed_genre(self, text: str, basic_type: str) -> Dict[str, Any]:
        """Детальная классификация жанра"""
        
        if basic_type not in self.genre_hierarchy:
            return {'subgenre': 'unknown', 'confidence': 0.0}
        
        subgenres = self.genre_hierarchy[basic_type]['subgenres']
        scores = {}
        
        for subgenre, criteria in subgenres.items():
            score = self._calculate_subgenre_score(text, criteria)
            scores[subgenre] = score
        
        best_subgenre = max(scores, key=scores.get)
        confidence = scores[best_subgenre]
        
        # Анализ гибридности
        hybrid_analysis = self._analyze_hybrid_subgenres(scores)
        
        return {
            'primary_subgenre': best_subgenre,
            'confidence': confidence,
            'subgenre_scores': scores,
            'is_hybrid': hybrid_analysis['is_hybrid'],
            'hybrid_components': hybrid_analysis['components'],
            'genre_features': self._extract_genre_features(text, basic_type, best_subgenre)
        }
    
    def _calculate_subgenre_score(self, text: str, criteria: Dict[str, Any]) -> float:
        """Расчет оценки поджанра"""
        
        text_lower = text.lower()
        score = 0.0
        
        # Оценка по ключевым словам
        keyword_score = sum(1 for keyword in criteria['keywords'] if keyword in text_lower)
        score += keyword_score * 0.3
        
        # Оценка по паттернам
        pattern_score = sum(1 for pattern in criteria['patterns'] if re.search(pattern, text_lower))
        score += pattern_score * 0.4
        
        # Оценка по структурным индикаторам (упрощенно)
        indicator_score = sum(1 for indicator in criteria['structure_indicators'] if indicator in text_lower)
        score += indicator_score * 0.3
        
        return min(1.0, score / 5.0)  # Нормализация
    
    def _analyze_hybrid_subgenres(self, scores: Dict[str, float]) -> Dict[str, Any]:
        """Анализ гибридных поджанров"""
        
        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        # Если два лучших результата близки, считаем гибридным
        if len(sorted_scores) >= 2 and sorted_scores[1][1] > 0.6 and (sorted_scores[0][1] - sorted_scores[1][1]) < 0.2:
            return {
                'is_hybrid': True,
                'components': [sorted_scores[0][0], sorted_scores[1][0]]
            }
        
        return {'is_hybrid': False, 'components': []}
    
    def _extract_genre_features(self, text: str, genre: str, subgenre: str) -> Dict[str, Any]:
        """Извлечение характерных особенностей жанра"""
        
        features = {
            'text_length': len(text),
            'paragraph_count': len([p for p in text.split('\n\n') if p.strip()]),
            'dialogue_density': self._calculate_dialogue_density(text),
            'narrative_style': self._detect_narrative_style(text)
        }
        
        return features
    
    def _calculate_dialogue_density(self, text: str) -> float:
        """Расчет плотности диалогов"""
        
        lines = text.split('\n')
        dialogue_lines = sum(1 for line in lines if re.match(r'^\s*[А-ЯЁ][А-ЯЁ\s]*:', line) or line.strip().startswith('—'))
        
        return dialogue_lines / len(lines) if lines else 0.0
    
    def _detect_narrative_style(self, text: str) -> str:
        """Определение стиля повествования"""
        
        first_person_count = len(re.findall(r'\bя\b', text.lower()))
        third_person_count = len(re.findall(r'\b(он|она|они)\b', text.lower()))
        
        if first_person_count > third_person_count * 1.5:
            return 'first_person'
        elif third_person_count > first_person_count * 1.5:
            return 'third_person'
        else:
            return 'mixed'
```

### 2. Создание навигационного картографа

**Файл:** `backend/app/services/nlp/analyzers/navigation_mapper.py`

```python
class NavigationElement:
    """Элемент навигационной карты"""
    
    def __init__(self, element_type: str, title: str, level: int, 
                 start_pos: int, end_pos: int, parent_id: str = None):
        self.id = f"{element_type}_{start_pos}"
        self.element_type = element_type
        self.title = title
        self.level = level
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.parent_id = parent_id
        self.children: List[str] = []
        self.metadata: Dict[str, Any] = {}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'element_type': self.element_type,
            'title': self.title,
            'level': self.level,
            'start_pos': self.start_pos,
            'end_pos': self.end_pos,
            'parent_id': self.parent_id,
            'children': self.children,
            'metadata': self.metadata
        }


class NavigationMapper:
    """Создание навигационной карты текста"""
    
    def __init__(self):
        self.hierarchy_patterns = {
            'book': {'pattern': r'(?i)^(книга|том)\s+([IVX\d]+)', 'level': 1},
            'part': {'pattern': r'(?i)^(часть|раздел)\s+([IVX\d]+)', 'level': 2},
            'chapter': {'pattern': r'(?i)^(глава)\s+([IVX\d]+)', 'level': 3},
            'act': {'pattern': r'(?i)^(действие|акт)\s+([IVX\d]+)', 'level': 2},
            'scene': {'pattern': r'(?i)^(сцена|картина)\s+([IVX\d]+)', 'level': 3},
            'episode': {'pattern': r'(?i)^(явление|эпизод)\s+([IVX\d]+)', 'level': 4}
        }
    
    def create_navigation_map(self, text: str, genre_info: Dict[str, Any]) -> Dict[str, Any]:
        """Создание полной навигационной карты"""
        
        # Адаптируем паттерны под жанр
        adapted_patterns = self._adapt_patterns_to_genre(genre_info)
        
        # Находим все навигационные элементы
        elements = self._find_navigation_elements(text, adapted_patterns)
        
        # Строим иерархию
        hierarchy = self._build_hierarchy(elements)
        
        # Определяем точные границы сегментов
        segments = self._define_precise_boundaries(text, elements)
        
        # Создаем дерево навигации
        navigation_tree = self._build_navigation_tree(hierarchy)
        
        # Извлекаем метаданные
        metadata = self._extract_navigation_metadata(text, elements)
        
        return {
            'elements': [elem.to_dict() for elem in elements],
            'hierarchy': hierarchy,
            'segments': segments,
            'navigation_tree': navigation_tree,
            'metadata': metadata,
            'coordinates': self._create_coordinate_system(elements)
        }
    
    def _adapt_patterns_to_genre(self, genre_info: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """Адаптация паттернов под жанр"""
        
        primary_genre = genre_info.get('composition_type', 'unknown')
        
        if primary_genre == 'play':
            return {
                'act': {'pattern': r'(?i)^(действие|акт)\s+([IVX\d]+)', 'level': 1},
                'scene': {'pattern': r'(?i)^(сцена|картина)\s+([IVX\d]+)', 'level': 2},
                'episode': {'pattern': r'(?i)^(явление|эпизод)\s+([IVX\d]+)', 'level': 3}
            }
        elif primary_genre == 'novel':
            return {
                'book': {'pattern': r'(?i)^(книга|том)\s+([IVX\d]+)', 'level': 1},
                'part': {'pattern': r'(?i)^(часть|раздел)\s+([IVX\d]+)', 'level': 2},
                'chapter': {'pattern': r'(?i)^(глава)\s+([IVX\d]+)', 'level': 3}
            }
        elif primary_genre == 'story':
            return {
                'section': {'pattern': r'(?i)^\s*\*\s*\*\s*\*\s*$', 'level': 1},
                'paragraph': {'pattern': r'(?i)^\s*-{3,}\s*$', 'level': 2}
            }
        
        return self.hierarchy_patterns
    
    def _find_navigation_elements(self, text: str, patterns: Dict[str, Dict[str, Any]]) -> List[NavigationElement]:
        """Поиск навигационных элементов"""
        
        elements = []
        lines = text.split('\n')
        
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            char_position = sum(len(lines[j]) + 1 for j in range(i))  # +1 для \n
            
            for element_type, pattern_info in patterns.items():
                pattern = pattern_info['pattern']
                level = pattern_info['level']
                
                match = re.match(pattern, line_stripped)
                if match:
                    if len(match.groups()) >= 2:
                        title = f"{match.group(1)} {match.group(2)}"
                    else:
                        title = line_stripped if line_stripped else f"{element_type.title()} {len(elements) + 1}"
                    
                    element = NavigationElement(
                        element_type=element_type,
                        title=title,
                        level=level,
                        start_pos=char_position,
                        end_pos=char_position + len(line)  # Временно, уточним позже
                    )
                    
                    element.metadata = {
                        'line_number': i + 1,
                        'original_line': line,
                        'match_groups': match.groups() if match.groups() else []
                    }
                    
                    elements.append(element)
                    break
        
        return sorted(elements, key=lambda x: x.start_pos)
    
    def _build_hierarchy(self, elements: List[NavigationElement]) -> Dict[str, Any]:
        """Построение иерархии элементов"""
        
        # Сортируем по уровню и позиции
        sorted_elements = sorted(elements, key=lambda x: (x.level, x.start_pos))
        
        # Строим родительско-дочерние связи
        for i, element in enumerate(sorted_elements):
            # Ищем родителя (элемент с меньшим уровнем, идущий перед текущим)
            for j in range(i - 1, -1, -1):
                potential_parent = sorted_elements[j]
                if potential_parent.level < element.level:
                    element.parent_id = potential_parent.id
                    potential_parent.children.append(element.id)
                    break
        
        # Создаем словарь иерархии
        hierarchy = {}
        for element in elements:
            hierarchy[element.id] = {
                'element': element.to_dict(),
                'parent': element.parent_id,
                'children': element.children,
                'depth': element.level
            }
        
        return hierarchy
    
    def _define_precise_boundaries(self, text: str, elements: List[NavigationElement]) -> List[Dict[str, Any]]:
        """Определение точных границ сегментов"""
        
        segments = []
        
        for i, element in enumerate(elements):
            # Начало сегмента - сразу после заголовка элемента
            start_pos = element.end_pos
            
            # Конец сегмента - начало следующего элемента того же или более высокого уровня
            end_pos = len(text)  # По умолчанию до конца текста
            
            for j in range(i + 1, len(elements)):
                next_element = elements[j]
                if next_element.level <= element.level:
                    end_pos = next_element.start_pos
                    break
            
            # Извлекаем содержимое сегмента
            content = text[start_pos:end_pos].strip()
            
            segment = {
                'element_id': element.id,
                'element_type': element.element_type,
                'title': element.title,
                'start_pos': start_pos,
                'end_pos': end_pos,
                'content': content,
                'length': len(content),
                'word_count': len(content.split()) if content else 0,
                'paragraph_count': len([p for p in content.split('\n\n') if p.strip()]) if content else 0
            }
            
            segments.append(segment)
        
        return segments
    
    def _build_navigation_tree(self, hierarchy: Dict[str, Any]) -> Dict[str, Any]:
        """Построение дерева навигации"""
        
        # Находим корневые элементы (без родителей)
        root_elements = [elem_id for elem_id, info in hierarchy.items() if not info['parent']]
        
        def build_tree_node(element_id: str) -> Dict[str, Any]:
            info = hierarchy[element_id]
            element = info['element']
            
            node = {
                'id': element_id,
                'title': element['title'],
                'type': element['element_type'],
                'level': element['level'],
                'position': element['start_pos'],
                'children': []
            }
            
            # Рекурсивно добавляем детей
            for child_id in info['children']:
                child_node = build_tree_node(child_id)
                node['children'].append(child_node)
            
            return node
        
        # Строим дерево для каждого корневого элемента
        tree = {
            'roots': [build_tree_node(root_id) for root_id in root_elements],
            'total_elements': len(hierarchy),
            'max_depth': max(info['depth'] for info in hierarchy.values()) if hierarchy else 0
        }
        
        return tree
    
    def _extract_navigation_metadata(self, text: str, elements: List[NavigationElement]) -> Dict[str, Any]:
        """Извлечение метаданных навигации"""
        
        return {
            'total_elements': len(elements),
            'element_types': list(set(elem.element_type for elem in elements)),
            'max_nesting_level': max(elem.level for elem in elements) if elements else 0,
            'text_coverage': sum(elem.end_pos - elem.start_pos for elem in elements) / len(text) if text else 0,
            'average_segment_length': sum(elem.end_pos - elem.start_pos for elem in elements) / len(elements) if elements else 0,
            'numbering_systems': self._detect_numbering_systems(elements)
        }
    
    def _create_coordinate_system(self, elements: List[NavigationElement]) -> Dict[str, Any]:
        """Создание системы координат для точного позиционирования"""
        
        coordinates = {}
        
        for element in elements:
            coordinates[element.id] = {
                'absolute_start': element.start_pos,
                'absolute_end': element.end_pos,
                'relative_position': element.start_pos / max(elem.end_pos for elem in elements) if elements else 0,
                'level_coordinates': {
                    'level': element.level,
                    'position_in_level': len([e for e in elements if e.level == element.level and e.start_pos < element.start_pos]) + 1
                }
            }
        
        return coordinates
    
    def _detect_numbering_systems(self, elements: List[NavigationElement]) -> Dict[str, str]:
        """Определение систем нумерации"""
        
        numbering_systems = {}
        
        for element in elements:
            if element.metadata.get('match_groups'):
                number = element.metadata['match_groups'][-1] if element.metadata['match_groups'] else ''
                
                if re.match(r'^[IVX]+$', number):
                    numbering_systems[element.element_type] = 'roman'
                elif re.match(r'^\d+$', number):
                    numbering_systems[element.element_type] = 'arabic'
                else:
                    numbering_systems[element.element_type] = 'text'
        
        return numbering_systems
```

### 3. Расширение StructureAnalyzer

**Модификации в:** `backend/app/services/nlp/analyzers/structure_analyzer.py`

```python
class StructureAnalyzer:
    def __init__(self, ai_router=None, logger=None, file_manager=None):
        # Существующий код...
        
        # Новые компоненты
        self.genre_classifier = GenreClassifier()
        self.navigation_mapper = NavigationMapper()
        self.genre_adapter = GenreAdapter()
    
    async def analyze_enhanced(self, text: str, characters: List[Character]) -> Tuple[StructureAnalysis, Dict[str, Any]]:
        """Расширенный структурный анализ"""
        
        start_time = time.time()
        
        if self.logger:
            step_start = self.logger.log_step_start("Расширенный структурный анализ", {
                'text_length': len(text),
                'characters_count': len(characters)
            })
        
        try:
            # 1. Базовый анализ (существующий код)
            basic_analysis, basic_stats = await self.analyze(text, characters)
            
            # 2. Детальная жанровая классификация
            genre_details = self.genre_classifier.classify_detailed_genre(
                text, basic_analysis.composition_type
            )
            
            # 3. Создание навигационной карты
            navigation_map = self.navigation_mapper.create_navigation_map(text, {
                'composition_type': basic_analysis.composition_type,
                'genre_details': genre_details
            })
            
            # 4. Адаптация алгоритмов под жанр
            adapted_analysis = self.genre_adapter.adapt_analysis_to_genre(
                basic_analysis, genre_details, navigation_map
            )
            
            # 5. Объединение результатов
            enhanced_analysis = self._merge_analyses(basic_analysis, adapted_analysis, navigation_map)
            
            # Статистика
            enhanced_stats = {
                **basic_stats,
                'genre_details': genre_details,
                'navigation_elements': len(navigation_map['elements']),
                'navigation_depth': navigation_map['navigation_tree']['max_depth'],
                'processing_time_enhanced': time.time() - start_time
            }
            
            if self.logger:
                self.logger.log_step_complete("Расширенный структурный анализ", step_start, {
                    'primary_subgenre': genre_details['primary_subgenre'],
                    'navigation_elements': len(navigation_map['elements']),
                    'is_hybrid': genre_details['is_hybrid']
                })
            
            return enhanced_analysis, enhanced_stats
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Расширенный структурный анализ", e)
            
            # Возвращаем базовый анализ в случае ошибки
            return basic_analysis, {**basic_stats, 'enhancement_error': str(e)}
    
    def _merge_analyses(self, basic: StructureAnalysis, adapted: StructureAnalysis, 
                       navigation: Dict[str, Any]) -> StructureAnalysis:
        """Объединение результатов анализов"""
        
        merged = StructureAnalysis()
        
        # Объединяем структурные элементы
        merged.structural_elements = basic.structural_elements + adapted.structural_elements
        
        # Объединяем тематические сегменты
        merged.thematic_segments = basic.thematic_segments + adapted.thematic_segments
        
        # Берем лучший тип композиции
        merged.composition_type = adapted.composition_type or basic.composition_type
        
        # Обновляем метаданные
        merged.metadata = {
            **basic.metadata,
            **adapted.metadata,
            'navigation_map': navigation,
            'analysis_method': 'enhanced'
        }
        
        merged.total_elements = len(merged.structural_elements)
        
        return merged
```

### 4. Создание адаптера алгоритмов под жанры

**Файл:** `backend/app/services/nlp/analyzers/genre_adapter.py`

```python
class GenreAdapter:
    """Адаптация алгоритмов анализа под конкретные жанры"""
    
    def __init__(self):
        self.genre_specific_patterns = {
            'tragedy': {
                'structural_markers': [r'монолог', r'хор', r'катастрофа'],
                'thematic_focus': ['смерть', 'судьба', 'рок', 'страдание'],
                'analysis_emphasis': 'emotional_intensity'
            },
            'comedy': {
                'structural_markers': [r'интрига', r'недоразумение', r'развязка'],
                'thematic_focus': ['юмор', 'сатира', 'веселье'],
                'analysis_emphasis': 'dialogue_dynamics'
            },
            'novel': {
                'structural_markers': [r'описание', r'портрет', r'пейзаж'],
                'thematic_focus': ['психология', 'общество', 'развитие'],
                'analysis_emphasis': 'character_development'
            }
        }
    
    def adapt_analysis_to_genre(self, basic_analysis: StructureAnalysis, 
                               genre_details: Dict[str, Any],
                               navigation_map: Dict[str, Any]) -> StructureAnalysis:
        """Адаптация анализа под жанр"""
        
        adapted_analysis = StructureAnalysis()
        primary_subgenre = genre_details.get('primary_subgenre', 'unknown')
        
        if primary_subgenre in self.genre_specific_patterns:
            # Применяем жанрово-специфичные алгоритмы
            adapted_analysis = self._apply_genre_specific_analysis(
                basic_analysis, primary_subgenre, navigation_map
            )
        
        # Обработка гибридных жанров
        if genre_details.get('is_hybrid', False):
            adapted_analysis = self._handle_hybrid_genre(
                adapted_analysis, genre_details['hybrid_components'], navigation_map
            )
        
        return adapted_analysis
    
    def _apply_genre_specific_analysis(self, basic_analysis: StructureAnalysis,
                                     subgenre: str, navigation_map: Dict[str, Any]) -> StructureAnalysis:
        """Применение жанр

        """Применение жанрово-специфичных алгоритмов"""
        
        adapted = StructureAnalysis()
        patterns = self.genre_specific_patterns[subgenre]
        
        # Копируем базовые элементы
        adapted.structural_elements = basic_analysis.structural_elements.copy()
        adapted.thematic_segments = basic_analysis.thematic_segments.copy()
        adapted.composition_type = basic_analysis.composition_type
        
        # Применяем жанрово-специфичные улучшения
        if patterns['analysis_emphasis'] == 'emotional_intensity':
            adapted = self._enhance_emotional_analysis(adapted, navigation_map)
        elif patterns['analysis_emphasis'] == 'dialogue_dynamics':
            adapted = self._enhance_dialogue_analysis(adapted, navigation_map)
        elif patterns['analysis_emphasis'] == 'character_development':
            adapted = self._enhance_character_development_analysis(adapted, navigation_map)
        
        return adapted
    
    def _handle_hybrid_genre(self, analysis: StructureAnalysis, 
                           hybrid_components: List[str], 
                           navigation_map: Dict[str, Any]) -> StructureAnalysis:
        """Обработка гибридных жанров"""
        
        # Применяем алгоритмы для каждого компонента гибридного жанра
        for component in hybrid_components:
            if component in self.genre_specific_patterns:
                analysis = self._apply_genre_specific_analysis(analysis, component, navigation_map)
        
        return analysis
```

## Структура файлов

```
backend/app/services/nlp/analyzers/
├── structure_analyzer.py          # Расширяется
├── genre_classifier.py            # Новый
├── navigation_mapper.py           # Новый
└── genre_adapter.py               # Новый
```

## Тестирование

### Модульные тесты

**Файл:** `backend/tests/test_structural_enhancement.py`

```python
class TestStructuralEnhancement:
    
    def test_genre_classification(self):
        """Тест детальной классификации жанров"""
        
    def test_navigation_mapping(self):
        """Тест создания навигационной карты"""
        
    def test_precise_positioning(self):
        """Тест точного позиционирования элементов"""
        
    def test_hierarchy_building(self):
        """Тест построения иерархии"""
        
    def test_genre_adaptation(self):
        """Тест адаптации алгоритмов под жанр"""
        
    def test_hybrid_genre_handling(self):
        """Тест обработки гибридных жанров"""
```

### Интеграционные тесты

**Файл:** `backend/tests/test_structure_analyzer_integration.py`

```python
class TestStructureAnalyzerIntegration:
    
    async def test_enhanced_analysis_chekhov_play(self):
        """Тест расширенного анализа пьесы Чехова"""
        
    async def test_enhanced_analysis_novel(self):
        """Тест расширенного анализа романа"""
        
    async def test_navigation_accuracy(self):
        """Тест точности навигационной карты"""
        
    async def test_genre_specific_adaptations(self):
        """Тест жанрово-специфичных адаптаций"""
```

## Метрики успеха

### Количественные метрики:
- **Точность жанровой классификации:** ≥90%
- **Полнота навигационной карты:** 100% структурных элементов
- **Точность позиционирования:** координаты с точностью до символа
- **Производительность:** ≤2 сек на 1000 слов

### Качественные метрики:
- Корректное определение поджанров
- Точная иерархия структурных элементов
- Правильная адаптация алгоритмов под жанр
- Качественная обработка гибридных жанров

## Зависимости

### Библиотеки:
- Существующие зависимости StructureAnalyzer
- Дополнительных библиотек не требуется

### Интеграция:
- Обновление [`NLPv3Pipeline`](backend/app/services/nlp/core/pipeline.py) для использования расширенного анализа
- Интеграция с другими анализаторами для передачи структурной информации

## Риски и митигация

### Риски:
1. **Усложнение архитектуры** - много новых компонентов
2. **Снижение производительности** - более сложные алгоритмы
3. **Ложная классификация жанров** - неточное определение поджанров

### Митигация:
1. **Модульная архитектура** - каждый компонент независим
2. **Кэширование результатов** жанровой классификации
3. **Настройка порогов уверенности** для классификации
4. **Fallback на базовый анализ** при ошибках

## Критерии готовности

- [ ] Все новые анализаторы реализованы и протестированы
- [ ] Интеграция с существующим StructureAnalyzer завершена
- [ ] Достигнута точность жанровой классификации ≥90%
- [ ] Навигационная карта покрывает 100% структурных элементов
- [ ] Производительность не ухудшилась более чем на 100%
- [ ] Все тесты проходят успешно

## Примеры использования

### Анализ пьесы с детальной классификацией

```python
# Инициализация расширенного анализатора
analyzer = StructureAnalyzer(ai_router=ai_router, logger=logger)

# Расширенный анализ
enhanced_analysis, stats = await analyzer.analyze_enhanced(play_text, characters)

# Результаты
print(f"Жанр: {stats['genre_details']['primary_subgenre']}")
print(f"Навигационных элементов: {stats['navigation_elements']}")
print(f"Глубина структуры: {stats['navigation_depth']}")

# Навигационная карта
nav_map = enhanced_analysis.metadata['navigation_map']
for element in nav_map['elements']:
    print(f"- {element['title']} (уровень {element['level']})")
```

### Работа с гибридными жанрами

```python
# Анализ гибридного произведения
if stats['genre_details']['is_hybrid']:
    components = stats['genre_details']['hybrid_components']
    print(f"Гибридный жанр: {' + '.join(components)}")
    
    # Специфичная обработка для каждого компонента
    for component in components:
        print(f"Применены алгоритмы для: {component}")
```

---

**Статус:** Готов к реализации  
**Ответственный:** Команда NLP  
**Следующий шаг:** Начать с реализации GenreClassifier
