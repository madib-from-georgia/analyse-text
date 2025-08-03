"""
Модуль контекстной разметки для SpeechAnalyzer.
Контекстная разметка речи - добавление информации о манере, эмоциях, ситуации.
"""

import re
from typing import List, Optional, Dict, Any, Tuple
from dataclasses import dataclass
import logging

# Импорты из существующих модулей
from ..core.models import SpeechAttribution


@dataclass
class SpeechContext:
    """Контекст речи"""
    emotional_context: Optional[str]
    manner_of_speaking: Optional[str]
    situational_context: Optional[str]
    addressee: Optional[str]
    location: Optional[str]
    physical_state: Optional[str]
    social_context: Optional[str]
    confidence: float


class ContextualMarkup:
    """Контекстная разметка речи"""
    
    def __init__(self):
        # Маркеры эмоционального контекста
        self.emotion_markers = {
            'joy': ['радостно', 'весело', 'счастливо', 'ликующе', 'восторженно', 'с радостью'],
            'sadness': ['грустно', 'печально', 'уныло', 'скорбно', 'с грустью', 'тоскливо'],
            'anger': ['сердито', 'гневно', 'яростно', 'злобно', 'раздраженно', 'с гневом'],
            'fear': ['испуганно', 'боязливо', 'трусливо', 'с ужасом', 'в страхе', 'дрожащим голосом'],
            'surprise': ['удивленно', 'изумленно', 'поражённо', 'с удивлением', 'ошеломлённо'],
            'disgust': ['с отвращением', 'брезгливо', 'презрительно', 'с омерзением'],
            'contempt': ['презрительно', 'надменно', 'высокомерно', 'пренебрежительно'],
            'love': ['нежно', 'ласково', 'любовно', 'с любовью', 'с нежностью'],
            'hate': ['с ненавистью', 'враждебно', 'злобно', 'неприязненно'],
            'shame': ['стыдливо', 'смущенно', 'застенчиво', 'с стыдом', 'конфузливо']
        }
        
        # Маркеры манеры говорения
        self.manner_markers = {
            'volume': {
                'quiet': ['тихо', 'шепотом', 'вполголоса', 'едва слышно', 'приглушенно'],
                'loud': ['громко', 'во весь голос', 'оглушительно', 'зычно', 'во всю мочь'],
                'normal': ['обычным голосом', 'спокойно', 'ровно']
            },
            'speed': {
                'fast': ['быстро', 'торопливо', 'поспешно', 'скороговоркой', 'взахлеб'],
                'slow': ['медленно', 'не торопясь', 'размеренно', 'протяжно', 'неспешно'],
                'normal': ['обычным темпом', 'размеренно']
            },
            'clarity': {
                'clear': ['четко', 'ясно', 'отчетливо', 'внятно', 'разборчиво'],
                'unclear': ['невнятно', 'неразборчиво', 'бормоча', 'мямля', 'нечетко']
            },
            'tone': {
                'harsh': ['резко', 'грубо', 'жестко', 'сурово', 'строго'],
                'soft': ['мягко', 'нежно', 'ласково', 'деликатно', 'бережно'],
                'formal': ['официально', 'церемонно', 'торжественно', 'чопорно'],
                'casual': ['непринужденно', 'свободно', 'запросто', 'по-дружески']
            }
        }
        
        # Маркеры ситуационного контекста
        self.situation_markers = {
            'response': ['в ответ', 'отвечая', 'в ответ на', 'отозвался', 'откликнулся'],
            'interruption': ['перебивая', 'прерывая', 'не дав договорить', 'вмешиваясь'],
            'continuation': ['продолжая', 'далее', 'затем', 'после паузы', 'добавляя'],
            'beginning': ['начиная разговор', 'первым', 'заговорив первым', 'начав'],
            'ending': ['заканчивая', 'в заключение', 'напоследок', 'завершая'],
            'aside': ['в сторону', 'про себя', 'шепотом', 'тихо', 'незаметно']
        }
        
        # Маркеры адресата
        self.addressee_markers = [
            r'обращаясь\s+к\s+(\w+)',
            r'говоря\s+(\w+)',
            r'сказал[а]?\s+(\w+)',
            r'к\s+(\w+)',
            r'(\w+)[,!]',  # Обращение через запятую или восклицание
        ]
        
        # Маркеры местоположения
        self.location_markers = [
            r'в\s+(\w+)',
            r'на\s+(\w+)',
            r'у\s+(\w+)',
            r'возле\s+(\w+)',
            r'рядом\s+с\s+(\w+)',
            r'дома',
            r'на\s+улице',
            r'в\s+саду',
            r'в\s+комнате'
        ]
        
        # Маркеры физического состояния
        self.physical_state_markers = {
            'tired': ['устало', 'изнуренно', 'обессиленно', 'с усталостью'],
            'energetic': ['бодро', 'энергично', 'живо', 'с энтузиазмом'],
            'sick': ['болезненно', 'слабо', 'хрипло', 'с трудом'],
            'drunk': ['пьяно', 'нетрезво', 'хмельно', 'под градусом'],
            'nervous': ['нервно', 'взволнованно', 'дрожащим голосом', 'с волнением'],
            'calm': ['спокойно', 'умиротворенно', 'безмятежно', 'с покоем']
        }
        
        # Маркеры социального контекста
        self.social_context_markers = {
            'formal': ['официально', 'церемонно', 'почтительно', 'с уважением'],
            'informal': ['дружески', 'запросто', 'по-свойски', 'непринужденно'],
            'intimate': ['интимно', 'доверительно', 'по секрету', 'наедине'],
            'public': ['публично', 'при всех', 'открыто', 'во всеуслышание'],
            'hierarchical': ['подчиненно', 'почтительно', 'с подобострастием', 'начальственно']
        }
        
        self.logger = logging.getLogger(__name__)
    
    def add_context_markup(self, attribution: SpeechAttribution, text: str) -> SpeechAttribution:
        """
        Добавление контекстной информации к атрибуции
        
        Args:
            attribution: Атрибуция речи
            text: Полный текст для анализа контекста
            
        Returns:
            Атрибуция с добавленной контекстной информацией
        """
        try:
            # Извлечение контекста речи
            context = self._extract_speech_context(attribution, text)
            
            # Обновление метаданных атрибуции
            if not hasattr(attribution, 'metadata') or attribution.metadata is None:
                attribution.metadata = {}
            
            attribution.metadata.update({
                'emotional_context': context.emotional_context,
                'manner_of_speaking': context.manner_of_speaking,
                'situational_context': context.situational_context,
                'addressee': context.addressee,
                'location': context.location,
                'physical_state': context.physical_state,
                'social_context': context.social_context,
                'context_confidence': context.confidence
            })
            
            return attribution
            
        except Exception as e:
            self.logger.error(f"Ошибка при добавлении контекстной разметки: {e}")
            return attribution
    
    def _extract_speech_context(self, attribution: SpeechAttribution, text: str) -> SpeechContext:
        """Извлечение контекста речи"""
        
        # Определение области анализа вокруг речи
        position = attribution.position
        context_start = max(0, position - 150)
        context_end = min(len(text), position + len(attribution.text) + 150)
        context_area = text[context_start:context_end]
        
        # Анализ различных аспектов контекста
        emotional_context = self._detect_emotional_context(context_area)
        manner_of_speaking = self._detect_manner_of_speaking(context_area)
        situational_context = self._detect_situational_context(context_area)
        addressee = self._detect_addressee(context_area, attribution.character_name)
        location = self._detect_location(context_area)
        physical_state = self._detect_physical_state(context_area)
        social_context = self._detect_social_context(context_area)
        
        # Расчет общей уверенности в контексте
        confidence = self._calculate_context_confidence(
            emotional_context, manner_of_speaking, situational_context,
            addressee, location, physical_state, social_context
        )
        
        return SpeechContext(
            emotional_context=emotional_context,
            manner_of_speaking=manner_of_speaking,
            situational_context=situational_context,
            addressee=addressee,
            location=location,
            physical_state=physical_state,
            social_context=social_context,
            confidence=confidence
        )
    
    def _detect_emotional_context(self, context: str) -> Optional[str]:
        """Определение эмоционального контекста"""
        
        context_lower = context.lower()
        
        # Поиск эмоциональных маркеров
        for emotion, markers in self.emotion_markers.items():
            for marker in markers:
                if marker in context_lower:
                    return emotion
        
        # Поиск эмоциональных слов в контексте
        emotion_words = {
            'joy': ['смех', 'улыбка', 'радость', 'веселье'],
            'sadness': ['слезы', 'плач', 'грусть', 'печаль'],
            'anger': ['гнев', 'ярость', 'злость', 'раздражение'],
            'fear': ['страх', 'ужас', 'испуг', 'боязнь'],
            'surprise': ['удивление', 'изумление', 'поражение']
        }
        
        for emotion, words in emotion_words.items():
            if any(word in context_lower for word in words):
                return emotion
        
        return None
    
    def _detect_manner_of_speaking(self, context: str) -> Optional[str]:
        """Определение манеры говорения"""
        
        context_lower = context.lower()
        detected_manners = []
        
        # Поиск маркеров манеры по категориям
        for category, subcategories in self.manner_markers.items():
            for subcategory, markers in subcategories.items():
                for marker in markers:
                    if marker in context_lower:
                        detected_manners.append(f"{category}:{subcategory}")
        
        # Возвращаем первую найденную манеру или комбинацию
        if detected_manners:
            return ', '.join(detected_manners[:2])  # Максимум 2 характеристики
        
        return None
    
    def _detect_situational_context(self, context: str) -> Optional[str]:
        """Определение ситуационного контекста"""
        
        context_lower = context.lower()
        
        # Поиск ситуационных маркеров
        for situation, markers in self.situation_markers.items():
            for marker in markers:
                if marker in context_lower:
                    return situation
        
        return None
    
    def _detect_addressee(self, context: str, speaker_name: str) -> Optional[str]:
        """Определение адресата речи"""
        
        # Поиск по паттернам адресата
        for pattern in self.addressee_markers:
            matches = re.finditer(pattern, context, re.IGNORECASE)
            for match in matches:
                if match.groups():
                    addressee = match.group(1)
                    # Исключаем самого говорящего
                    if addressee.lower() != speaker_name.lower():
                        return addressee
        
        # Поиск обращений в кавычках
        speech_in_quotes = re.findall(r'[«"](.*?)[»"]', context)
        for speech in speech_in_quotes:
            # Поиск обращений в начале речи
            addressee_match = re.match(r'^(\w+)[,!]', speech.strip())
            if addressee_match:
                return addressee_match.group(1)
        
        return None
    
    def _detect_location(self, context: str) -> Optional[str]:
        """Определение местоположения"""
        
        # Поиск по паттернам местоположения
        for pattern in self.location_markers:
            match = re.search(pattern, context, re.IGNORECASE)
            if match:
                if match.groups():
                    return match.group(1)
                else:
                    return match.group(0)
        
        return None
    
    def _detect_physical_state(self, context: str) -> Optional[str]:
        """Определение физического состояния"""
        
        context_lower = context.lower()
        
        # Поиск маркеров физического состояния
        for state, markers in self.physical_state_markers.items():
            for marker in markers:
                if marker in context_lower:
                    return state
        
        return None
    
    def _detect_social_context(self, context: str) -> Optional[str]:
        """Определение социального контекста"""
        
        context_lower = context.lower()
        
        # Поиск маркеров социального контекста
        for social_type, markers in self.social_context_markers.items():
            for marker in markers:
                if marker in context_lower:
                    return social_type
        
        return None
    
    def _calculate_context_confidence(self, emotional_context: Optional[str],
                                    manner_of_speaking: Optional[str],
                                    situational_context: Optional[str],
                                    addressee: Optional[str],
                                    location: Optional[str],
                                    physical_state: Optional[str],
                                    social_context: Optional[str]) -> float:
        """Расчет уверенности в контекстной информации"""
        
        confidence = 0.0
        total_aspects = 7
        
        # Подсчет найденных аспектов контекста
        found_aspects = 0
        
        if emotional_context:
            found_aspects += 1
            confidence += 0.2  # Эмоциональный контекст важен
        
        if manner_of_speaking:
            found_aspects += 1
            confidence += 0.15  # Манера говорения важна
        
        if situational_context:
            found_aspects += 1
            confidence += 0.15  # Ситуационный контекст важен
        
        if addressee:
            found_aspects += 1
            confidence += 0.2   # Адресат очень важен
        
        if location:
            found_aspects += 1
            confidence += 0.1   # Местоположение менее важно
        
        if physical_state:
            found_aspects += 1
            confidence += 0.1   # Физическое состояние менее важно
        
        if social_context:
            found_aspects += 1
            confidence += 0.1   # Социальный контекст менее важен
        
        # Нормализация по количеству найденных аспектов
        if found_aspects > 0:
            confidence = min(1.0, confidence)
        
        return confidence
    
    def analyze_context_quality(self, attribution: SpeechAttribution) -> Dict[str, Any]:
        """Анализ качества контекстной информации"""
        
        if not hasattr(attribution, 'metadata') or not attribution.metadata:
            return {'quality': 'no_context', 'score': 0.0}
        
        metadata = attribution.metadata
        quality_score = 0.0
        quality_aspects = []
        
        # Проверка наличия различных аспектов контекста
        context_aspects = [
            'emotional_context', 'manner_of_speaking', 'situational_context',
            'addressee', 'location', 'physical_state', 'social_context'
        ]
        
        for aspect in context_aspects:
            if metadata.get(aspect):
                quality_score += 1
                quality_aspects.append(aspect)
        
        # Нормализация оценки
        quality_score = quality_score / len(context_aspects)
        
        # Определение уровня качества
        if quality_score >= 0.7:
            quality_level = 'high'
        elif quality_score >= 0.4:
            quality_level = 'medium'
        elif quality_score >= 0.2:
            quality_level = 'low'
        else:
            quality_level = 'minimal'
        
        return {
            'quality': quality_level,
            'score': quality_score,
            'found_aspects': quality_aspects,
            'context_confidence': metadata.get('context_confidence', 0.0)
        }
