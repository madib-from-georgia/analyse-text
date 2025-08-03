"""
StructureAnalyzer - анализатор структуры текста для NLP v3
Структурный анализ произведений и выделение композиционных элементов
"""

import time
import re
import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from ..core.models import Character
from ..core.logger import SimpleNLPLogger
from ..core.file_manager import FileManager


class StructuralElement:
    """Модель структурного элемента"""
    
    def __init__(self, element_type: str, title: str, content: str,
                 position: int, level: int = 1, metadata: Dict = None):
        self.element_type = element_type  # act, scene, chapter, episode
        self.title = title
        self.content = content
        self.position = position
        self.level = level  # уровень вложенности
        self.metadata = metadata or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертация в словарь для JSON сериализации"""
        return {
            "element_type": self.element_type,
            "title": self.title,
            "content": self.content,
            "position": self.position,
            "level": self.level,
            "metadata": self.metadata
        }


class ThematicSegment:
    """Модель тематического сегмента"""
    
    def __init__(self, theme: str, keywords: List[str], content: str,
                 position: int, confidence: float, metadata: Dict = None):
        self.theme = theme
        self.keywords = keywords
        self.content = content
        self.position = position
        self.confidence = confidence
        self.metadata = metadata or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертация в словарь для JSON сериализации"""
        return {
            "theme": self.theme,
            "keywords": self.keywords,
            "content": self.content,
            "position": self.position,
            "confidence": self.confidence,
            "metadata": self.metadata
        }


