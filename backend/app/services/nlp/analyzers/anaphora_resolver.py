"""
Модуль анафорического разрешения для SpeechAnalyzer.
Разрешение анафор - связывание местоимений с персонажами.
"""

import re
from typing import List, Optional, Dict, Any, Tuple
from dataclasses import dataclass
import logging

# Импорты из существующих модулей
from ..core.models import Character, SpeechAttribution


@dataclass
class PronounContext:
    """Контекст местоимения для анализа"""
    pronoun: str
    position: int
    gender: str
    number: str
    case: str
    context_before: str
    context_after: str


class AnaphoraResolver:
    """Разрешение анафор - связывание местоимений с персонажами"""
    
    def __init__(self, natasha_analyzer=None):
        self.natasha = natasha_analyzer
        
        # Паттерны местоимений по родам и числам
        self.pronoun_patterns = {
            'masculine_singular': {
                'nominative': ['он'],
                'genitive': ['его', 'него'],
                'dative': ['ему', 'нему'],
                'accusative': ['его', 'него'],
                'instrumental': ['им', 'ним'],
                'prepositional': ['нём', 'нем']
            },
            'feminine_singular': {
                'nominative': ['она'],
                'genitive': ['её', 'неё', 'ее', 'нее'],
                'dative': ['ей', 'ней'],
                'accusative': ['её', 'неё', 'ее', 'нее'],
                'instrumental': ['ею', 'нею', 'ей', 'ней'],
                'prepositional': ['ней']
            },
            'neuter_singular': {
                'nominative': ['оно'],
                'genitive': ['его', 'него'],
                'dative': ['ему', 'нему'],
                'accusative': ['его', 'него'],
                'instrumental': ['им', 'ним'],
                'prepositional': ['нём', 'нем']
            },
            'plural': {
                'nominative': ['они'],
                'genitive': ['их', 'них'],
                'dative': ['им', 'ним'],
                'accusative': ['их', 'них'],
                'instrumental': ['ими', 'ними'],
                'prepositional': ['них']
            }
        }
        
        # Маркеры речи для поиска контекста
        self.speech_markers = [
            r'сказал', r'говорил', r'произнес', r'воскликнул',
            r'шепнул', r'крикнул', r'ответил', r'спросил',
            r'заметил', r'добавил', r'продолжил'
        ]
        
        # Расстояние поиска персонажа (в символах)
        self.search_distance = 200
        
        self.logger = logging.getLogger(__name__)
    
    async def resolve_pronouns(self, text: str, characters: List[Character], 
                              speech_attributions: List[SpeechAttribution]) -> List[SpeechAttribution]:
        """
        Основной метод разрешения местоимений
        
        Args:
            text: Исходный текст
            characters: Список персонажей
            speech_attributions: Существующие атрибуции речи
            
        Returns:
            Список новых атрибуций речи с разрешенными местоимениями
        """
        try:
            new_attributions = []
            
            # Поиск всех местоимений в тексте
            pronoun_contexts = self._find_pronoun_contexts(text)
            
            for pronoun_context in pronoun_contexts:
                # Поиск ближайшего подходящего персонажа
                character = self._find_nearest_character(
                    pronoun_context, characters, text
                )
                
                if character:
                    # Поиск речи, связанной с этим местоимением
                    speech_text = self._extract_speech_for_pronoun(
                        pronoun_context, text
                    )
                    
                    if speech_text:
                        # Создание новой атрибуции
                        attribution = SpeechAttribution(
                            character_id=character.id,
                            text=speech_text,
                            confidence=self._calculate_confidence(
                                pronoun_context, character, text
                            ),
                            context=pronoun_context.context_before + pronoun_context.pronoun + pronoun_context.context_after,
                            character_name=character.name,
                            position=pronoun_context.position,
                            metadata={
                                'pronoun': pronoun_context.pronoun,
                                'resolution_method': 'anaphora',
                                'speech_type': 'pronoun_resolved',
                                'gender_match': pronoun_context.gender,
                                'distance_to_character': self._calculate_distance(
                                    pronoun_context.position, character, text
                                )
                            }
                        )
                        
                        new_attributions.append(attribution)
            
            self.logger.info(f"Разрешено {len(new_attributions)} анафор")
            return new_attributions
            
        except Exception as e:
            self.logger.error(f"Ошибка при разрешении анафор: {e}")
            return []
    
    def _find_pronoun_contexts(self, text: str) -> List[PronounContext]:
        """Поиск всех местоимений в тексте с контекстом"""
        contexts = []
        
        # Создание единого паттерна для всех местоимений
        all_pronouns = []
        gender_map = {}
        
        for gender, cases in self.pronoun_patterns.items():
            for case, pronouns in cases.items():
                for pronoun in pronouns:
                    all_pronouns.append(pronoun)
                    gender_map[pronoun] = {
                        'gender': gender,
                        'case': case
                    }
        
        # Поиск местоимений в тексте
        pattern = r'\b(' + '|'.join(re.escape(p) for p in all_pronouns) + r')\b'
        
        for match in re.finditer(pattern, text, re.IGNORECASE):
            pronoun = match.group(1).lower()
            position = match.start()
            
            # Извлечение контекста
            context_start = max(0, position - 50)
            context_end = min(len(text), position + 50)
            
            context_before = text[context_start:position]
            context_after = text[position + len(pronoun):context_end]
            
            # Определение характеристик местоимения
            pronoun_info = gender_map.get(pronoun, {})
            
            context = PronounContext(
                pronoun=pronoun,
                position=position,
                gender=pronoun_info.get('gender', 'unknown'),
                number='singular' if 'singular' in pronoun_info.get('gender', '') else 'plural',
                case=pronoun_info.get('case', 'unknown'),
                context_before=context_before,
                context_after=context_after
            )
            
            contexts.append(context)
        
        return contexts
    
    def _find_nearest_character(self, pronoun_context: PronounContext, 
                               characters: List[Character], text: str) -> Optional[Character]:
        """Поиск ближайшего персонажа подходящего пола"""
        
        # Определение области поиска
        search_start = max(0, pronoun_context.position - self.search_distance)
        search_end = min(len(text), pronoun_context.position + self.search_distance)
        search_area = text[search_start:search_end]
        
        candidates = []
        
        for character in characters:
            # Поиск упоминаний персонажа в области поиска
            character_mentions = self._find_character_mentions(character, search_area)
            
            for mention_pos in character_mentions:
                # Расчет расстояния до местоимения
                actual_pos = search_start + mention_pos
                distance = abs(actual_pos - pronoun_context.position)
                
                # Проверка грамматического согласования
                agreement_score = self._analyze_grammatical_agreement(
                    pronoun_context, character
                )
                
                if agreement_score > 0.5:  # Порог согласования
                    candidates.append({
                        'character': character,
                        'distance': distance,
                        'agreement_score': agreement_score,
                        'mention_position': actual_pos
                    })
        
        if not candidates:
            return None
        
        # Сортировка по комбинированному скору (близость + согласование)
        candidates.sort(key=lambda x: x['distance'] / (x['agreement_score'] * 100))
        
        return candidates[0]['character']
    
    def _find_character_mentions(self, character: Character, text: str) -> List[int]:
        """Поиск упоминаний персонажа в тексте"""
        mentions = []
        
        # Поиск по основному имени
        for match in re.finditer(re.escape(character.name), text, re.IGNORECASE):
            mentions.append(match.start())
        
        # Поиск по алиасам
        if hasattr(character, 'aliases') and character.aliases:
            for alias in character.aliases:
                for match in re.finditer(re.escape(alias), text, re.IGNORECASE):
                    mentions.append(match.start())
        
        return mentions
    
    def _analyze_grammatical_agreement(self, pronoun_context: PronounContext, 
                                     character: Character) -> float:
        """Анализ грамматического согласования местоимения и персонажа"""
        
        # Базовый скор
        score = 0.5
        
        # Проверка рода (если известен пол персонажа)
        if hasattr(character, 'gender') and character.gender:
            character_gender = character.gender.lower()
            pronoun_gender = pronoun_context.gender
            
            if character_gender == 'male' and 'masculine' in pronoun_gender:
                score += 0.4
            elif character_gender == 'female' and 'feminine' in pronoun_gender:
                score += 0.4
            elif character_gender in ['unknown', 'other'] and 'neuter' in pronoun_gender:
                score += 0.2
            else:
                score -= 0.3  # Несоответствие рода
        
        # Проверка числа (единственное/множественное)
        if hasattr(character, 'is_collective') and character.is_collective:
            if pronoun_context.number == 'plural':
                score += 0.2
        else:
            if pronoun_context.number == 'singular':
                score += 0.1
        
        return max(0.0, min(1.0, score))
    
    def _extract_speech_for_pronoun(self, pronoun_context: PronounContext, 
                                   text: str) -> Optional[str]:
        """Извлечение речи, связанной с местоимением"""
        
        # Поиск речевых маркеров рядом с местоимением
        context_area = pronoun_context.context_before + pronoun_context.pronoun + pronoun_context.context_after
        
        for marker in self.speech_markers:
            pattern = rf'{re.escape(pronoun_context.pronoun)}\s+{marker}'
            if re.search(pattern, context_area, re.IGNORECASE):
                # Поиск речи после маркера
                speech_start = pronoun_context.position + len(pronoun_context.pronoun)
                speech_area = text[speech_start:speech_start + 200]
                
                # Поиск кавычек или других маркеров прямой речи
                speech_patterns = [
                    r'[«"](.*?)[»"]',  # Кавычки
                    r':\s*—\s*(.*?)(?:\.|!|\?)',  # Тире после двоеточия
                    r':\s*(.*?)(?:\.|!|\?)'  # Просто после двоеточия
                ]
                
                for pattern in speech_patterns:
                    match = re.search(pattern, speech_area)
                    if match:
                        return match.group(1).strip()
        
        return None
    
    def _calculate_confidence(self, pronoun_context: PronounContext, 
                            character: Character, text: str) -> float:
        """Расчет уверенности в разрешении анафоры"""
        
        confidence = 0.5  # Базовая уверенность
        
        # Грамматическое согласование
        agreement_score = self._analyze_grammatical_agreement(pronoun_context, character)
        confidence += agreement_score * 0.3
        
        # Близость к персонажу
        distance = self._calculate_distance(pronoun_context.position, character, text)
        if distance < 50:
            confidence += 0.2
        elif distance < 100:
            confidence += 0.1
        
        # Наличие речевых маркеров
        if any(marker in pronoun_context.context_after.lower() 
               for marker in ['сказал', 'говорил', 'произнес']):
            confidence += 0.2
        
        return max(0.0, min(1.0, confidence))
    
    def _calculate_distance(self, pronoun_position: int, character: Character, text: str) -> int:
        """Расчет расстояния от местоимения до ближайшего упоминания персонажа"""
        
        # Поиск ближайшего упоминания персонажа
        search_start = max(0, pronoun_position - self.search_distance)
        search_end = min(len(text), pronoun_position + self.search_distance)
        search_area = text[search_start:search_end]
        
        mentions = self._find_character_mentions(character, search_area)
        
        if not mentions:
            return self.search_distance
        
        # Поиск ближайшего упоминания
        min_distance = self.search_distance
        for mention_pos in mentions:
            actual_pos = search_start + mention_pos
            distance = abs(actual_pos - pronoun_position)
            min_distance = min(min_distance, distance)
        
        return min_distance
