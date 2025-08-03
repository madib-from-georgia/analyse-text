"""
Модуль извлечения неантропоморфных агентов для SpeechAnalyzer.
Извлечение неантропоморфных агентов как действующих лиц (природа, абстракции, объекты).
"""

import re
from typing import List, Optional, Dict, Any, Tuple, Set
from dataclasses import dataclass
import logging

# Импорты из существующих модулей
from ..core.models import Character


@dataclass
class NonHumanAgent:
    """Неантропоморфный агент"""
    name: str
    agent_type: str
    aliases: List[str]
    agency_actions: List[str]
    personification_markers: List[str]
    confidence: float
    first_mention_position: int
    total_mentions: int
    context_examples: List[str]


class NonHumanAgentsExtractor:
    """Извлечение неантропоморфных агентов как действующих лиц"""
    
    def __init__(self):
        # Паттерны неантропоморфных агентов по категориям
        self.agent_patterns = {
            'nature': {
                'entities': [
                    'природа', 'ветер', 'дождь', 'солнце', 'море', 'лес', 'река',
                    'земля', 'небо', 'звезды', 'луна', 'туман', 'снег', 'гроза',
                    'весна', 'лето', 'осень', 'зима', 'утро', 'вечер', 'ночь',
                    'заря', 'рассвет', 'закат', 'тишина', 'мороз', 'жара'
                ],
                'actions': [
                    'шепчет', 'говорит', 'поет', 'плачет', 'смеется', 'дышит',
                    'зовет', 'манит', 'обнимает', 'ласкает', 'гневается'
                ]
            },
            'abstract': {
                'entities': [
                    'судьба', 'время', 'история', 'любовь', 'смерть', 'жизнь',
                    'счастье', 'горе', 'радость', 'печаль', 'тоска', 'страх',
                    'надежда', 'вера', 'совесть', 'душа', 'сердце', 'разум',
                    'память', 'мечта', 'желание', 'страсть', 'ревность'
                ],
                'actions': [
                    'говорит', 'шепчет', 'кричит', 'зовет', 'требует', 'велит',
                    'подсказывает', 'мучает', 'терзает', 'утешает', 'обманывает'
                ]
            },
            'location': {
                'entities': [
                    'город', 'дом', 'деревня', 'усадьба', 'сад', 'парк', 'комната',
                    'улица', 'дорога', 'мост', 'церковь', 'театр', 'кладбище',
                    'больница', 'школа', 'университет', 'завод', 'фабрика'
                ],
                'actions': [
                    'помнит', 'хранит', 'рассказывает', 'свидетельствует',
                    'молчит', 'говорит', 'шепчет', 'зовет', 'встречает'
                ]
            },
            'object': {
                'entities': [
                    'письмо', 'книга', 'портрет', 'музыка', 'песня', 'мелодия',
                    'картина', 'фотография', 'зеркало', 'часы', 'колокол',
                    'инструмент', 'машина', 'поезд', 'корабль', 'автомобиль'
                ],
                'actions': [
                    'говорит', 'рассказывает', 'поет', 'звучит', 'молчит',
                    'отражает', 'показывает', 'напоминает', 'зовет'
                ]
            },
            'temporal': {
                'entities': [
                    'прошлое', 'настоящее', 'будущее', 'детство', 'юность',
                    'старость', 'молодость', 'годы', 'дни', 'часы', 'минуты',
                    'мгновения', 'эпоха', 'век', 'столетие'
                ],
                'actions': [
                    'говорит', 'шепчет', 'напоминает', 'зовет', 'уходит',
                    'возвращается', 'учит', 'предупреждает'
                ]
            }
        }
        
        # Маркеры персонификации - показатели того, что неживое действует как живое
        self.personification_markers = [
            # Прямые маркеры речи
            r'(говорит|говорят|сказал[аои]?|произнес[лаои]?|шепчет|шепчут)',
            r'(кричит|кричат|воскликнул[аои]?|прошептал[аои]?)',
            
            # Эмоциональные действия
            r'(смеется|смеются|плачет|плачут|грустит|грустят|радуется|радуются)',
            r'(сердится|сердятся|гневается|гневаются|ласкает|ласкают)',
            
            # Ментальные действия
            r'(думает|думают|помнит|помнят|забывает|забывают|знает|знают)',
            r'(понимает|понимают|чувствует|чувствуют|ощущает|ощущают)',
            
            # Волевые действия
            r'(хочет|хотят|желает|желают|требует|требуют|просит|просят)',
            r'(зовет|зовут|манит|манят|ждет|ждут|встречает|встречают)',
            
            # Социальные действия
            r'(дружит|дружат|любит|любят|ненавидит|ненавидят|помогает|помогают)'
        ]
        
        # Усилители персонификации
        self.personification_enhancers = [
            'как будто', 'словно', 'точно', 'будто', 'как', 'подобно',
            'казалось', 'казалось бы', 'можно было подумать'
        ]
        
        # Исключения - что НЕ является агентом
        self.exclusion_patterns = [
            r'автор',
            r'писатель',
            r'читатель',
            r'повествователь',
            r'рассказчик',
            r'человек',
            r'люди',
            r'персонаж'
        ]
        
        self.logger = logging.getLogger(__name__)
    
    async def extract_non_human_agents(self, text: str) -> List[Character]:
        """
        Извлечение неантропоморфных агентов из текста
        
        Args:
            text: Исходный текст
            
        Returns:
            Список персонажей-неантропоморфных агентов
        """
        try:
            agent_characters = []
            found_agents = {}
            
            # Поиск агентов по категориям
            for category, patterns in self.agent_patterns.items():
                agents = self._find_agents_by_category(text, category, patterns)
                
                for agent in agents:
                    # Избегаем дубликатов
                    if agent.name not in found_agents:
                        found_agents[agent.name] = agent
                    else:
                        # Объединяем информацию о дубликатах
                        existing = found_agents[agent.name]
                        existing.total_mentions += agent.total_mentions
                        existing.agency_actions.extend(agent.agency_actions)
                        existing.personification_markers.extend(agent.personification_markers)
                        existing.context_examples.extend(agent.context_examples)
                        existing.confidence = max(existing.confidence, agent.confidence)
            
            # Фильтрация и валидация
            validated_agents = self._validate_agents(list(found_agents.values()), text)
            
            # Преобразование в персонажей
            for agent in validated_agents:
                character = Character(
                    id=f"non_human_{agent.name.lower().replace(' ', '_')}",
                    name=agent.name,
                    description=f"Неантропоморфный агент типа {agent.agent_type}",
                    source="non_human_agents_extractor"
                )
                
                # Добавляем дополнительные данные через прямое присвоение
                character.aliases = agent.aliases
                character.gender = 'non_human'
                character.role = 'non_human_agent'
                character.first_mention = agent.first_mention_position
                character.mention_count = agent.total_mentions
                character.is_collective = False
                character.metadata = {
                    'agent_type': agent.agent_type,
                    'confidence': agent.confidence,
                    'agency_actions': agent.agency_actions,
                    'personification_markers': agent.personification_markers,
                    'context_examples': agent.context_examples[:3]  # Первые 3 примера
                }
                
                agent_characters.append(character)
            
            self.logger.info(f"Извлечено {len(agent_characters)} неантропоморфных агентов")
            return agent_characters
            
        except Exception as e:
            self.logger.error(f"Ошибка при извлечении неантропоморфных агентов: {e}")
            return []
    
    def _find_agents_by_category(self, text: str, category: str, 
                                patterns: Dict[str, List[str]]) -> List[NonHumanAgent]:
        """Поиск агентов по конкретной категории"""
        agents = []
        
        for entity_name in patterns['entities']:
            # Поиск маркеров агентности для этой сущности
            agency_markers = self._detect_agency_markers(text, entity_name)
            
            if agency_markers:  # Только если есть признаки агентности
                # Поиск упоминаний
                mentions = self._find_agent_mentions(text, entity_name)
                
                if mentions:
                    # Поиск персонификационных маркеров
                    personification = self._detect_personification_markers(text, entity_name)
                    
                    # Поиск алиасов
                    aliases = self._find_agent_aliases(text, entity_name, category)
                    
                    # Расчет уверенности
                    confidence = self._calculate_agent_confidence(
                        entity_name, mentions, agency_markers, personification, category
                    )
                    
                    if confidence > 0.99:  # Практически недостижимый порог
                        agent = NonHumanAgent(
                            name=entity_name,
                            agent_type=category,
                            aliases=aliases,
                            agency_actions=agency_markers,
                            personification_markers=personification,
                            confidence=confidence,
                            first_mention_position=mentions[0]['position'],
                            total_mentions=len(mentions),
                            context_examples=[m['context'] for m in mentions[:3]]
                        )
                        
                        agents.append(agent)
        
        return agents
    
    def _detect_agency_markers(self, text: str, entity_name: str) -> List[str]:
        """Поиск маркеров агентности (действий) для сущности"""
        agency_actions = []
        
        # Поиск в окрестности упоминаний сущности
        entity_pattern = rf'\b{re.escape(entity_name)}\b'
        
        for match in re.finditer(entity_pattern, text, re.IGNORECASE):
            position = match.start()
            
            # Анализ контекста до и после упоминания
            context_before = text[max(0, position - 80):position]
            context_after = text[position + len(entity_name):position + len(entity_name) + 80]
            
            full_context = context_before + ' ' + entity_name + ' ' + context_after
            
            # Поиск маркеров персонификации
            for marker_pattern in self.personification_markers:
                matches = re.finditer(marker_pattern, full_context, re.IGNORECASE)
                for marker_match in matches:
                    action = marker_match.group(1)
                    if action not in agency_actions:
                        agency_actions.append(action)
            
            # Поиск специфических действий для категории
            category = self._determine_category(entity_name)
            if category in self.agent_patterns:
                category_actions = self.agent_patterns[category].get('actions', [])
                for action in category_actions:
                    if re.search(rf'\b{re.escape(action)}\b', full_context, re.IGNORECASE):
                        if action not in agency_actions:
                            agency_actions.append(action)
        
        return agency_actions
    
    def _detect_personification_markers(self, text: str, entity_name: str) -> List[str]:
        """Поиск маркеров персонификации"""
        personification_markers = []
        
        entity_pattern = rf'\b{re.escape(entity_name)}\b'
        
        for match in re.finditer(entity_pattern, text, re.IGNORECASE):
            position = match.start()
            
            # Расширенный контекст для поиска персонификации
            context_start = max(0, position - 100)
            context_end = min(len(text), position + len(entity_name) + 100)
            context = text[context_start:context_end]
            
            # Поиск усилителей персонификации
            for enhancer in self.personification_enhancers:
                if re.search(rf'\b{re.escape(enhancer)}\b', context, re.IGNORECASE):
                    if enhancer not in personification_markers:
                        personification_markers.append(enhancer)
            
            # Поиск прямых маркеров персонификации
            for marker_pattern in self.personification_markers:
                if re.search(marker_pattern, context, re.IGNORECASE):
                    marker_match = re.search(marker_pattern, context, re.IGNORECASE)
                    if marker_match:
                        marker = marker_match.group(1)
                        if marker not in personification_markers:
                            personification_markers.append(marker)
        
        return personification_markers
    
    def _find_agent_mentions(self, text: str, entity_name: str) -> List[Dict[str, Any]]:
        """Поиск упоминаний агента с контекстом"""
        mentions = []
        
        # Базовый поиск сущности
        base_pattern = rf'\b{re.escape(entity_name)}\b'
        
        for match in re.finditer(base_pattern, text, re.IGNORECASE):
            position = match.start()
            
            # Извлечение контекста
            context_start = max(0, position - 60)
            context_end = min(len(text), position + len(entity_name) + 60)
            context = text[context_start:context_end]
            
            mentions.append({
                'position': position,
                'context': context,
                'match_text': match.group(0)
            })
        
        return mentions
    
    def _find_agent_aliases(self, text: str, entity_name: str, category: str) -> List[str]:
        """Поиск алиасов для агента"""
        aliases = []
        
        # Категориальные алиасы
        category_aliases = {
            'nature': ['стихия', 'сила природы', 'природная сила'],
            'abstract': ['сила', 'власть', 'влияние'],
            'location': ['место', 'пространство', 'территория'],
            'object': ['предмет', 'вещь', 'создание'],
            'temporal': ['время', 'период', 'эпоха']
        }
        
        potential_aliases = category_aliases.get(category, [])
        
        # Проверка наличия алиасов в тексте рядом с основным именем
        entity_mentions = re.finditer(rf'\b{re.escape(entity_name)}\b', text, re.IGNORECASE)
        
        for mention in entity_mentions:
            position = mention.start()
            context = text[max(0, position - 100):position + 100]
            
            for alias in potential_aliases:
                if re.search(rf'\b{re.escape(alias)}\b', context, re.IGNORECASE):
                    if alias not in aliases:
                        aliases.append(alias)
        
        return aliases
    
    def _determine_category(self, entity_name: str) -> str:
        """Определение категории сущности"""
        
        entity_lower = entity_name.lower()
        
        for category, patterns in self.agent_patterns.items():
            if entity_lower in [e.lower() for e in patterns['entities']]:
                return category
        
        return 'unknown'
    
    def _calculate_agent_confidence(self, entity_name: str, mentions: List[Dict[str, Any]], 
                                  agency_actions: List[str], personification_markers: List[str], 
                                  category: str) -> float:
        """Расчет уверенности в неантропоморфном агенте"""
        
        confidence = 0.2  # Низкая базовая уверенность
        
        # Бонус за количество упоминаний
        mention_count = len(mentions)
        if mention_count >= 3:
            confidence += 0.15
        elif mention_count >= 2:
            confidence += 0.1
        
        # Бонус за маркеры агентности (основной фактор)
        if agency_actions:
            confidence += min(0.4, len(agency_actions) * 0.15)
        
        # Бонус за маркеры персонификации
        if personification_markers:
            confidence += min(0.3, len(personification_markers) * 0.1)
        
        # Бонус за категорию (некоторые категории более склонны к персонификации)
        category_bonuses = {
            'nature': 0.2,      # Природа часто персонифицируется
            'abstract': 0.25,   # Абстракции очень часто персонифицируются
            'location': 0.1,    # Места иногда персонифицируются
            'object': 0.05,     # Объекты редко персонифицируются
            'temporal': 0.15    # Время часто персонифицируется
        }
        confidence += category_bonuses.get(category, 0)
        
        # Бонус за сильные маркеры речи
        strong_speech_markers = ['говорит', 'сказал', 'шепчет', 'кричит']
        if any(marker in agency_actions for marker in strong_speech_markers):
            confidence += 0.2
        
        # Штраф за слишком общие названия
        generic_names = ['вещь', 'предмет', 'место', 'время']
        if entity_name.lower() in generic_names:
            confidence -= 0.2
        
        return max(0.0, min(1.0, confidence))
    
    def _validate_agents(self, agents: List[NonHumanAgent], text: str) -> List[NonHumanAgent]:
        """Валидация и фильтрация неантропоморфных агентов"""
        
        validated = []
        
        for agent in agents:
            # Проверка на исключения
            if any(exclusion in agent.name.lower() for exclusion in self.exclusion_patterns):
                continue
            
            # Проверка минимальной уверенности
            if agent.confidence < 0.99:
                continue
            
            # Проверка наличия агентности (обязательно для неантропоморфных агентов)
            if not agent.agency_actions:
                continue
            
            # Проверка минимального количества упоминаний
            if agent.total_mentions < 10:  # Требуем минимум 10 упоминаний
                continue
            
            # Проверка на наличие множественных сильных маркеров персонификации (обязательно)
            strong_markers = ['говорит', 'сказал', 'шепчет', 'думает', 'чувствует', 'хочет']
            strong_count = sum(1 for marker in strong_markers if marker in agent.agency_actions)
            if strong_count < 3:  # Требуем минимум 3 разных сильных маркера
                continue
            
            validated.append(agent)
        
        return validated