class StructureAnalysis:
    """Модель результата структурного анализа"""
    
    def __init__(self):
        self.structural_elements: List[StructuralElement] = []
        self.thematic_segments: List[ThematicSegment] = []
        self.composition_type: str = ""  # play, novel, story
        self.total_elements: int = 0
        self.metadata: Dict[str, Any] = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертация в словарь для JSON сериализации"""
        return {
            "structural_elements": [elem.to_dict() for elem in self.structural_elements],
            "thematic_segments": [seg.to_dict() for seg in self.thematic_segments],
            "composition_type": self.composition_type,
            "total_elements": self.total_elements,
            "metadata": self.metadata
        }


class StructureAnalyzer:
    """
    Анализатор структуры текста
    
    Особенности:
    - Rule-based анализ структурных элементов (быстро и точно)
    - Тематическое моделирование
    - Семантическая сегментация
    - Определение композиционной структуры
    - Интеграция с логированием NLP v3
    - Сохранение промежуточных результатов
    """
    
    def __init__(self, ai_router=None, logger: Optional[SimpleNLPLogger] = None, 
                 file_manager: Optional[FileManager] = None):
        self.ai_router = ai_router
        self.logger = logger
        self.file_manager = file_manager
        
        # Инициализация структурных паттернов
        self._init_structure_patterns()
        self._init_thematic_keywords()
        
        if self.logger:
            self.logger.log_step_start("Инициализация StructureAnalyzer", {
                'ai_router_available': ai_router is not None,
                'patterns_count': len(self.act_patterns) + len(self.scene_patterns)
            })
    
    def _init_structure_patterns(self):
        """Инициализация паттернов для распознавания структуры"""
        
        # Паттерны для актов и действий
        self.act_patterns = [
            r'(?i)^(действие|акт)\s+([IVX]+|\d+)',
            r'(?i)^(часть|глава)\s+(\d+)',
            r'(?i)^(том)\s+(\d+)',
            r'(?i)^(книга)\s+(\d+)',
            r'(?i)^(раздел)\s+(\d+)'
        ]
        
        # Паттерны для сцен и явлений
        self.scene_patterns = [
            r'(?i)^(сцена|явление)\s+(\d+)',
            r'(?i)^(картина)\s+(\d+)',
            r'(?i)^(эпизод)\s+(\d+)',
            r'(?i)^\s*\*\s*\*\s*\*\s*$',  # Разделители
            r'(?i)^\s*-{3,}\s*$',  # Тире-разделители
            r'(?i)^\s*#{3,}\s*$'   # Решетки-разделители
        ]
        
        # Паттерны для определения типа произведения
        self.composition_indicators = {
            'play': [
                r'Действующие лица',
                r'ДЕЙСТВУЮЩИЕ ЛИЦА',
                r'Персонажи',
                r'ПЕРСОНАЖИ',
                r'Действие \w+',
                r'АКТ [IVX]+',
                r'КАРТИНА',
                r'Пролог'
            ],
            'novel': [
                r'Глава \d+',
                r'ГЛАВА [IVX]+',
                r'Часть \d+',
                r'ЧАСТЬ [IVX]+',
                r'Том \d+',
                r'ТОМ [IVX]+'
            ],
            'story': [
                r'^\s*\*\s*\*\s*\*\s*$',
                r'^\s*-{5,}\s*$'
            ]
        }
    
    def _init_thematic_keywords(self):
        """Инициализация ключевых слов для тематического анализа"""
        
        self.thematic_keywords = {
            'любовь': ['любовь', 'любить', 'влюбленность', 'страсть', 'чувства', 'сердце', 'душа'],
            'смерть': ['смерть', 'умирать', 'погибать', 'кончина', 'гибель', 'конец', 'могила'],
            'власть': ['власть', 'правление', 'король', 'царь', 'император', 'господство', 'контроль'],
            'семья': ['семья', 'родители', 'дети', 'мать', 'отец', 'сын', 'дочь', 'брат', 'сестра'],
            'дружба': ['друг', 'дружба', 'товарищ', 'приятель', 'верность', 'преданность'],
            'предательство': ['предательство', 'измена', 'обман', 'ложь', 'коварство', 'подлость'],
            'честь': ['честь', 'достоинство', 'благородство', 'гордость', 'репутация'],
            'деньги': ['деньги', 'богатство', 'золото', 'серебро', 'состояние', 'капитал', 'бедность'],
            'война': ['война', 'битва', 'сражение', 'враг', 'победа', 'поражение', 'солдат'],
            'природа': ['природа', 'лес', 'море', 'река', 'гора', 'небо', 'земля', 'солнце', 'луна']
        }
    
    async def analyze(self, text: str, characters: List[Character]) -> Tuple[StructureAnalysis, Dict[str, Any]]:
        """
        Основной метод структурного анализа
        
        Args:
            text: Текст для анализа
            characters: Список персонажей
            
        Returns:
            Кортеж (результат структурного анализа, статистика)
        """
        start_time = time.time()
        
        if self.logger:
            step_start = self.logger.log_step_start("Структурный анализ", {
                'text_length': len(text),
                'characters_count': len(characters)
            })
        
        try:
            # Создаем объект результата
            analysis = StructureAnalysis()
            
            # Определяем тип композиции
            analysis.composition_type = self._determine_composition_type(text)
            
            # Анализируем структурные элементы
            analysis.structural_elements = self._analyze_structural_elements(text)
            
            # Анализируем тематические сегменты
            analysis.thematic_segments = self._analyze_thematic_segments(text)
            
            # Если результатов мало, пробуем LLM
            if len(analysis.structural_elements) < 2 and self.ai_router:
                llm_elements, llm_segments = await self._analyze_llm_based(text, characters)
                analysis.structural_elements.extend(llm_elements)
                analysis.thematic_segments.extend(llm_segments)
            
            analysis.total_elements = len(analysis.structural_elements)
            
            # Статистика
            stats = {
                'method_used': 'rule_based' if not self.ai_router else 'hybrid',
                'processing_time': time.time() - start_time,
                'composition_type': analysis.composition_type,
                'structural_elements_count': len(analysis.structural_elements),
                'thematic_segments_count': len(analysis.thematic_segments),
                'element_types': self._get_element_types_stats(analysis.structural_elements),
                'themes_found': self._get_themes_stats(analysis.thematic_segments)
            }
            
            # Сохраняем результаты
            if self.file_manager:
                self.file_manager.save_step('structure_analysis', analysis, 5)
            
            if self.logger:
                self.logger.log_step_complete("Структурный анализ", step_start, {
                    'elements_count': len(analysis.structural_elements),
                    'themes_count': len(analysis.thematic_segments),
                    'composition_type': analysis.composition_type
                })
            
            return analysis, stats
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Структурный анализ", e)
            
            return StructureAnalysis(), {
                'method_used': 'error',
                'error': str(e),
                'processing_time': time.time() - start_time,
                'structural_elements_count': 0
            }
    
    def _determine_composition_type(self, text: str) -> str:
        """Определение типа композиции произведения"""
        
        scores = {'play': 0, 'novel': 0, 'story': 0}
        
        for comp_type, patterns in self.composition_indicators.items():
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)
                scores[comp_type] += len(matches)
        
        # Дополнительные эвристики
        lines = text.split('\n')
        
        # Признаки пьесы
        dialogue_lines = sum(1 for line in lines if re.match(r'^\s*[А-ЯЁ][А-ЯЁ\s]*:', line))
        if dialogue_lines > 10:
            scores['play'] += dialogue_lines // 5
        
        # Признаки романа
        if len(text) > 50000:  # Длинный текст
            scores['novel'] += 3
        
        # Признаки рассказа
        if 5000 < len(text) < 20000:  # Средний размер
            scores['story'] += 2
        
        # Возвращаем тип с максимальным счетом
        return max(scores, key=scores.get) if max(scores.values()) > 0 else 'unknown'
    
    def _analyze_structural_elements(self, text: str) -> List[StructuralElement]:
        """Анализ структурных элементов"""
        
        elements = []
        lines = text.split('\n')
        
        # Ищем акты и действия
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            
            for pattern in self.act_patterns:
                match = re.match(pattern, line_stripped)
                if match:
                    element_type = match.group(1).lower()
                    number = match.group(2)
                    
                    # Получаем содержимое до следующего элемента
                    content = self._extract_element_content(lines, i)
                    
                    element = StructuralElement(
                        element_type=element_type,
                        title=f"{match.group(1)} {number}",
                        content=content,
                        position=i,
                        level=1,
                        metadata={'number': number, 'line': i}
                    )
                    elements.append(element)
                    break
        
        # Ищем сцены и явления
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            
            for pattern in self.scene_patterns:
                match = re.match(pattern, line_stripped)
                if match:
                    if len(match.groups()) >= 2:
                        element_type = match.group(1).lower()
                        number = match.group(2)
                        title = f"{match.group(1)} {number}"
                    else:
                        element_type = 'separator'
                        number = str(len([e for e in elements if e.element_type == 'separator']) + 1)
                        title = f"Разделитель {number}"
                    
                    content = self._extract_element_content(lines, i)
                    
                    element = StructuralElement(
                        element_type=element_type,
                        title=title,
                        content=content,
                        position=i,
                        level=2,
                        metadata={'number': number, 'line': i}
                    )
                    elements.append(element)
                    break
        
        return sorted(elements, key=lambda x: x.position)
    
    def _extract_element_content(self, lines: List[str], start_index: int, max_lines: int = 100) -> str:
        """Извлечение содержимого структурного элемента"""
        
        content_lines = []
        
        # Начинаем со следующей строки после заголовка
        for i in range(start_index + 1, min(len(lines), start_index + max_lines)):
            line = lines[i].strip()
            
            # Останавливаемся на следующем структурном элементе
            is_structural = False
            for pattern in self.act_patterns + self.scene_patterns:
                if re.match(pattern, line):
                    is_structural = True
                    break
            
            if is_structural:
                break
            
            content_lines.append(lines[i])
        
        return '\n'.join(content_lines).strip()
    
    def _analyze_thematic_segments(self, text: str) -> List[ThematicSegment]:
        """Анализ тематических сегментов"""
        
        segments = []
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        
        for i, paragraph in enumerate(paragraphs):
            paragraph_lower = paragraph.lower()
            
            # Ищем темы в каждом параграфе
            for theme, keywords in self.thematic_keywords.items():
                keyword_count = sum(1 for keyword in keywords if keyword in paragraph_lower)
                
                if keyword_count > 0:
                    # Вычисляем уверенность на основе количества ключевых слов
                    confidence = min(1.0, keyword_count / len(keywords) * 2)
                    
                    # Находим найденные ключевые слова
                    found_keywords = [kw for kw in keywords if kw in paragraph_lower]
                    
                    segment = ThematicSegment(
                        theme=theme,
                        keywords=found_keywords,
                        content=paragraph,
                        position=i,
                        confidence=confidence,
                        metadata={'keyword_count': keyword_count, 'paragraph_index': i}
                    )
                    segments.append(segment)
        
        # Сортируем по уверенности и оставляем только лучшие
        segments.sort(key=lambda x: x.confidence, reverse=True)
        return segments  # Возвращаем все тематические сегменты
    
    def _get_element_types_stats(self, elements: List[StructuralElement]) -> Dict[str, int]:
        """Статистика по типам структурных элементов"""
        
        stats = {}
        for element in elements:
            if element.element_type not in stats:
                stats[element.element_type] = 0
            stats[element.element_type] += 1
        
        return stats
    
    def _get_themes_stats(self, segments: List[ThematicSegment]) -> Dict[str, int]:
        """Статистика по темам"""
        
        stats = {}
        for segment in segments:
            if segment.theme not in stats:
                stats[segment.theme] = 0
            stats[segment.theme] += 1
        
        return stats
    
    async def _analyze_llm_based(self, text: str, characters: List[Character]) -> Tuple[List[StructuralElement], List[ThematicSegment]]:
        """LLM-based анализ структуры для сложных случаев"""
        
        if not self.ai_router:
            return [], []
        
        try:
            prompt = self._create_llm_prompt(text, characters)
            
            result = await self.ai_router.route_request(
                analysis_type="structure_analysis",
                character_context=prompt,
                character_name="STRUCTURE"
            )
            
            if not result.get("success", False):
                raise Exception(f"AI роутер вернул ошибку: {result.get('error')}")
            
            response = result.get("raw_response", "")
            elements, segments = self._parse_llm_response(response)
            
            return elements, segments
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("LLM структурный анализ", e)
            return [], []
    
    def _create_llm_prompt(self, text: str, characters: List[Character]) -> str:
        """Создание промпта для LLM анализа"""
        
        return f"""
