"""
Модуль извлечения коллективных сущностей для SpeechAnalyzer.
Извлечение коллективных сущностей как персонажей (семья, общество, народ и т.д.).
"""

import re
from typing import List, Optional, Dict, Any, Tuple, Set
from dataclasses import dataclass
import logging

# Импорты из существующих модулей
from ..core.models import Character


@dataclass
class CollectiveEntity:
    """Коллективная сущность"""
    name: str
    entity_type: str
    aliases: List[str]
    context_mentions: List[str]
    confidence: float
    first_mention_position: int
    total_mentions: int
    agency_indicators: List[str]


class CollectiveEntitiesExtractor:
    """Извлечение коллективных сущностей как персонажей"""
    
    def __init__(self):
        # Паттерны коллективных сущностей по категориям
        self.collective_patterns = {
            'family': {
                'entities': ['семья', 'родня', 'родственники', 'домашние', 'близкие', 
                           'родители', 'дети', 'братья', 'сестры', 'супруги'],
                'indicators': ['все', 'вся', 'наша', 'их', 'моя', 'твоя']
            },
            'society': {
                'entities': ['общество', 'люди', 'народ', 'толпа', 'публика', 'массы',
                           'граждане', 'население', 'жители', 'соседи', 'окружающие'],
                'indicators': ['все', 'многие', 'большинство', 'меньшинство']
            },
            'group': {
                'entities': ['компания', 'группа', 'команда', 'коллектив', 'товарищи',
                           'друзья', 'приятели', 'знакомые', 'гости', 'участники'],
                'indicators': ['наша', 'их', 'эта', 'та', 'вся']
            },
            'institution': {
                'entities': ['церковь', 'государство', 'власть', 'суд', 'правительство',
                           'администрация', 'управление', 'ведомство', 'служба'],
                'indicators': ['вся', 'вся', 'наша', 'местная', 'центральная']
            },
            'professional': {
                'entities': ['врачи', 'учителя', 'рабочие', 'крестьяне', 'дворяне',
                           'купцы', 'чиновники', 'военные', 'студенты', 'актеры'],
                'indicators': ['все', 'местные', 'наши', 'молодые', 'старые']
            },
            'location_based': {
                'entities': ['деревня', 'город', 'село', 'усадьба', 'имение', 'дом',
                           'квартал', 'район', 'округа', 'губерния'],
                'indicators': ['вся', 'весь', 'наша', 'их', 'эта', 'та']
            }
        }
        
        # Маркеры агентности - показатели того, что сущность действует
        self.agency_markers = [
            # Глаголы говорения
            r'(говорит|говорят|сказал[аи]?|произнес[лаи]?)',
            r'(шепчет|шепчут|кричит|кричат|воскликнул[аи]?)',
            
            # Глаголы действия
            r'(делает|делают|работает|работают|идет|идут)',
            r'(думает|думают|считает|считают|полагает|полагают)',
            
            # Глаголы эмоций
            r'(радуется|радуются|грустит|грустят|злится|злятся)',
            r'(удивляется|удивляются|боится|боятся)',
            
            # Глаголы решений
            r'(решает|решают|выбирает|выбирают|определяет|определяют)',
            r'(требует|требуют|просит|просят|настаивает|настаивают)'
        ]
        
        # Исключения - что НЕ является коллективной сущностью
        self.exclusion_patterns = [
            r'автор',
            r'читатель',
            r'повествователь',
            r'рассказчик',
            r'писатель'
        ]
        
        self.logger = logging.getLogger(__name__)
    
    async def extract_collective_entities(self, text: str) -> List[Character]:
        """
        Извлечение коллективных сущностей из текста
        
        Args:
            text: Исходный текст
            
        Returns:
            Список персонажей-коллективных сущностей
        """
        try:
            collective_characters = []
            found_entities = {}
            
            # Поиск коллективных сущностей по категориям
            for category, patterns in self.collective_patterns.items():
                entities = self._find_entities_by_category(text, category, patterns)
                
                for entity in entities:
                    # Избегаем дубликатов
                    if entity.name not in found_entities:
                        found_entities[entity.name] = entity
                    else:
                        # Объединяем информацию о дубликатах
                        existing = found_entities[entity.name]
                        existing.total_mentions += entity.total_mentions
                        existing.context_mentions.extend(entity.context_mentions)
                        existing.agency_indicators.extend(entity.agency_indicators)
                        existing.confidence = max(existing.confidence, entity.confidence)
            
            # Фильтрация и валидация
            validated_entities = self._validate_entities(list(found_entities.values()), text)
            
            # Преобразование в персонажей
            for entity in validated_entities:
                character = Character(
                    id=f"collective_{entity.name.lower().replace(' ', '_')}",
                    name=entity.name,
                    description=f"Коллективная сущность типа {entity.entity_type}",
                    source="collective_entities_extractor"
                )
                
                # Добавляем дополнительные данные в метаданные через прямое присвоение
                character.aliases = entity.aliases
                character.gender = 'collective'
                character.role = 'collective_entity'
                character.first_mention = entity.first_mention_position
                character.mention_count = entity.total_mentions
                character.is_collective = True
                character.metadata = {
                    'entity_type': entity.entity_type,
                    'confidence': entity.confidence,
                    'agency_indicators': entity.agency_indicators,
                    'context_mentions': entity.context_mentions[:5]  # Первые 5 упоминаний
                }
                
                collective_characters.append(character)
            
            self.logger.info(f"Извлечено {len(collective_characters)} коллективных сущностей")
            return collective_characters
            
        except Exception as e:
            self.logger.error(f"Ошибка при извлечении коллективных сущностей: {e}")
            return []
    
    def _find_entities_by_category(self, text: str, category: str, 
                                  patterns: Dict[str, List[str]]) -> List[CollectiveEntity]:
        """Поиск сущностей по конкретной категории"""
        entities = []
        
        for entity_name in patterns['entities']:
            # Поиск упоминаний сущности
            mentions = self._find_entity_mentions(text, entity_name, patterns['indicators'])
            
            if mentions:
                # Анализ агентности
                agency_indicators = self._detect_agency_markers(text, entity_name)
                
                # Поиск алиасов
                aliases = self._find_entity_aliases(text, entity_name, category)
                
                # Расчет уверенности
                confidence = self._calculate_entity_confidence(
                    entity_name, mentions, agency_indicators, category
                )
                
                if confidence > 0.85:  # Очень высокий порог для минимизации ложных срабатываний
                    entity = CollectiveEntity(
                        name=entity_name,
                        entity_type=category,
                        aliases=aliases,
                        context_mentions=[m['context'] for m in mentions],
                        confidence=confidence,
                        first_mention_position=mentions[0]['position'],
                        total_mentions=len(mentions),
                        agency_indicators=agency_indicators
                    )
                    
                    entities.append(entity)
        
        return entities
    
    def _find_entity_mentions(self, text: str, entity_name: str, 
                             indicators: List[str]) -> List[Dict[str, Any]]:
        """Поиск упоминаний сущности с контекстом"""
        mentions = []
        
        # Базовый поиск сущности
        base_pattern = rf'\b{re.escape(entity_name)}\b'
        
        for match in re.finditer(base_pattern, text, re.IGNORECASE):
            position = match.start()
            
            # Извлечение контекста
            context_start = max(0, position - 50)
            context_end = min(len(text), position + len(entity_name) + 50)
            context = text[context_start:context_end]
            
            mentions.append({
                'position': position,
                'context': context,
                'match_text': match.group(0)
            })
        
        # Поиск с индикаторами
        for indicator in indicators:
            pattern = rf'\b{re.escape(indicator)}\s+{re.escape(entity_name)}\b'
            
            for match in re.finditer(pattern, text, re.IGNORECASE):
                position = match.start()
                
                # Проверка на дубликат
                if not any(abs(m['position'] - position) < 10 for m in mentions):
                    context_start = max(0, position - 50)
                    context_end = min(len(text), position + len(match.group(0)) + 50)
                    context = text[context_start:context_end]
                    
                    mentions.append({
                        'position': position,
                        'context': context,
                        'match_text': match.group(0),
                        'with_indicator': indicator
                    })
        
        return mentions
    
    def _detect_agency_markers(self, text: str, entity_name: str) -> List[str]:
        """Поиск маркеров агентности для сущности"""
        agency_indicators = []
        
        # Поиск в окрестности упоминаний сущности
        entity_pattern = rf'\b{re.escape(entity_name)}\b'
        
        for match in re.finditer(entity_pattern, text, re.IGNORECASE):
            position = match.start()
            
            # Анализ контекста до и после упоминания
            context_before = text[max(0, position - 100):position]
            context_after = text[position + len(entity_name):position + len(entity_name) + 100]
            
            full_context = context_before + ' ' + entity_name + ' ' + context_after
            
            # Поиск маркеров агентности
            for marker_pattern in self.agency_markers:
                if re.search(marker_pattern, full_context, re.IGNORECASE):
                    # Извлечение конкретного маркера
                    marker_match = re.search(marker_pattern, full_context, re.IGNORECASE)
                    if marker_match:
                        agency_indicators.append(marker_match.group(1))
        
        return list(set(agency_indicators))  # Удаление дубликатов
    
    def _find_entity_aliases(self, text: str, entity_name: str, category: str) -> List[str]:
        """Поиск алиасов для сущности"""
        aliases = []
        
        # Категориальные алиасы
        category_aliases = {
            'family': ['родные', 'семейство', 'домочадцы'],
            'society': ['народ', 'люди', 'общественность'],
            'group': ['компания', 'товарищество', 'братство'],
            'institution': ['власти', 'начальство', 'руководство'],
            'professional': ['коллеги', 'сослуживцы', 'товарищи по работе'],
            'location_based': ['местные', 'жители', 'население']
        }
        
        potential_aliases = category_aliases.get(category, [])
        
        # Проверка наличия алиасов в тексте
        for alias in potential_aliases:
            if re.search(rf'\b{re.escape(alias)}\b', text, re.IGNORECASE):
                aliases.append(alias)
        
        # Поиск контекстуальных алиасов
        entity_mentions = re.finditer(rf'\b{re.escape(entity_name)}\b', text, re.IGNORECASE)
        
        for mention in entity_mentions:
            position = mention.start()
            context = text[max(0, position - 100):position + 100]
            
            # Поиск местоимений и указательных слов
            pronouns = ['они', 'их', 'им', 'ими', 'эти', 'те', 'такие']
            for pronoun in pronouns:
                if re.search(rf'\b{re.escape(pronoun)}\b', context, re.IGNORECASE):
                    if pronoun not in aliases:
                        aliases.append(pronoun)
        
        return aliases
    
    def _calculate_entity_confidence(self, entity_name: str, mentions: List[Dict[str, Any]], 
                                   agency_indicators: List[str], category: str) -> float:
        """Расчет уверенности в коллективной сущности"""
        
        confidence = 0.3  # Базовая уверенность
        
        # Бонус за количество упоминаний
        mention_count = len(mentions)
        if mention_count >= 3:
            confidence += 0.2
        elif mention_count >= 2:
            confidence += 0.1
        
        # Бонус за маркеры агентности
        if agency_indicators:
            confidence += min(0.3, len(agency_indicators) * 0.1)
        
        # Бонус за упоминания с индикаторами
        indicator_mentions = sum(1 for m in mentions if 'with_indicator' in m)
        if indicator_mentions > 0:
            confidence += min(0.2, indicator_mentions * 0.1)
        
        # Бонус за категорию (некоторые категории более надежны)
        category_bonuses = {
            'family': 0.1,
            'society': 0.15,
            'institution': 0.2,
            'professional': 0.1,
            'group': 0.05,
            'location_based': 0.1
        }
        confidence += category_bonuses.get(category, 0)
        
        # Штраф за слишком общие названия
        generic_names = ['люди', 'все', 'многие', 'другие']
        if entity_name.lower() in generic_names:
            confidence -= 0.15
        
        return max(0.0, min(1.0, confidence))
    
    def _validate_entities(self, entities: List[CollectiveEntity], text: str) -> List[CollectiveEntity]:
        """Валидация и фильтрация коллективных сущностей"""
        
        validated = []
        
        for entity in entities:
            # Проверка на исключения
            if any(exclusion in entity.name.lower() for exclusion in self.exclusion_patterns):
                continue
            
            # Проверка минимальной уверенности
            if entity.confidence < 0.85:
                continue
            
            # Проверка минимального количества упоминаний
            if entity.total_mentions < 5:  # Требуем минимум 5 упоминаний
                continue
            
            # Проверка на наличие агентности (обязательно для коллективных сущностей)
            if not entity.agency_indicators:
                continue
            
            validated.append(entity)
        
        return validated
    
    def _classify_collective_type(self, entity_name: str, context: str) -> str:
        """Классификация типа коллективной сущности"""
        
        entity_lower = entity_name.lower()
        context_lower = context.lower()
        
        # Семейные сущности
        family_keywords = ['семья', 'родня', 'родственники', 'домашние', 'родители', 'дети']
        if any(keyword in entity_lower for keyword in family_keywords):
            return 'family'
        
        # Общественные сущности
        society_keywords = ['общество', 'народ', 'люди', 'граждане', 'население']
        if any(keyword in entity_lower for keyword in society_keywords):
            return 'society'
        
        # Институциональные сущности
        institution_keywords = ['государство', 'власть', 'правительство', 'церковь', 'суд']
        if any(keyword in entity_lower for keyword in institution_keywords):
            return 'institution'
        
        # Профессиональные группы
        professional_keywords = ['врачи', 'учителя', 'рабочие', 'крестьяне', 'дворяне']
        if any(keyword in entity_lower for keyword in professional_keywords):
            return 'professional'
        
        # Групповые сущности
        group_keywords = ['компания', 'группа', 'команда', 'товарищи', 'друзья']
        if any(keyword in entity_lower for keyword in group_keywords):
            return 'group'
        
        # Локационные сущности
        location_keywords = ['деревня', 'город', 'село', 'усадьба', 'дом']
        if any(keyword in entity_lower for keyword in location_keywords):
            return 'location_based'
        
        return 'general'
