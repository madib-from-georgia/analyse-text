"""
Модуль извлечения внутренней речи для SpeechAnalyzer.
Извлечение внутренней речи и мыслей персонажей из текста.
"""

import re
from typing import List, Optional, Dict, Any, Tuple
from dataclasses import dataclass
import logging

# Импорты из существующих модулей
from ..core.models import Character, SpeechAttribution


@dataclass
class ThoughtContext:
    """Контекст мысли для анализа"""
    thought_text: str
    position: int
    character_name: str
    thought_type: str
    confidence: float
    markers: List[str]
    context_before: str
    context_after: str


class InnerSpeechExtractor:
    """Извлечение внутренней речи и мыслей персонажей"""
    
    def __init__(self):
        # Маркеры мыслей с глаголами
        self.thought_markers = [
            r'подумал\s+(\w+)',
            r'подумала\s+(\w+)',
            r'размышлял\s+(\w+)',
            r'размышляла\s+(\w+)',
            r'думал\s+(\w+)',
            r'думала\s+(\w+)',
            r'мысленно\s+(\w+)',
            r'про\s+себя\s+(\w+)',
            r'в\s+душе\s+(\w+)',
            r'в\s+мыслях\s+(\w+)',
            r'рассуждал\s+(\w+)',
            r'рассуждала\s+(\w+)',
            r'соображал\s+(\w+)',
            r'соображала\s+(\w+)'
        ]
        
        # Паттерны для извлечения мыслей
        self.thought_patterns = [
            # Мысли в скобках
            r'\(([^)]{10,200})\)',
            
            # Мысли в кавычках с маркером
            r'[«"](([^»"]{10,300}))[»"]\s*[,—]\s*подумал[а]?\s+(\w+)',
            r'[«"](([^»"]{10,300}))[»"]\s*[,—]\s*думал[а]?\s+(\w+)',
            r'[«"](([^»"]{10,300}))[»"]\s*[,—]\s*размышлял[а]?\s+(\w+)',
            
            # Косвенные мысли
            r'(\w+)\s+думал[а]?\s*[,:]\s*([^.!?]{10,200}[.!?])',
            r'(\w+)\s+размышлял[а]?\s*[,:]\s*([^.!?]{10,200}[.!?])',
            r'(\w+)\s+подумал[а]?\s*[,:]\s*([^.!?]{10,200}[.!?])',
            
            # Мысли с вводными конструкциями
            r'как\s+думал[а]?\s+(\w+)[,:]?\s*([^.!?]{10,200}[.!?])',
            r'по\s+мнению\s+(\w+)[,:]?\s*([^.!?]{10,200}[.!?])',
            r'с\s+точки\s+зрения\s+(\w+)[,:]?\s*([^.!?]{10,200}[.!?])',
            
            # Внутренние монологи
            r'(\w+)\s+мысленно\s+([^.!?]{10,300}[.!?])',
            r'(\w+)\s+про\s+себя\s+([^.!?]{10,300}[.!?])',
            r'(\w+)\s+в\s+душе\s+([^.!?]{10,300}[.!?])',
            
            # Рефлексивные конструкции
            r'(\w+)\s+понял[а]?\s*[,:]\s*([^.!?]{10,200}[.!?])',
            r'(\w+)\s+осознал[а]?\s*[,:]\s*([^.!?]{10,200}[.!?])',
            r'(\w+)\s+почувствовал[а]?\s*[,:]\s*([^.!?]{10,200}[.!?])'
        ]
        
        # Типы мыслей для классификации
        self.thought_types = {
            'reflection': ['понял', 'осознал', 'почувствовал', 'заметил'],
            'planning': ['решил', 'задумал', 'планировал', 'собирался'],
            'memory': ['вспомнил', 'припомнил', 'помнил', 'забыл'],
            'emotion': ['радовался', 'грустил', 'злился', 'удивлялся'],
            'analysis': ['анализировал', 'сравнивал', 'оценивал', 'судил'],
            'doubt': ['сомневался', 'колебался', 'не был уверен'],
            'desire': ['хотел', 'желал', 'мечтал', 'стремился']
        }
        
        # Исключения - что НЕ является внутренней речью
        self.exclusion_patterns = [
            r'автор\s+думает',
            r'читатель\s+подумает',
            r'можно\s+подумать',
            r'кто\s+бы\s+мог\s+подумать',
            r'трудно\s+думать',
            r'легко\s+думать'
        ]
        
        # Паттерны ремарок - что НЕ является внутренней речью
        self.stage_direction_patterns = [
            # Действия персонажа
            r'\b(входит|выходит|уходит|приходит|возвращается|садится|встает|поднимается)\b',
            r'\b(идет|бежит|шагает|движется|направляется|подходит|отходит)\b',
            r'\b(берет|кладет|ставит|держит|несет|подает|дает|получает)\b',
            r'\b(открывает|закрывает|включает|выключает|зажигает|гасит)\b',
            r'\b(смотрит|глядит|наблюдает|следит|оглядывается|поворачивается)\b',
            r'\b(слушает|прислушивается|молчит|ждет|останавливается)\b',
            
            # Эмоциональные и физические состояния как действия
            r'\b(плачет|смеется|улыбается|хмурится|вздыхает|кашляет)\b',
            r'\b(дрожит|трясется|бледнеет|краснеет|потеет|дышит)\b',
            
            # Предлоги и описания местоположения/предметов
            r'\b(с\s+\w+|на\s+\w+|в\s+\w+|под\s+\w+|над\s+\w+|за\s+\w+|перед\s+\w+)\b',
            r'\b(который|которая|которое|которые|на\s+котором|в\s+которой)\b',
            
            # Описания предметов и обстановки
            r'\b(поднос|стол|стул|дверь|окно|комната|дом|сад|улица)\b',
            r'\b(рюмка|стакан|чашка|тарелка|ложка|вилка|нож|хлеб|еда)\b',
            r'\b(книга|письмо|газета|документ|бумага|ручка|карандаш)\b',
            r'\b(одежда|платье|костюм|шляпа|пальто|сумка|чемодан)\b',
            
            # Временные указания
            r'\b(утром|днем|вечером|ночью|рано|поздно|вчера|сегодня|завтра)\b',
            r'\b(через\s+\w+|после\s+\w+|до\s+\w+|во\s+время\s+\w+)\b'
        ]
        
        # Маркеры внутренней речи - что ЯВЛЯЕТСЯ мыслями
        self.inner_speech_markers = [
            # Прямые маркеры мыслей
            r'\b(думаю|думал|думала|подумал|подумала|размышляю|размышлял|размышляла)\b',
            r'\b(мысленно|про\s+себя|в\s+душе|в\s+мыслях|в\s+голове)\b',
            
            # Вопросительные конструкции (часто мысли)
            r'\b(что\s+же|как\s+же|почему|зачем|куда|откуда|когда|где)\b.*\?',
            r'\?$',  # Заканчивается вопросом
            
            # Эмоциональные восклицания
            r'\b(ах|ох|эх|увы|боже|господи|черт|дьявол)\b',
            r'!$',   # Заканчивается восклицанием
            
            # Личные местоимения в первом лице
            r'\b(я\s+|мне\s+|меня\s+|мой\s+|моя\s+|мое\s+|мои\s+)\b',
            
            # Модальные конструкции
            r'\b(надо\s+бы|нужно\s+бы|стоит\s+ли|может\s+быть|наверное)\b',
            r'\b(если\s+бы|хорошо\s+бы|лучше\s+бы|жаль\s+что)\b'
        ]
        
        self.logger = logging.getLogger(__name__)
    
    async def extract_inner_speech(self, text: str, characters: List[Character]) -> List[SpeechAttribution]:
        """
        Извлечение внутренней речи из текста
        
        Args:
            text: Исходный текст
            characters: Список персонажей
            
        Returns:
            Список атрибуций внутренней речи
        """
        try:
            inner_speech_attributions = []
            
            # Создание карты персонажей для быстрого поиска
            character_map = self._create_character_map(characters)
            
            # Поиск мыслей по различным паттернам
            thought_contexts = []
            
            # 1. Поиск мыслей в скобках
            thought_contexts.extend(self._extract_parenthetical_thoughts(text, character_map))
            
            # 2. Поиск мыслей с прямыми маркерами
            thought_contexts.extend(self._extract_marked_thoughts(text, character_map))
            
            # 3. Поиск косвенных мыслей
            thought_contexts.extend(self._extract_indirect_thoughts(text, character_map))
            
            # 4. Поиск рефлексивных конструкций
            thought_contexts.extend(self._extract_reflective_thoughts(text, character_map))
            
            # Фильтрация и валидация найденных мыслей
            validated_thoughts = self._validate_thoughts(thought_contexts, text)
            
            # Создание атрибуций
            for thought in validated_thoughts:
                attribution = SpeechAttribution(
                    character_id=f"char_{thought.character_name.lower()}",
                    character_name=thought.character_name,
                    text=thought.thought_text,
                    position=thought.position,
                    confidence=thought.confidence,
                    metadata={
                        'thought_type': thought.thought_type,
                        'markers': thought.markers,
                        'extraction_method': 'inner_speech_extractor',
                        'context_quality': self._assess_context_quality(thought)
                    }
                )
                
                inner_speech_attributions.append(attribution)
            
            # Дедупликация
            inner_speech_attributions = self._deduplicate_thoughts(inner_speech_attributions)
            
            self.logger.info(f"Извлечено {len(inner_speech_attributions)} внутренних речей")
            return inner_speech_attributions
            
        except Exception as e:
            self.logger.error(f"Ошибка при извлечении внутренней речи: {e}")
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
    
    def _extract_parenthetical_thoughts(self, text: str, character_map: Dict[str, Character]) -> List[ThoughtContext]:
        """Извлечение мыслей в скобках"""
        thoughts = []
        
        # Поиск текста в скобках
        pattern = r'\(([^)]{10,200})\)'
        
        for match in re.finditer(pattern, text):
            thought_text = match.group(1).strip()
            position = match.start()
            
            # Поиск персонажа в контексте
            context_start = max(0, position - 100)
            context_before = text[context_start:position]
            
            character = self._find_character_in_context(context_before, character_map)
            
            if character and self._is_valid_thought(thought_text):
                thought_type = self._classify_thought_type(thought_text)
                confidence = self._calculate_thought_confidence(
                    thought_text, character, context_before, 'parenthetical'
                )
                
                thoughts.append(ThoughtContext(
                    thought_text=thought_text,
                    position=position,
                    character_name=character.name,
                    thought_type=thought_type,
                    confidence=confidence,
                    markers=['parentheses'],
                    context_before=context_before[-50:],
                    context_after=text[position + len(match.group(0)):position + len(match.group(0)) + 50]
                ))
        
        return thoughts
    
    def _extract_marked_thoughts(self, text: str, character_map: Dict[str, Character]) -> List[ThoughtContext]:
        """Извлечение мыслей с прямыми маркерами"""
        thoughts = []
        
        # Паттерны с кавычками и маркерами
        patterns = [
            r'[«"](([^»"]{10,300}))[»"]\s*[,—]\s*(подумал[а]?|думал[а]?|размышлял[а]?)\s+(\w+)',
            r'(\w+)\s+(подумал[а]?|думал[а]?|размышлял[а]?)\s*[,:]\s*[«"]([^»"]{10,300})[»"]'
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                groups = match.groups()
                
                if len(groups) >= 4:
                    thought_text = groups[2] if groups[2] else groups[1]
                    character_name = groups[3] if groups[3] else groups[0]
                    marker = groups[1] if len(groups) > 1 else 'думал'
                else:
                    continue
                
                character = character_map.get(character_name.lower())
                
                if character and self._is_valid_thought(thought_text):
                    thought_type = self._classify_thought_type(thought_text)
                    confidence = self._calculate_thought_confidence(
                        thought_text, character, match.group(0), 'marked'
                    )
                    
                    thoughts.append(ThoughtContext(
                        thought_text=thought_text,
                        position=match.start(),
                        character_name=character.name,
                        thought_type=thought_type,
                        confidence=confidence,
                        markers=[marker],
                        context_before=text[max(0, match.start() - 50):match.start()],
                        context_after=text[match.end():match.end() + 50]
                    ))
        
        return thoughts
    
    def _extract_indirect_thoughts(self, text: str, character_map: Dict[str, Character]) -> List[ThoughtContext]:
        """Извлечение косвенных мыслей"""
        thoughts = []
        
        patterns = [
            r'(\w+)\s+(думал[а]?|размышлял[а]?|подумал[а]?)\s*[,:]\s*([^.!?]{10,200}[.!?])',
            r'как\s+(думал[а]?|полагал[а]?)\s+(\w+)[,:]?\s*([^.!?]{10,200}[.!?])'
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                groups = match.groups()
                
                if len(groups) >= 3:
                    character_name = groups[0] if groups[0] != 'как' else groups[2]
                    thought_text = groups[-1]  # Последняя группа - всегда текст мысли
                    marker = groups[1]
                else:
                    continue
                
                character = character_map.get(character_name.lower())
                
                if character and self._is_valid_thought(thought_text):
                    thought_type = self._classify_thought_type(thought_text)
                    confidence = self._calculate_thought_confidence(
                        thought_text, character, match.group(0), 'indirect'
                    )
                    
                    thoughts.append(ThoughtContext(
                        thought_text=thought_text,
                        position=match.start(),
                        character_name=character.name,
                        thought_type=thought_type,
                        confidence=confidence,
                        markers=[marker],
                        context_before=text[max(0, match.start() - 50):match.start()],
                        context_after=text[match.end():match.end() + 50]
                    ))
        
        return thoughts
    
    def _extract_reflective_thoughts(self, text: str, character_map: Dict[str, Character]) -> List[ThoughtContext]:
        """Извлечение рефлексивных мыслей"""
        thoughts = []
        
        patterns = [
            r'(\w+)\s+(понял[а]?|осознал[а]?|почувствовал[а]?)\s*[,:]\s*([^.!?]{10,200}[.!?])',
            r'(\w+)\s+мысленно\s+([^.!?]{10,300}[.!?])',
            r'(\w+)\s+про\s+себя\s+([^.!?]{10,300}[.!?])'
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                groups = match.groups()
                
                if len(groups) >= 2:
                    character_name = groups[0]
                    thought_text = groups[-1]
                    marker = 'reflective'
                else:
                    continue
                
                character = character_map.get(character_name.lower())
                
                if character and self._is_valid_thought(thought_text):
                    thought_type = self._classify_thought_type(thought_text)
                    confidence = self._calculate_thought_confidence(
                        thought_text, character, match.group(0), 'reflective'
                    )
                    
                    thoughts.append(ThoughtContext(
                        thought_text=thought_text,
                        position=match.start(),
                        character_name=character.name,
                        thought_type=thought_type,
                        confidence=confidence,
                        markers=[marker],
                        context_before=text[max(0, match.start() - 50):match.start()],
                        context_after=text[match.end():match.end() + 50]
                    ))
        
        return thoughts
    
    def _find_character_in_context(self, context: str, character_map: Dict[str, Character]) -> Optional[Character]:
        """Поиск персонажа в контексте"""
        
        # Поиск ближайшего упоминания персонажа
        best_character = None
        best_position = -1
        
        for name, character in character_map.items():
            # Поиск последнего упоминания персонажа в контексте
            last_pos = context.lower().rfind(name)
            if last_pos > best_position:
                best_position = last_pos
                best_character = character
        
        return best_character
    
    def _is_valid_thought(self, thought_text: str) -> bool:
        """Проверка валидности мысли"""
        
        # Проверка на исключения
        for exclusion in self.exclusion_patterns:
            if re.search(exclusion, thought_text, re.IGNORECASE):
                return False
        
        # Проверка на ремарки (сценические указания)
        stage_direction_score = 0
        for pattern in self.stage_direction_patterns:
            if re.search(pattern, thought_text, re.IGNORECASE):
                stage_direction_score += 1
        
        # Если много маркеров ремарок - это не внутренняя речь
        if stage_direction_score >= 2:
            return False
        
        # Проверка на маркеры внутренней речи
        inner_speech_score = 0
        for pattern in self.inner_speech_markers:
            if re.search(pattern, thought_text, re.IGNORECASE):
                inner_speech_score += 1
        
        # Если есть маркеры ремарок, но нет маркеров внутренней речи - отклоняем
        if stage_direction_score > 0 and inner_speech_score == 0:
            return False
        
        # Минимальная длина
        if len(thought_text.strip()) < 10:
            return False
        
        # Проверка на наличие осмысленного содержания
        if re.match(r'^[^\w]*$', thought_text):  # Только знаки препинания
            return False
        
        # Дополнительная проверка: если текст содержит только описания действий/предметов
        words = thought_text.lower().split()
        action_words = 0
        total_words = len(words)
        
        if total_words > 0:
            for word in words:
                for pattern in self.stage_direction_patterns:
                    if re.search(pattern, word, re.IGNORECASE):
                        action_words += 1
                        break
            
            # Если больше 50% слов - это описания действий, то не внутренняя речь
            if action_words / total_words > 0.5:
                return False
        
        return True
    
    def _classify_thought_type(self, thought_text: str) -> str:
        """Классификация типа мысли"""
        
        thought_lower = thought_text.lower()
        
        for thought_type, keywords in self.thought_types.items():
            for keyword in keywords:
                if keyword in thought_lower:
                    return thought_type
        
        # Дополнительная классификация по содержанию
        if any(word in thought_lower for word in ['почему', 'зачем', 'как', 'что']):
            return 'questioning'
        elif any(word in thought_lower for word in ['если', 'возможно', 'может быть']):
            return 'hypothetical'
        elif any(word in thought_lower for word in ['должен', 'нужно', 'необходимо']):
            return 'obligation'
        
        return 'general'
    
    def _calculate_thought_confidence(self, thought_text: str, character: Character, 
                                    context: str, extraction_method: str) -> float:
        """Расчет уверенности в извлечении мысли"""
        
        confidence = 0.5  # Базовая уверенность
        
        # Бонус за метод извлечения
        method_bonuses = {
            'marked': 0.3,      # Прямые маркеры - высокая уверенность
            'parenthetical': 0.2, # Скобки - средняя уверенность
            'indirect': 0.15,    # Косвенные - ниже
            'reflective': 0.25   # Рефлексивные - высокая
        }
        confidence += method_bonuses.get(extraction_method, 0)
        
        # Бонус за длину мысли (оптимальная длина 20-100 символов)
        thought_length = len(thought_text)
        if 20 <= thought_length <= 100:
            confidence += 0.1
        elif thought_length > 100:
            confidence += 0.05
        
        # Бонус за наличие личных местоимений в мысли
        personal_pronouns = ['я', 'мне', 'меня', 'мой', 'моя', 'мое', 'мои']
        if any(pronoun in thought_text.lower() for pronoun in personal_pronouns):
            confidence += 0.15
        
        # Штраф за слишком общие фразы
        generic_phrases = ['конечно', 'наверное', 'возможно', 'может быть']
        if any(phrase in thought_text.lower() for phrase in generic_phrases):
            confidence -= 0.05
        
        return max(0.0, min(1.0, confidence))
    
    def _assess_context_quality(self, thought: ThoughtContext) -> str:
        """Оценка качества контекста мысли"""
        
        score = 0
        
        # Наличие персонажа в контексте
        if thought.character_name.lower() in thought.context_before.lower():
            score += 2
        
        # Наличие маркеров мыслей
        if thought.markers:
            score += 1
        
        # Длина контекста
        if len(thought.context_before) > 20:
            score += 1
        
        if score >= 3:
            return 'high'
        elif score >= 2:
            return 'medium'
        else:
            return 'low'
    
    def _validate_thoughts(self, thoughts: List[ThoughtContext], text: str) -> List[ThoughtContext]:
        """Валидация и фильтрация найденных мыслей"""
        
        validated = []
        
        for thought in thoughts:
            # Проверка минимальной уверенности
            if thought.confidence < 0.3:
                continue
            
            # Проверка на дубликаты по позиции
            if any(abs(v.position - thought.position) < 10 for v in validated):
                continue
            
            # Проверка валидности мысли
            if not self._is_valid_thought(thought.thought_text):
                continue
            
            validated.append(thought)
        
        return validated
    
    def _deduplicate_thoughts(self, attributions: List[SpeechAttribution]) -> List[SpeechAttribution]:
        """Дедупликация мыслей"""
        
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
                if abs(existing.position - attribution.position) < 20:
                    is_duplicate = True
                    break
                
                # Проверка по тексту (схожесть > 80%)
                similarity = self._calculate_text_similarity(
                    existing.text, attribution.text
                )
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