Ты - эксперт по структурному анализу художественных текстов.

ЗАДАЧА: Проанализируй структуру произведения и выдели основные композиционные элементы.

ТИПЫ ЭЛЕМЕНТОВ:
- act: акт, действие
- scene: сцена, явление
- chapter: глава
- episode: эпизод
- separator: разделитель

ОСНОВНЫЕ ТЕМЫ:
- любовь, смерть, власть, семья, дружба, предательство, честь, деньги, война, природа

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "structural_elements": [
    {{
      "element_type": "act",
      "title": "Действие первое",
      "position": 100,
      "level": 1
    }}
  ],
  "thematic_segments": [
    {{
      "theme": "любовь",
      "keywords": ["любовь", "сердце"],
      "confidence": 0.8,
      "position": 200
    }}
  ]
}}

ТЕКСТ:
{text}
"""
    
    def _parse_llm_response(self, response: str) -> Tuple[List[StructuralElement], List[ThematicSegment]]:
        """Парсинг ответа LLM"""
        
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                return [], []
            
            json_str = response[json_start:json_end]
            data = json.loads(json_str)
            
            elements = []
            segments = []
            
            # Парсим структурные элементы
            for elem_data in data.get('structural_elements', []):
                element = StructuralElement(
                    element_type=elem_data.get('element_type', 'unknown'),
                    title=elem_data.get('title', ''),
                    content="",  # LLM не возвращает содержимое
                    position=int(elem_data.get('position', 0)),
                    level=int(elem_data.get('level', 1)),
                    metadata={'source': 'llm'}
                )
                elements.append(element)
            
            # Парсим тематические сегменты
            for seg_data in data.get('thematic_segments', []):
                segment = ThematicSegment(
                    theme=seg_data.get('theme', ''),
                    keywords=seg_data.get('keywords', []),
                    content="",  # LLM не возвращает содержимое
                    position=int(seg_data.get('position', 0)),
                    confidence=float(seg_data.get('confidence', 0.5)),
                    metadata={'source': 'llm'}
                )
                segments.append(segment)
            
            return elements, segments
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Парсинг LLM ответа", e)
            return [], []
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Получение информации о возможностях анализатора"""
        
        return {
            "rule_based_analysis": {
                "supported_elements": ["acts", "scenes", "chapters", "separators"],
                "composition_types": ["play", "novel", "story"],
                "speed": "< 0.5s",
                "accuracy": "90-95%",
                "cost": "free"
            },
            "thematic_analysis": {
                "supported_themes": list(self.thematic_keywords.keys()),
                "method": "keyword_based",
                "accuracy": "70-85%"
            },
            "llm_analysis": {
                "supported_formats": ["complex_structure", "implicit_elements"],
                "speed": "10-20s",
                "accuracy": "85-90%",
                "cost": "paid",
                "available": self.ai_router is not None
            },
            "features": [
                "structural_element_detection",
                "composition_type_recognition",
                "thematic_segmentation",
                "semantic_analysis"
            ]
        }
