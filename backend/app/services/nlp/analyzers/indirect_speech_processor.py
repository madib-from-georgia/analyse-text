"""
Модуль обработки косвенной речи для SpeechAnalyzer.
Обработка косвенной речи - пересказ слов персонажей.
"""

import re
from typing import List, Optional, Dict, Any, Tuple
from dataclasses import dataclass
import logging

# Импорты из существующих модулей
from ..core.models import Character, SpeechAttribution


@dataclass
class IndirectSpeechContext:
    """Контекст косвенной речи для анализа"""
    original_text: str
    reconstructed_speech: str
    speaker_name: str
    reporter_name: str
    position: int
    confidence: float
    speech_verb: str
    context_before: str
    context_after: str


class IndirectSpeechProcessor:
    """Обработка косвенной речи - пересказ слов персонажей"""
    
    def __init__(self):
        # Маркеры косвенной речи с глаголами говорения
        self.indirect_markers = [
            # Основные глаголы говорения
            r'рассказал[а]?\s+(\w+)',
            r'поведал[а]?\s+(\w+)',
            r'сообщил[а]?\s+(\w+)',
            r'объяснил[а]?\s+(\w+)',
            r'пересказал[а]?\s+(\w+)',
            r'передал[а]?\s+(\w+)',
            
            # Глаголы с оттенками
            r'признался\s+(\w+)',
            r'призналась\s+(\w+)',
            r'жаловался\s+(\w+)',
            r'жаловалась\s+(\w+)',
            r'хвастался\s+(\w+)',
            r'хвасталась\s+(\w+)',
            r'утверждал[а]?\s+(\w+)',
            r'заявил[а]?\s+(\w+)',
            r'уверял[а]?\s+(\w+)',
            
            # Вопросительные формы
            r'спросил[а]?\s+(\w+)',
            r'поинтересовался\s+(\w+)',
            r'поинтересовалась\s+(\w+)',
            r'выяснил[а]?\s+(\w+)',
            
            # Эмоциональные формы
            r'воскликнул[а]?\s+(\w+)',
            r'вскричал[а]?\s+(\w+)',
            r'прошептал[а]?\s+(\w+)',
            r'прокричал[а]?\s+(\w+)'
        ]
        
        # Паттерны для извлечения косвенной речи
        self.indirect_patterns = [
            # Классическая косвенная речь с "что"
            r'(\w+)\s+(сказал[а]?|рассказал[а]?|сообщил[а]?|объяснил[а]?)\s*[,:]?\s*что\s+([^.!?]{10,300}[.!?])',
            
            # Косвенная речь с дательным падежом
            r'(\w+)\s+(рассказал[а]?|поведал[а]?|сообщил[а]?)\s+(\w+)[,:]?\s*что\s+([^.!?]{10,300}[.!?])',
            
            # Косвенные вопросы
            r'(\w+)\s+(спросил[а]?|поинтересовался|поинтересовалась)\s*[,:]?\s*(как|что|где|когда|почему|зачем)\s+([^.!?]{10,300}[.!?])',
            
            # Косвенная речь с инфинитивом
            r'(\w+)\s+(просил[а]?|требовал[а]?|приказал[а]?)\s+(\w+)\s+(не\s+)?([а-я]+ть|[а-я]+ти)\s+([^.!?]{10,200}[.!?])',
            
            # Пересказ с "о том, что"
            r'(\w+)\s+(рассказал[а]?|поведал[а]?)\s+о\s+том[,:]?\s*что\s+([^.!?]{10,300}[.!?])',
            
            # Утверждения и заявления
            r'(\w+)\s+(утверждал[а]?|заявил[а]?|уверял[а]?)[,:]?\s*что\s+([^.!?]{10,300}[.!?])',
            
            # Эмоциональные высказывания
            r'(\w+)\s+(жаловался|жаловалась|хвастался|хвасталась)[,:]?\s*что\s+([^.!?]{10,300}[.!?])',
            
            # Признания
            r'(\w+)\s+(признался|призналась)[,:]?\s*что\s+([^.!?]{10,300}[.!?])'
        ]
        
        # Слова-связки для косвенной речи
        self.connectors = [
            'что', 'как', 'где', 'когда', 'почему', 'зачем',
            'о том что', 'о том как', 'насчет того что'
        ]
        
        # Маркеры для реконструкции прямой речи
        self.reconstruction_rules = {
            'что': lambda text: f'"{text}"',
            'как': lambda text: f'"{text}"',
            'где': lambda text: f'"{text}"',
            'когда': lambda text: f'"{text}"',
            'почему': lambda text: f'"{text}"',
            'зачем': lambda text: f'"{text}"'
        }
        
        # Исключения - что НЕ является косвенной речью
        self.exclusion_patterns = [
            r'автор\s+(рассказывает|сообщает)',
            r'повествователь\s+(говорит|рассказывает)',
            r'в\s+тексте\s+(сказано|написано)',
            r'известно\s+что',
            r'понятно\s+что',
            r'очевидно\s+что'
        ]
        
        self.logger = logging.getLogger(__name__)
    
    async def extract_indirect_speech(self, text: str, characters: List[Character]) -> List[SpeechAttribution]:
        """
        Извлечение косвенной речи из текста
        
        Args:
            text: Исходный текст
            characters: Список персонажей
            
        Returns:
            Список атрибуций косвенной речи
        """
        try:
            indirect_speech_attributions = []
            
            # Создание карты персонажей для быстрого поиска
            character_map = self._create_character_map(characters)
            
            # Поиск косвенной речи по различным паттернам
            indirect_contexts = []
            
            # Извлечение по всем паттернам
            for pattern in self.indirect_patterns:
                indirect_contexts.extend(
                    self._extract_by_pattern(pattern, text, character_map)
                )
            
            # Фильтрация и валидация
            validated_contexts = self._validate_indirect_speech(indirect_contexts, text)
            
            # Создание атрибуций
            for context in validated_contexts:
                attribution = SpeechAttribution(
                    character_id=f"char_{context.speaker_name.lower()}",
                    character_name=context.speaker_name,
                    text=context.reconstructed_speech,
                    position=context.position,
                    confidence=context.confidence,
                    
                    metadata={
                        'original_indirect_text': context.original_text,
                        'reporter': context.reporter_name,
                        'speech_verb': context.speech_verb,
                        'extraction_method': 'indirect_speech_processor',
                        'reconstruction_quality': self._assess_reconstruction_quality(context)
                    }
                )
                
                indirect_speech_attributions.append(attribution)
            
            # Дедупликация
            indirect_speech_attributions = self._deduplicate_indirect_speech(indirect_speech_attributions)
            
            self.logger.info(f"Извлечено {len(indirect_speech_attributions)} косвенных речей")
            return indirect_speech_attributions
            
        except Exception as e:
            self.logger.error(f"Ошибка при извлечении косвенной речи: {e}")
            return []
    
    def _create_character_map(self, characters: List[Character]) -> Dict[str, Character]:
        """Создание карты персонажей для быстрого поиска"""
        character_map = {}
        
        for character in characters:
            # Основное имя
            character_map[character.name.lower()] = character
            
            # Алиасы
            if hasattr(character, 'aliases') and character.aliases:
                for alias in character.aliases:
                    character_map[alias.lower()] = character
        
        return character_map
    
    def _extract_by_pattern(self, pattern: str, text: str, 
                           character_map: Dict[str, Character]) -> List[IndirectSpeechContext]:
        """Извлечение косвенной речи по конкретному паттерну"""
        contexts = []
        
        for match in re.finditer(pattern, text, re.IGNORECASE):
            groups = match.groups()
            
            if len(groups) < 3:
                continue
            
            # Определение ролей в зависимости от паттерна
            speaker_name = groups[0]
            speech_verb = groups[1] if len(groups) > 1 else 'сказал'
            
            # Поиск текста косвенной речи (обычно последняя группа)
            indirect_text = groups[-1]
            
            # Поиск получателя (если есть)
            reporter_name = None
            if len(groups) > 3 and groups[2] and groups[2] != indirect_text:
                reporter_name = groups[2]
            
            # Проверка персонажей
            speaker = character_map.get(speaker_name.lower())
            if not speaker:
                continue
            
            # Проверка валидности косвенной речи
            if not self._is_valid_indirect_speech(indirect_text):
                continue
            
            # Реконструкция прямой речи
            reconstructed = self._reconstruct_direct_speech(indirect_text, speech_verb)
            
            # Расчет уверенности
            confidence = self._calculate_indirect_confidence(
                indirect_text, speaker, speech_verb, match.group(0)
            )
            
            context = IndirectSpeechContext(
                original_text=indirect_text,
                reconstructed_speech=reconstructed,
                speaker_name=speaker.name,
                reporter_name=reporter_name,
                position=match.start(),
                confidence=confidence,
                speech_verb=speech_verb,
                context_before=text[max(0, match.start() - 50):match.start()],
                context_after=text[match.end():match.end() + 50]
            )
            
            contexts.append(context)
        
        return contexts
    
    def _is_valid_indirect_speech(self, text: str) -> bool:
        """Проверка валидности косвенной речи"""
        
        # Проверка на исключения
        for exclusion in self.exclusion_patterns:
            if re.search(exclusion, text, re.IGNORECASE):
                return False
        
        # Минимальная длина
        if len(text.strip()) < 10:
            return False
        
        # Проверка на наличие осмысленного содержания
        if re.match(r'^[^\w]*$', text):  # Только знаки препинания
            return False
        
        # Проверка на слишком общие фразы
        generic_phrases = [
            'все хорошо', 'все плохо', 'не знаю', 'может быть',
            'наверное', 'конечно', 'да', 'нет'
        ]
        
        if text.strip().lower() in generic_phrases:
            return False
        
        return True
    
    def _reconstruct_direct_speech(self, indirect_text: str, speech_verb: str = '') -> str:
        """Попытка реконструкции прямой речи из косвенной"""
        
        # Базовая реконструкция - добавление кавычек
        reconstructed = indirect_text.strip()
        
        # Удаление союзов в начале
        conjunctions = ['что', 'как', 'где', 'когда', 'почему', 'зачем']
        for conj in conjunctions:
            if reconstructed.lower().startswith(conj + ' '):
                reconstructed = reconstructed[len(conj):].strip()
                break
        
        # Преобразование местоимений (базовое)
        pronoun_replacements = {
            r'\bон\b': 'я',
            r'\bона\b': 'я',
            r'\bего\b': 'меня',
            r'\bее\b': 'меня',
            r'\bему\b': 'мне',
            r'\bей\b': 'мне',
            r'\bим\b': 'мной',
            r'\bею\b': 'мной'
        }
        
        for pattern, replacement in pronoun_replacements.items():
            reconstructed = re.sub(pattern, replacement, reconstructed, flags=re.IGNORECASE)
        
        # Преобразование времен глаголов (упрощенное)
        if speech_verb in ['сказал', 'сказала', 'говорил', 'говорила']:
            # Попытка преобразования прошедшего времени в настоящее
            verb_replacements = {
                r'был\b': 'есть',
                r'была\b': 'есть',
                r'были\b': 'есть',
                r'делал\b': 'делаю',
                r'делала\b': 'делаю',
                r'думал\b': 'думаю',
                r'думала\b': 'думаю'
            }
            
            for pattern, replacement in verb_replacements.items():
                reconstructed = re.sub(pattern, replacement, reconstructed, flags=re.IGNORECASE)
        
        # Добавление кавычек
        if not reconstructed.startswith('"') and not reconstructed.startswith('«'):
            reconstructed = f'«{reconstructed}»'
        
        return reconstructed
    
    def _calculate_indirect_confidence(self, indirect_text: str, speaker: Character, 
                                     speech_verb: str, full_context: str) -> float:
        """Расчет уверенности в извлечении косвенной речи"""
        
        confidence = 0.4  # Базовая уверенность (ниже чем у прямой речи)
        
        # Бонус за четкие маркеры косвенной речи
        clear_markers = ['что', 'как', 'где', 'когда', 'почему', 'зачем']
        if any(marker in full_context.lower() for marker in clear_markers):
            confidence += 0.2
        
        # Бонус за глаголы говорения
        strong_verbs = ['сказал', 'рассказал', 'сообщил', 'объяснил', 'заявил']
        if any(verb in speech_verb.lower() for verb in strong_verbs):
            confidence += 0.15
        
        # Бонус за длину текста (оптимальная длина 20-150 символов)
        text_length = len(indirect_text)
        if 20 <= text_length <= 150:
            confidence += 0.1
        elif text_length > 150:
            confidence += 0.05
        
        # Бонус за наличие конкретной информации
        concrete_indicators = [
            r'\d+',  # Числа
            r'[А-Я][а-я]+',  # Имена собственные
            r'вчера|сегодня|завтра',  # Временные указатели
            r'здесь|там|тут'  # Пространственные указатели
        ]
        
        for indicator in concrete_indicators:
            if re.search(indicator, indirect_text):
                confidence += 0.05
                break
        
        # Штраф за слишком общие фразы
        if len(indirect_text.split()) < 3:
            confidence -= 0.1
        
        # Штраф за отсутствие глаголов
        if not re.search(r'[а-я]+л[а]?\b|[а-я]+т\b|[а-я]+ет\b', indirect_text, re.IGNORECASE):
            confidence -= 0.05
        
        return max(0.0, min(1.0, confidence))
    
    def _assess_reconstruction_quality(self, context: IndirectSpeechContext) -> str:
        """Оценка качества реконструкции прямой речи"""
        
        score = 0
        
        # Наличие кавычек в реконструкции
        if context.reconstructed_speech.startswith('«') or context.reconstructed_speech.startswith('"'):
            score += 1
        
        # Длина реконструированного текста
        if len(context.reconstructed_speech) > len(context.original_text):
            score += 1
        
        # Наличие личных местоимений в реконструкции
        personal_pronouns = ['я', 'мне', 'меня', 'мой', 'моя']
        if any(pronoun in context.reconstructed_speech.lower() for pronoun in personal_pronouns):
            score += 1
        
        # Качество глагола говорения
        strong_verbs = ['сказал', 'рассказал', 'объяснил', 'заявил']
        if any(verb in context.speech_verb.lower() for verb in strong_verbs):
            score += 1
        
        if score >= 3:
            return 'high'
        elif score >= 2:
            return 'medium'
        else:
            return 'low'
    
    def _validate_indirect_speech(self, contexts: List[IndirectSpeechContext], 
                                 text: str) -> List[IndirectSpeechContext]:
        """Валидация и фильтрация косвенной речи"""
        
        validated = []
        
        for context in contexts:
            # Проверка минимальной уверенности
            if context.confidence < 0.3:
                continue
            
            # Проверка на дубликаты по позиции
            if any(abs(v.position - context.position) < 15 for v in validated):
                continue
            
            # Проверка валидности косвенной речи
            if not self._is_valid_indirect_speech(context.original_text):
                continue
            
            validated.append(context)
        
        return validated
    
    def _deduplicate_indirect_speech(self, attributions: List[SpeechAttribution]) -> List[SpeechAttribution]:
        """Дедупликация косвенной речи"""
        
        if not attributions:
            return []
        
        # Сортировка по позиции
        attributions.sort(key=lambda x: x.position)
        
        deduplicated = []
        
        for attribution in attributions:
            # Проверка на дубликаты
            is_duplicate = False
            
            for existing in deduplicated:
                # Проверка по позиции
                if abs(existing.position - attribution.position) < 25:
                    is_duplicate = True
                    break
                
                # Проверка по оригинальному тексту
                if hasattr(attribution, 'metadata') and hasattr(existing, 'metadata'):
                    orig1 = attribution.metadata.get('original_indirect_text', '')
                    orig2 = existing.metadata.get('original_indirect_text', '')
                    
                    if orig1 and orig2:
                        similarity = self._calculate_text_similarity(orig1, orig2)
                        if similarity > 0.8:
                            is_duplicate = True
                            break
            
            if not is_duplicate:
                deduplicated.append(attribution)
        
        return deduplicated
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Расчет схожести текстов"""
        
        # Простая метрика на основе общих слов
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0.0
