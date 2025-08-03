"""
Модуль временной привязки для SpeechAnalyzer.
Временная привязка высказываний - определение последовательности и временных связей.
"""

import re
from typing import List, Optional, Dict, Any, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging

# Импорты из существующих модулей
from ..core.models import SpeechAttribution


@dataclass
class TemporalMarker:
    """Временной маркер"""
    marker_type: str
    marker_text: str
    position: int
    temporal_value: Optional[str]
    relative_time: Optional[str]
    confidence: float


@dataclass
class TemporalSequence:
    """Временная последовательность"""
    sequence_id: str
    attributions: List[SpeechAttribution]
    temporal_order: List[int]
    time_markers: List[TemporalMarker]
    duration_estimate: Optional[str]
    confidence: float


class TemporalAttribution:
    """Временная привязка высказываний"""
    
    def __init__(self):
        # Временные маркеры по категориям
        self.temporal_markers = {
            'sequence': {
                'first': ['сначала', 'вначале', 'первым делом', 'прежде всего', 'для начала'],
                'next': ['потом', 'затем', 'после этого', 'далее', 'следом', 'вслед за тем'],
                'then': ['тогда', 'в тот момент', 'в это время', 'тут же', 'сразу после'],
                'finally': ['наконец', 'в конце концов', 'в итоге', 'под конец', 'напоследок'],
                'meanwhile': ['тем временем', 'в то же время', 'одновременно', 'параллельно']
            },
            'absolute': {
                'time_of_day': [
                    'утром', 'днем', 'вечером', 'ночью', 'на рассвете', 'на закате',
                    'в полдень', 'в полночь', 'поздно вечером', 'рано утром'
                ],
                'days': [
                    'вчера', 'сегодня', 'завтра', 'позавчера', 'послезавтра',
                    'на днях', 'недавно', 'скоро', 'в тот день'
                ],
                'seasons': [
                    'весной', 'летом', 'осенью', 'зимой', 'в прошлом году',
                    'в этом году', 'в будущем году'
                ],
                'specific': [
                    'в понедельник', 'во вторник', 'в среду', 'в четверг',
                    'в пятницу', 'в субботу', 'в воскресенье'
                ]
            },
            'relative': {
                'before': ['до', 'перед', 'накануне', 'заранее', 'предварительно'],
                'after': ['после', 'спустя', 'через', 'по прошествии', 'впоследствии'],
                'during': ['во время', 'в процессе', 'в ходе', 'при', 'на протяжении'],
                'immediate': ['сразу', 'немедленно', 'тотчас', 'мгновенно', 'моментально']
            },
            'duration': {
                'short': ['мгновение', 'секунду', 'минуту', 'недолго', 'ненадолго'],
                'medium': ['час', 'полчаса', 'некоторое время', 'какое-то время'],
                'long': ['долго', 'часами', 'целый день', 'всю ночь', 'годами']
            }
        }
        
        # Паттерны для извлечения временных выражений
        self.temporal_patterns = [
            # Абсолютное время
            r'в\s+(\d{1,2})\s+часов',
            r'в\s+(\d{1,2}):(\d{2})',
            r'(\d{1,2})\s+января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря',
            
            # Относительное время
            r'через\s+(\d+)\s+(минут|часов|дней)',
            r'спустя\s+(\d+)\s+(минут|часов|дней)',
            r'(\d+)\s+(минут|часов|дней)\s+назад',
            
            # Последовательность
            r'(сначала|потом|затем|наконец)',
            r'(первый|второй|третий|последний)\s+раз',
            
            # Продолжительность
            r'в\s+течение\s+(\d+)\s+(минут|часов|дней)',
            r'на\s+протяжении\s+(\d+)\s+(минут|часов|дней)'
        ]
        
        # Маркеры диалогических последовательностей
        self.dialogue_markers = [
            r'в\s+ответ',
            r'отвечая',
            r'перебивая',
            r'продолжая',
            r'добавляя',
            r'возражая',
            r'соглашаясь'
        ]
        
        # Маркеры пауз и интервалов
        self.pause_markers = [
            'после паузы', 'помолчав', 'выдержав паузу', 'через мгновение',
            'спустя минуту', 'после долгого молчания', 'прервав молчание'
        ]
        
        self.logger = logging.getLogger(__name__)
    
    def add_temporal_markers(self, attributions: List[SpeechAttribution], text: str) -> List[SpeechAttribution]:
        """
        Добавление временных маркеров к атрибуциям
        
        Args:
            attributions: Список атрибуций речи
            text: Полный текст для анализа
            
        Returns:
            Список атрибуций с временными маркерами
        """
        try:
            if not attributions:
                return attributions
            
            # Сортировка по позиции в тексте
            attributions.sort(key=lambda x: x.position)
            
            # Поиск временных маркеров в тексте
            temporal_markers = self._find_temporal_markers(text)
            
            # Создание временных последовательностей
            sequences = self._create_temporal_sequences(attributions, temporal_markers, text)
            
            # Добавление временной информации к каждой атрибуции
            for i, attribution in enumerate(attributions):
                temporal_info = self._analyze_attribution_temporality(
                    attribution, i, attributions, temporal_markers, sequences, text
                )
                
                # Обновление метаданных
                if not hasattr(attribution, 'metadata') or attribution.metadata is None:
                    attribution.metadata = {}
                
                attribution.metadata.update({
                    'sequence_number': i + 1,
                    'chronological_order': i + 1,
                    'relative_time': temporal_info.get('relative_time'),
                    'temporal_markers': temporal_info.get('temporal_markers', []),
                    'sequence_id': temporal_info.get('sequence_id'),
                    'time_distance': temporal_info.get('time_distance'),
                    'dialogue_position': temporal_info.get('dialogue_position'),
                    'temporal_confidence': temporal_info.get('confidence', 0.5)
                })
            
            self.logger.info(f"Добавлены временные маркеры к {len(attributions)} атрибуциям")
            return attributions
            
        except Exception as e:
            self.logger.error(f"Ошибка при добавлении временных маркеров: {e}")
            return attributions
    
    def _find_temporal_markers(self, text: str) -> List[TemporalMarker]:
        """Поиск временных маркеров в тексте"""
        markers = []
        
        # Поиск по категориям маркеров
        for category, subcategories in self.temporal_markers.items():
            for subcategory, marker_list in subcategories.items():
                for marker_text in marker_list:
                    pattern = rf'\b{re.escape(marker_text)}\b'
                    
                    for match in re.finditer(pattern, text, re.IGNORECASE):
                        marker = TemporalMarker(
                            marker_type=f"{category}:{subcategory}",
                            marker_text=match.group(0),
                            position=match.start(),
                            temporal_value=self._extract_temporal_value(marker_text, category),
                            relative_time=self._determine_relative_time(marker_text, subcategory),
                            confidence=self._calculate_marker_confidence(marker_text, category)
                        )
                        markers.append(marker)
        
        # Поиск по паттернам
        for pattern in self.temporal_patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                marker = TemporalMarker(
                    marker_type="pattern_based",
                    marker_text=match.group(0),
                    position=match.start(),
                    temporal_value=match.group(0),
                    relative_time=self._parse_pattern_time(match),
                    confidence=0.8
                )
                markers.append(marker)
        
        # Сортировка по позиции
        markers.sort(key=lambda x: x.position)
        return markers
    
    def _create_temporal_sequences(self, attributions: List[SpeechAttribution], 
                                 temporal_markers: List[TemporalMarker], 
                                 text: str) -> List[TemporalSequence]:
        """Создание временных последовательностей"""
        sequences = []
        current_sequence = []
        sequence_id = 1
        
        # Группировка атрибуций по временным последовательностям
        for i, attribution in enumerate(attributions):
            # Поиск временных маркеров рядом с атрибуцией
            nearby_markers = self._find_nearby_markers(attribution, temporal_markers)
            
            # Определение, начинается ли новая последовательность
            if self._is_sequence_break(attribution, nearby_markers, current_sequence, text):
                if current_sequence:
                    # Завершение текущей последовательности
                    sequence = self._finalize_sequence(current_sequence, sequence_id, temporal_markers)
                    sequences.append(sequence)
                    sequence_id += 1
                
                # Начало новой последовательности
                current_sequence = [attribution]
            else:
                current_sequence.append(attribution)
        
        # Завершение последней последовательности
        if current_sequence:
            sequence = self._finalize_sequence(current_sequence, sequence_id, temporal_markers)
            sequences.append(sequence)
        
        return sequences
    
    def _analyze_attribution_temporality(self, attribution: SpeechAttribution, 
                                       index: int, 
                                       all_attributions: List[SpeechAttribution],
                                       temporal_markers: List[TemporalMarker],
                                       sequences: List[TemporalSequence],
                                       text: str) -> Dict[str, Any]:
        """Анализ временности конкретной атрибуции"""
        
        temporal_info = {
            'relative_time': None,
            'temporal_markers': [],
            'sequence_id': None,
            'time_distance': None,
            'dialogue_position': None,
            'confidence': 0.5
        }
        
        # Поиск ближайших временных маркеров
        nearby_markers = self._find_nearby_markers(attribution, temporal_markers)
        temporal_info['temporal_markers'] = [m.marker_text for m in nearby_markers]
        
        # Определение относительного времени
        if nearby_markers:
            temporal_info['relative_time'] = nearby_markers[0].relative_time
            temporal_info['confidence'] += 0.2
        
        # Поиск последовательности, к которой принадлежит атрибуция
        for sequence in sequences:
            if attribution in sequence.attributions:
                temporal_info['sequence_id'] = sequence.sequence_id
                temporal_info['confidence'] += 0.1
                break
        
        # Расчет временного расстояния от предыдущей атрибуции
        if index > 0:
            prev_attribution = all_attributions[index - 1]
            distance = attribution.position - (prev_attribution.position + len(prev_attribution.text))
            temporal_info['time_distance'] = self._categorize_time_distance(distance)
        
        # Определение позиции в диалоге
        temporal_info['dialogue_position'] = self._determine_dialogue_position(
            attribution, index, all_attributions, text
        )
        
        return temporal_info
    
    def _find_nearby_markers(self, attribution: SpeechAttribution, 
                           temporal_markers: List[TemporalMarker], 
                           max_distance: int = 100) -> List[TemporalMarker]:
        """Поиск временных маркеров рядом с атрибуцией"""
        
        nearby_markers = []
        attribution_start = attribution.position
        attribution_end = attribution.position + len(attribution.text)
        
        for marker in temporal_markers:
            # Расстояние от маркера до атрибуции
            if marker.position < attribution_start:
                distance = attribution_start - marker.position
            elif marker.position > attribution_end:
                distance = marker.position - attribution_end
            else:
                distance = 0  # Маркер внутри атрибуции
            
            if distance <= max_distance:
                nearby_markers.append(marker)
        
        # Сортировка по близости
        nearby_markers.sort(key=lambda m: abs(m.position - attribution.position))
        return nearby_markers
    
    def _is_sequence_break(self, attribution: SpeechAttribution, 
                          nearby_markers: List[TemporalMarker],
                          current_sequence: List[SpeechAttribution],
                          text: str) -> bool:
        """Определение, начинается ли новая временная последовательность"""
        
        # Если это первая атрибуция
        if not current_sequence:
            return False
        
        # Проверка маркеров начала новой последовательности
        sequence_start_markers = ['сначала', 'вначале', 'первым делом', 'прежде всего']
        for marker in nearby_markers:
            if any(start_marker in marker.marker_text.lower() for start_marker in sequence_start_markers):
                return True
        
        # Проверка больших временных разрывов
        last_attribution = current_sequence[-1]
        time_gap = attribution.position - (last_attribution.position + len(last_attribution.text))
        
        if time_gap > 500:  # Большой разрыв в тексте
            return True
        
        # Проверка смены персонажа с временными маркерами
        if (attribution.character_name != last_attribution.character_name and 
            nearby_markers and 
            any('sequence' in m.marker_type for m in nearby_markers)):
            return True
        
        return False
    
    def _finalize_sequence(self, attributions: List[SpeechAttribution], 
                          sequence_id: int, 
                          temporal_markers: List[TemporalMarker]) -> TemporalSequence:
        """Завершение формирования временной последовательности"""
        
        # Поиск маркеров, относящихся к этой последовательности
        sequence_start = attributions[0].position
        sequence_end = attributions[-1].position + len(attributions[-1].text)
        
        sequence_markers = [
            marker for marker in temporal_markers
            if sequence_start <= marker.position <= sequence_end
        ]
        
        # Определение временного порядка
        temporal_order = list(range(len(attributions)))
        
        # Оценка продолжительности
        duration_estimate = self._estimate_sequence_duration(attributions, sequence_markers)
        
        # Расчет уверенности в последовательности
        confidence = self._calculate_sequence_confidence(attributions, sequence_markers)
        
        return TemporalSequence(
            sequence_id=f"seq_{sequence_id}",
            attributions=attributions,
            temporal_order=temporal_order,
            time_markers=sequence_markers,
            duration_estimate=duration_estimate,
            confidence=confidence
        )
    
    def _extract_temporal_value(self, marker_text: str, category: str) -> Optional[str]:
        """Извлечение временного значения из маркера"""
        
        # Для абсолютных временных маркеров
        if category == 'absolute':
            return marker_text
        
        # Для последовательных маркеров
        if category == 'sequence':
            sequence_values = {
                'сначала': 'first',
                'потом': 'next',
                'затем': 'then',
                'наконец': 'finally'
            }
            return sequence_values.get(marker_text.lower())
        
        return None
    
    def _determine_relative_time(self, marker_text: str, subcategory: str) -> Optional[str]:
        """Определение относительного времени"""
        
        relative_mapping = {
            'first': 'beginning',
            'next': 'continuation',
            'then': 'continuation',
            'finally': 'ending',
            'meanwhile': 'parallel',
            'before': 'prior',
            'after': 'subsequent',
            'during': 'concurrent',
            'immediate': 'instant'
        }
        
        return relative_mapping.get(subcategory)
    
    def _calculate_marker_confidence(self, marker_text: str, category: str) -> float:
        """Расчет уверенности в временном маркере"""
        
        confidence = 0.5
        
        # Бонус за категорию
        category_bonuses = {
            'sequence': 0.3,
            'absolute': 0.4,
            'relative': 0.2,
            'duration': 0.1
        }
        confidence += category_bonuses.get(category, 0)
        
        # Бонус за четкие маркеры
        clear_markers = ['сначала', 'потом', 'затем', 'наконец', 'вчера', 'сегодня', 'завтра']
        if marker_text.lower() in clear_markers:
            confidence += 0.2
        
        return min(1.0, confidence)
    
    def _parse_pattern_time(self, match: re.Match) -> Optional[str]:
        """Парсинг времени из паттерна"""
        
        match_text = match.group(0).lower()
        
        if 'час' in match_text:
            return 'specific_time'
        elif 'минут' in match_text:
            return 'duration_minutes'
        elif 'дней' in match_text:
            return 'duration_days'
        elif any(word in match_text for word in ['сначала', 'потом', 'затем']):
            return 'sequence'
        
        return 'general'
    
    def _categorize_time_distance(self, distance: int) -> str:
        """Категоризация временного расстояния"""
        
        if distance < 50:
            return 'immediate'
        elif distance < 150:
            return 'close'
        elif distance < 300:
            return 'medium'
        else:
            return 'distant'
    
    def _determine_dialogue_position(self, attribution: SpeechAttribution, 
                                   index: int, 
                                   all_attributions: List[SpeechAttribution],
                                   text: str) -> str:
        """Определение позиции в диалоге"""
        
        if index == 0:
            return 'opening'
        elif index == len(all_attributions) - 1:
            return 'closing'
        
        # Анализ контекста вокруг атрибуции
        context_start = max(0, attribution.position - 100)
        context_end = min(len(text), attribution.position + len(attribution.text) + 100)
        context = text[context_start:context_end].lower()
        
        # Поиск маркеров диалогической позиции
        if any(marker in context for marker in ['в ответ', 'отвечая']):
            return 'response'
        elif any(marker in context for marker in ['перебивая', 'прерывая']):
            return 'interruption'
        elif any(marker in context for marker in ['продолжая', 'добавляя']):
            return 'continuation'
        elif any(marker in context for marker in ['возражая', 'споря']):
            return 'objection'
        
        return 'middle'
    
    def _estimate_sequence_duration(self, attributions: List[SpeechAttribution], 
                                  markers: List[TemporalMarker]) -> Optional[str]:
        """Оценка продолжительности последовательности"""
        
        # Поиск маркеров продолжительности
        duration_markers = [m for m in markers if 'duration' in m.marker_type]
        
        if duration_markers:
            return duration_markers[0].marker_text
        
        # Оценка по количеству атрибуций
        if len(attributions) <= 2:
            return 'brief'
        elif len(attributions) <= 5:
            return 'medium'
        else:
            return 'extended'
    
    def _calculate_sequence_confidence(self, attributions: List[SpeechAttribution], 
                                     markers: List[TemporalMarker]) -> float:
        """Расчет уверенности в временной последовательности"""
        
        confidence = 0.3
        
        # Бонус за количество атрибуций
        if len(attributions) >= 3:
            confidence += 0.2
        
        # Бонус за временные маркеры
        if markers:
            confidence += min(0.3, len(markers) * 0.1)
        
        # Бонус за последовательные маркеры
        sequence_markers = [m for m in markers if 'sequence' in m.marker_type]
        if sequence_markers:
            confidence += 0.2
        
        return min(1.0, confidence)
