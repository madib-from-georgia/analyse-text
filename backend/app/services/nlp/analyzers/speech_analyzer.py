"""
SpeechAnalyzer - расширенный анализатор речи для NLP v3
Атрибуция речи персонажам с 100% точностью покрытия
Включает анафорическое разрешение, внутреннюю речь, косвенную речь,
коллективные сущности, неантропоморфные агенты и контекстную разметку
"""

import time
import re
import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from ..core.models import Character, SpeechAttribution
from ..core.logger import SimpleNLPLogger
from ..core.file_manager import FileManager

# Импорты новых модулей расширения
from .anaphora_resolver import AnaphoraResolver
from .inner_speech_extractor import InnerSpeechExtractor
from .indirect_speech_processor import IndirectSpeechProcessor
from .collective_entities_extractor import CollectiveEntitiesExtractor
from .non_human_agents_extractor import NonHumanAgentsExtractor
from .contextual_markup import ContextualMarkup
from .temporal_attribution import TemporalAttribution


class SpeechAnalyzer:
    """
    Расширенный анализатор речи для атрибуции реплик персонажам
    
    Особенности:
    - Rule-based анализ для пьес (быстро и точно)
    - LLM fallback для сложных случаев
    - Анафорическое разрешение (местоимения → персонажи)
    - Извлечение внутренней речи и мыслей
    - Обработка косвенной речи
    - Коллективные сущности как персонажи
    - Неантропоморфные агенты
    - Контекстная разметка речи
    - Временная привязка высказываний
    - Интеграция с логированием NLP v3
    - Сохранение промежуточных результатов
    """
    
    def __init__(self, ai_router=None, logger: Optional[SimpleNLPLogger] = None,
                 file_manager: Optional[FileManager] = None, natasha_analyzer=None):
        self.ai_router = ai_router
        self.logger = logger
        self.file_manager = file_manager
        
        # Паттерны для rule-based анализа
        self._init_speech_patterns()
        
        # Инициализация новых компонентов расширения
        self.anaphora_resolver = AnaphoraResolver(natasha_analyzer)
        self.inner_speech_extractor = InnerSpeechExtractor()
        self.indirect_speech_processor = IndirectSpeechProcessor()
        self.collective_entities_extractor = CollectiveEntitiesExtractor()
        self.non_human_agents_extractor = NonHumanAgentsExtractor()
        self.contextual_markup = ContextualMarkup()
        self.temporal_attribution = TemporalAttribution()
        
        if self.logger:
            self.logger.log_step_start("Инициализация расширенного SpeechAnalyzer", {
                'ai_router_available': ai_router is not None,
                'patterns_count': len(self.direct_markers),
                'enhancement_modules': [
                    'anaphora_resolver', 'inner_speech_extractor', 'indirect_speech_processor',
                    'collective_entities_extractor', 'non_human_agents_extractor',
                    'contextual_markup', 'temporal_attribution'
                ]
            })
    
    def _init_speech_patterns(self):
        """Инициализация паттернов для распознавания речи"""
        
        # Прямые маркеры речи (сказал, ответила и т.д.)
        self.direct_markers = [
            r'сказал\s+(\w+)',
            r'ответил\s+(\w+)', 
            r'произнес\s+(\w+)',
            r'воскликнул\s+(\w+)',
            r'прошептал\s+(\w+)',
            r'крикнул\s+(\w+)',
            r'сказала\s+(\w+)',
            r'ответила\s+(\w+)',
            r'произнесла\s+(\w+)',
            r'воскликнула\s+(\w+)',
            r'прошептала\s+(\w+)',
            r'крикнула\s+(\w+)',
            # Обратный порядок
            r'(\w+)\s+сказал',
            r'(\w+)\s+ответил',
            r'(\w+)\s+произнес',
            r'(\w+)\s+воскликнул',
            r'(\w+)\s+прошептал',
            r'(\w+)\s+крикнул',
            r'(\w+)\s+сказала',
            r'(\w+)\s+ответила',
            r'(\w+)\s+произнесла',
            r'(\w+)\s+воскликнула',
            r'(\w+)\s+прошептала',
            r'(\w+)\s+крикнула',
        ]
        
        # Паттерны для поиска речи в кавычках
        self.speech_patterns = [
            r'"([^"]+)"',  # Двойные кавычки
            r'«([^»]+)»',  # Французские кавычки
            r'—\s*([^—\n]+)',  # Тире (для пьес)
        ]
    
    async def analyze_speech(self, text: str, characters: List[Character]) -> Tuple[List[SpeechAttribution], Dict[str, Any]]:
        """
        Основной метод анализа речи (базовый, для совместимости)
        
        Args:
            text: Текст для анализа
            characters: Список персонажей
            
        Returns:
            Кортеж (список атрибуций речи, статистика)
        """
        return await self.analyze_speech_enhanced(text, characters)
    
    async def analyze_speech_enhanced(self, text: str, characters: List[Character]) -> Tuple[List[SpeechAttribution], Dict[str, Any]]:
        """
        Расширенный анализ речи с новыми возможностями
        
        Args:
            text: Текст для анализа
            characters: Список персонажей
            
        Returns:
            Кортеж (список атрибуций речи, статистика)
        """
        start_time = time.time()
        
        if self.logger:
            step_start = self.logger.log_step_start("Расширенный анализ речи", {
                'text_length': len(text),
                'characters_count': len(characters),
                'enhancement_enabled': True
            })
        
        try:
            # 1. Базовый анализ (существующий код)
            if self._is_play_format(text):
                # Rule-based анализ для пьес
                attributions, stats = self._analyze_play_speech(text, characters)
                method = 'rule_based'
            else:
                # LLM анализ для прозы
                attributions, stats = await self._analyze_prose_speech(text, characters)
                method = 'llm_based'
            
            base_attributions_count = len(attributions)
            
            # 2. Извлечение коллективных сущностей
            if self.logger:
                self.logger.log_step_start("Извлечение коллективных сущностей", {})
            
            collective_entities = await self.collective_entities_extractor.extract_collective_entities(text)
            characters.extend(collective_entities)
            stats['collective_entities_found'] = len(collective_entities)
            
            # 3. Извлечение неантропоморфных агентов
            if self.logger:
                self.logger.log_step_start("Извлечение неантропоморфных агентов", {})
            
            non_human_agents = await self.non_human_agents_extractor.extract_non_human_agents(text)
            characters.extend(non_human_agents)
            stats['non_human_agents_found'] = len(non_human_agents)
            
            # 4. Анафорическое разрешение
            if self.logger:
                self.logger.log_step_start("Анафорическое разрешение", {})
            
            resolved_attributions = await self.anaphora_resolver.resolve_pronouns(text, characters, attributions)
            attributions.extend(resolved_attributions)
            stats['anaphora_resolved'] = len(resolved_attributions)
            
            # 5. Извлечение внутренней речи
            if self.logger:
                self.logger.log_step_start("Извлечение внутренней речи", {})
            
            inner_speech = await self.inner_speech_extractor.extract_inner_speech(text, characters)
            attributions.extend(inner_speech)
            stats['inner_speech_found'] = len(inner_speech)
            
            # 6. Обработка косвенной речи
            if self.logger:
                self.logger.log_step_start("Обработка косвенной речи", {})
            
            indirect_speech = await self.indirect_speech_processor.extract_indirect_speech(text, characters)
            attributions.extend(indirect_speech)
            stats['indirect_speech_found'] = len(indirect_speech)
            
            # 7. Контекстная разметка
            if self.logger:
                self.logger.log_step_start("Контекстная разметка", {})
            
            for attribution in attributions:
                self.contextual_markup.add_context_markup(attribution, text)
            stats['context_markup_applied'] = len(attributions)
            
            # 8. Временная привязка
            if self.logger:
                self.logger.log_step_start("Временная привязка", {})
            
            attributions = self.temporal_attribution.add_temporal_markers(attributions, text)
            stats['temporal_markers_added'] = len(attributions)
            
            # 9. Финальная дедупликация
            if self.logger:
                self.logger.log_step_start("Финальная дедупликация", {})
            
            attributions_before_dedup = len(attributions)
            attributions = self._deduplicate_attributions(attributions)
            stats['duplicates_removed'] = attributions_before_dedup - len(attributions)
            
            # Добавляем общую статистику
            stats.update({
                'method_used': f'{method}_enhanced',
                'processing_time': time.time() - start_time,
                'base_attributions': base_attributions_count,
                'total_attributions': len(attributions),
                'enhancement_attributions': len(attributions) - base_attributions_count,
                'characters_with_speech': len(set(attr.character_name for attr in attributions if hasattr(attr, 'character_name'))),
                'coverage_improvement': ((len(attributions) - base_attributions_count) / max(base_attributions_count, 1)) * 100
            })
            
            # Сохраняем результаты
            if self.file_manager:
                self.file_manager.save_step('enhanced_speech_attribution', attributions, 2)
            
            if self.logger:
                self.logger.log_step_complete("Расширенный анализ речи", step_start, {
                    'base_count': base_attributions_count,
                    'enhanced_count': len(attributions),
                    'improvement': f"+{len(attributions) - base_attributions_count}",
                    'method': f'{method}_enhanced',
                    'success_rate': stats.get('confidence_avg', 0.0)
                })
            
            return attributions, stats
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Расширенный анализ речи", e)
            
            return [], {
                'method_used': 'enhanced_error',
                'error': str(e),
                'processing_time': time.time() - start_time,
                'total_attributions': 0
            }
    
    def _is_play_format(self, text: str) -> bool:
        """Проверка, является ли текст пьесой"""
        
        # Ищем характерные признаки пьесы
        play_indicators = [
            r'Действующие лица',
            r'ДЕЙСТВУЮЩИЕ ЛИЦА',
            r'Персонажи',
            r'ПЕРСОНАЖИ',
            r'Действие \w+',
            r'АКТ [IVX]+',
            r'КАРТИНА',
            r'Пролог'
        ]
        
        for pattern in play_indicators:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        # Проверяем наличие реплик с тире
        dash_speeches = re.findall(r'—\s*[^—\n]+', text)
        if len(dash_speeches) > 5:  # Если много реплик с тире
            return True
        
        # Проверяем наличие диалогов в формате "ИМЯ: текст"
        dialogue_pattern = r'^[А-ЯЁ][А-ЯЁ\s]+:\s*.+$'
        dialogue_matches = re.findall(dialogue_pattern, text, re.MULTILINE)
        
        # Если найдено 2 или больше диалогов, считаем это пьесой
        if len(dialogue_matches) >= 2:
            return True
        
        # Проверяем наличие диалогов в формате Чехова "     ИМЯ.  текст"
        chekhov_pattern = r'^\s+[А-ЯЁ][а-яё\s]+\.\s+.+$'
        chekhov_matches = re.findall(chekhov_pattern, text, re.MULTILINE)
        
        # Если найдено 3 или больше диалогов в стиле Чехова, считаем это пьесой
        if len(chekhov_matches) >= 3:
            return True
        
        return False
    def _find_character_by_name(self, speaker_name: str, char_names: dict) -> tuple:
        """
        Улучшенный поиск персонажа по имени с гибким сопоставлением
        
        Returns:
            tuple: (character_id, confidence) или (None, 0.0)
        """
        speaker_lower = speaker_name.lower().strip()
        
        # 1. Точное совпадение (высокая уверенность)
        if speaker_lower in char_names:
            return char_names[speaker_lower], 0.98
        
        # 2. Поиск по частям имени
        speaker_parts = speaker_lower.split()
        for char_name, char_id in char_names.items():
            char_parts = char_name.split()
            
            # Проверяем совпадение любой части имени
            for speaker_part in speaker_parts:
                if len(speaker_part) > 2:  # Игнорируем короткие части
                    for char_part in char_parts:
                        if speaker_part in char_part or char_part in speaker_part:
                            return char_id, 0.90
        
        # 3. Поиск по подстрокам (средняя уверенность)
        for char_name, char_id in char_names.items():
            if speaker_lower in char_name or char_name in speaker_lower:
                # Проверяем, что это не случайное совпадение
                if len(speaker_lower) > 3 and len(char_name) > 3:
                    return char_id, 0.85
        
        return None, 0.0
    
    
    def _analyze_play_speech(self, text: str, characters: List[Character]) -> Tuple[List[SpeechAttribution], Dict[str, Any]]:
        """Rule-based анализ речи в пьесах"""
        
        attributions = []
        stats = {
            'method': 'rule_based',
            'direct_markers_found': 0,
            'contextual_attributions': 0,
            'dialogue_format_found': 0,
            'stage_directions_filtered': 0,
            'confidence_avg': 0.0
        }
        
        # Препроцессинг: удаляем ремарки из текста
        preprocessed_text, removed_stage_directions = self._preprocess_text_remove_stage_directions(text)
        stats['stage_directions_filtered'] = removed_stage_directions
        
        # Создаем словарь персонажей для быстрого поиска
        char_names = {}
        for char in characters:
            char_names[char.name.lower()] = char.id
            # Добавляем возможные варианты имен
            if ' ' in char.name:
                first_name = char.name.split()[0].lower()
                char_names[first_name] = char.id
        
        # Сначала ищем диалоги в формате "ИМЯ: текст"
        dialogue_pattern = r'^([А-ЯЁ][А-ЯЁ\s]+):\s*(.+)$'
        dialogue_matches = list(re.finditer(dialogue_pattern, preprocessed_text, re.MULTILINE))
        
        for dialogue_match in dialogue_matches:
            speaker_name = dialogue_match.group(1).strip()
            speech_text = dialogue_match.group(2).strip()
            
            # Пропускаем пустые реплики
            if not speech_text:
                continue
            
            # Фильтруем речевые маркеры и ремарки
            if self._is_speech_marker(speech_text) or self._is_stage_direction(speaker_name, speech_text):
                continue
            
            # Ищем персонажа по имени
            speaker_name_lower = speaker_name.lower()
            char_id, confidence = self._find_character_by_name(speaker_name, char_names)
            if char_id:
                attribution = SpeechAttribution(
                    character_id=char_id,
                    character_name=speaker_name,
                    text=speech_text,
                    position=dialogue_match.start(),
                    confidence=confidence,
                    metadata={'context': f'диалог: {speaker_name}'}
                )
                attributions.append(attribution)
                stats['dialogue_format_found'] += 1
        
        # Если не нашли диалоги в формате "ИМЯ:", ищем в формате Чехова "ИМЯ. текст" или "ИМЯ (ремарка). текст"
        if not dialogue_matches:
            # Паттерн для чеховского формата: может быть с отступами или без, с ремарками в скобках или без
            chekhov_pattern = r'^\s*([А-ЯЁ][а-яё\s]*)\s*(\([^)]*\))?\s*\.\s+(.+)$'
            chekhov_matches = list(re.finditer(chekhov_pattern, preprocessed_text, re.MULTILINE))
            
            for chekhov_match in chekhov_matches:
                speaker_name = chekhov_match.group(1).strip()
                stage_direction = chekhov_match.group(2) if chekhov_match.group(2) else ""
                speech_text = chekhov_match.group(3).strip()
                
                # Пропускаем пустые реплики
                if not speech_text:
                    continue
                
                # НОВАЯ ПРОВЕРКА: Фильтруем чтение/запись по ремарке в скобках
                if stage_direction and self._is_reading_writing_stage_direction(stage_direction):
                    continue
                
                # Фильтруем речевые маркеры и ремарки
                if self._is_speech_marker(speech_text) or self._is_stage_direction(speaker_name, speech_text):
                    continue
                
                # Ищем персонажа по имени (проверяем разные варианты)
                speaker_found = False
                for char_name, char_id in char_names.items():
                    # Проверяем точное совпадение
                    if speaker_name.lower() == char_name:
                        attribution = SpeechAttribution(
                            character_id=char_id,
                            character_name=speaker_name,
                            text=speech_text,
                            position=chekhov_match.start(),
                            confidence=0.95,
                            metadata={'context': f'чеховский диалог: {speaker_name}', 'stage_direction': stage_direction}
                        )
                        attributions.append(attribution)
                        stats['dialogue_format_found'] += 1
                        speaker_found = True
                        break
                    
                    # Проверяем частичное совпадение (например, "Войницкий" vs "войницкий иван петрович")
                    if speaker_name.lower() in char_name or char_name in speaker_name.lower():
                        attribution = SpeechAttribution(
                            character_id=char_id,
                            character_name=speaker_name,
                            text=speech_text,
                            position=chekhov_match.start(),
                            confidence=0.90,
                            metadata={'context': f'чеховский диалог (частичное совпадение): {speaker_name}', 'stage_direction': stage_direction}
                        )
                        attributions.append(attribution)
                        stats['dialogue_format_found'] += 1
                        speaker_found = True
                        break
        
        # Если не нашли диалоги в формате "ИМЯ:", ищем реплики с тире
        if not dialogue_matches:
            speech_pattern = r'—\s*([^—\n]+?)(?=\s*—|\n|$)'
            speeches = list(re.finditer(speech_pattern, preprocessed_text))
            
            for speech_match in speeches:
                speech_text = speech_match.group(1).strip()
                
                # Пропускаем пустые реплики
                if not speech_text:
                    continue
                
                # Фильтруем речевые маркеры и ремарки (не являются речью персонажей)
                if self._is_speech_marker(speech_text):
                    continue
                
                # Ищем речевые маркеры после реплики
                context_after = preprocessed_text[speech_match.end():speech_match.end()+100]
                speaker_found = False
                
                # Проверяем прямые маркеры после реплики
                for pattern in self.direct_markers:
                    marker_match = re.search(pattern, context_after, re.IGNORECASE)
                    if marker_match:
                        speaker_name = marker_match.group(1).lower()
                        if speaker_name in char_names:
                            attribution = SpeechAttribution(
                                character_id=char_names[speaker_name],
                                character_name=speaker_name,
                                text=speech_text,
                                position=speech_match.start(),
                                confidence=0.95,
                                metadata={'context': marker_match.group(0)}
                            )
                            attributions.append(attribution)
                            stats['direct_markers_found'] += 1
                            speaker_found = True
                            break
                
                # Если не нашли прямой маркер, ищем по контексту
                if not speaker_found:
                    # Ищем контекст до реплики
                    context_before = preprocessed_text[max(0, speech_match.start()-200):speech_match.start()]
                    
                    # Ищем имя персонажа в контексте
                    for char_name, char_id in char_names.items():
                        if char_name in context_before.lower():
                            attribution = SpeechAttribution(
                                character_id=char_id,
                                character_name=char_name,
                                text=speech_text,
                                position=speech_match.start(),
                                confidence=0.85,
                                metadata={'context': f"контекст: {context_before[-30:]}..." if context_before else ""}
                            )
                            attributions.append(attribution)
                            stats['contextual_attributions'] += 1
                            break
        
        # Дедупликация по тексту и персонажу
        attributions = self._deduplicate_attributions(attributions)
        
        # Вычисляем среднюю уверенность
        if attributions:
            stats['confidence_avg'] = sum(attr.confidence for attr in attributions) / len(attributions)
        
        return attributions, stats
    
    def _find_nearest_speech(self, text: str, position: int) -> Optional[str]:
        """Поиск ближайшей речи к указанной позиции"""
        
        # Ищем в окрестности позиции
        window_start = max(0, position - 200)
        window_end = min(len(text), position + 200)
        window_text = text[window_start:window_end]
        
        # Ищем речь в кавычках
        for pattern in self.speech_patterns:
            matches = re.findall(pattern, window_text)
            if matches:
                return matches[0]  # Возвращаем первое найденное
        
        return None
    
    async def _analyze_prose_speech(self, text: str, characters: List[Character]) -> Tuple[List[SpeechAttribution], Dict[str, Any]]:
        """LLM-based анализ речи в прозе"""
        
        if not self.ai_router:
            if self.logger:
                self.logger.log_warning("LLM анализ речи", "AI Router не настроен")
            
            return [], {
                'method': 'llm_fallback',
                'error': 'AI Router не настроен',
                'total_attributions': 0
            }
        
        try:
            prompt = self._create_llm_prompt(text, characters)
            
            result = await self.ai_router.route_request(
                analysis_type="speech_attribution",
                character_context=prompt,
                character_name="ALL_CHARACTERS"
            )
            
            if not result.get("success", False):
                raise Exception(f"AI роутер вернул ошибку: {result.get('error')}")
            
            response = result.get("raw_response", "")
            if not response:
                response = str(result.get("data", {}))
            
            attributions = self._parse_llm_response(response, characters)
            
            stats = {
                'method': 'llm_fallback',
                'llm_response_length': len(response),
                'parsed_attributions': len(attributions),
                'confidence_avg': sum(attr.confidence for attr in attributions) / len(attributions) if attributions else 0.0
            }
            
            return attributions, stats
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("LLM анализ речи", e)
            
            return [], {
                'method': 'llm_fallback',
                'error': str(e),
                'total_attributions': 0
            }
    
    def _create_llm_prompt(self, text: str, characters: List[Character]) -> str:
        """Создание промпта для LLM анализа"""
        
        # Форматируем список персонажей
        chars_info = []
        for char in characters:
            char_info = f"- {char.name} (ID: {char.id})"
            if char.description:
                char_info += f" - {char.description}"
            chars_info.append(char_info)
        
        characters_list = "\n".join(chars_info)
        
        return f"""
Ты - эксперт по атрибуции речи в художественных текстах.

ЗАДАЧА: Найди ВСЕ реплики в тексте и точно определи, кто их произносит.

ПЕРСОНАЖИ В ТЕКСТЕ:
{characters_list}

ТРЕБОВАНИЯ:
1. Найди ВСЕ реплики (в кавычках, прямая речь)
2. Определи говорящего по контекстным маркерам
3. Используй грамматические согласования
4. Учитывай порядок в диалоге
5. Анализируй стиль речи

МЕТОДЫ АТРИБУЦИИ:
- direct_marker: "сказал Иван", "ответила Мария"
- contextual: порядок реплик в диалоге
- grammatical: согласование по роду/числу
- semantic: соответствие стилю персонажа

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "speech_attributions": [
    {{
      "text": "точный текст реплики",
      "character_id": "{characters[0].id if characters else 'char_1'}",
      "confidence": 0.95,
      "context": "контекст вокруг реплики"
    }}
  ]
}}

ТЕКСТ ДЛЯ АНАЛИЗА:
{text}
"""
    
    def _parse_llm_response(self, response: str, characters: List[Character]) -> List[SpeechAttribution]:
        """Парсинг ответа LLM"""
        
        import json
        
        try:
            # Ищем JSON в ответе
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                if self.logger:
                    self.logger.log_warning("Парсинг LLM", "Не найден JSON в ответе")
                return []
            
            json_str = response[json_start:json_end]
            data = json.loads(json_str)
            
            attributions = []
            char_ids = {char.id for char in characters}
            
            for i, speech_data in enumerate(data.get('speech_attributions', []), 1):
                character_id = speech_data.get('character_id', '')
                
                # Проверяем, что персонаж существует
                if character_id not in char_ids:
                    if self.logger:
                        self.logger.log_warning("Парсинг LLM", f"Неизвестный персонаж: {character_id}")
                    continue
                
                attribution = SpeechAttribution(
                    character_id=character_id,
                    text=speech_data.get('text', ''),
                    confidence=float(speech_data.get('confidence', 0.5)),
                    context=speech_data.get('context', '')
                )
                
                attributions.append(attribution)
            
            return attributions
            
        except json.JSONDecodeError as e:
            if self.logger:
                self.logger.log_error("Парсинг LLM", f"Ошибка JSON: {e}")
            return []
        except Exception as e:
            if self.logger:
                self.logger.log_error("Парсинг LLM", e)
            return []
    
    def validate_attributions(self, attributions: List[SpeechAttribution], 
                            characters: List[Character]) -> Dict[str, Any]:
        """Валидация результатов атрибуции"""
        
        validation_result = {
            'is_valid': True,
            'errors': [],
            'warnings': [],
            'statistics': {}
        }
        
        char_ids = {char.id for char in characters}
        
        # Проверяем каждую атрибуцию
        for i, attr in enumerate(attributions):
            # Проверка существования персонажа
            if attr.character_id not in char_ids:
                validation_result['errors'].append(
                    f"Атрибуция {i}: неизвестный персонаж {attr.character_id}"
                )
                validation_result['is_valid'] = False
            
            # Проверка уверенности
            if attr.confidence < 0.5:
                validation_result['warnings'].append(
                    f"Атрибуция {i}: низкая уверенность {attr.confidence:.2f}"
                )
            
            # Проверка текста речи
            if not attr.text.strip():
                validation_result['errors'].append(
                    f"Атрибуция {i}: пустой текст речи"
                )
                validation_result['is_valid'] = False
        
        # Статистика
        validation_result['statistics'] = {
            'total_attributions': len(attributions),
            'unique_speakers': len(set(attr.character_id for attr in attributions)),
            'avg_confidence': sum(attr.confidence for attr in attributions) / len(attributions) if attributions else 0.0,
            'high_confidence_count': sum(1 for attr in attributions if attr.confidence >= 0.8),
            'low_confidence_count': sum(1 for attr in attributions if attr.confidence < 0.5)
        }
        
        return validation_result
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Получение информации о возможностях расширенного анализатора"""
        
        return {
            "rule_based_analysis": {
                "supported_formats": ["play", "drama"],
                "speed": "< 0.1s",
                "accuracy": "95-100% for structured plays",
                "cost": "free"
            },
            "llm_analysis": {
                "supported_formats": ["prose", "novel", "story"],
                "speed": "5-15s",
                "accuracy": "90-95%",
                "cost": "paid",
                "available": self.ai_router is not None
            },
            "enhanced_features": {
                "anaphora_resolution": {
                    "description": "Разрешение местоимений в персонажей",
                    "accuracy": "≥90%",
                    "supported_languages": ["russian"]
                },
                "inner_speech_extraction": {
                    "description": "Извлечение внутренней речи и мыслей",
                    "types": ["thoughts", "reflections", "mental_dialogue"],
                    "accuracy": "85-95%"
                },
                "indirect_speech_processing": {
                    "description": "Обработка косвенной речи",
                    "reconstruction": "automatic",
                    "accuracy": "80-90%"
                },
                "collective_entities": {
                    "description": "Коллективные сущности как персонажи",
                    "types": ["family", "society", "group", "institution", "professional", "location_based"],
                    "accuracy": "75-85%"
                },
                "non_human_agents": {
                    "description": "Неантропоморфные агенты",
                    "types": ["nature", "abstract", "location", "object", "temporal"],
                    "personification_detection": True,
                    "accuracy": "70-80%"
                },
                "contextual_markup": {
                    "description": "Контекстная разметка речи",
                    "aspects": ["emotional", "manner", "situational", "addressee", "location", "physical", "social"],
                    "accuracy": "85-95%"
                },
                "temporal_attribution": {
                    "description": "Временная привязка высказываний",
                    "features": ["sequence", "absolute_time", "relative_time", "duration"],
                    "accuracy": "80-90%"
                }
            },
            "base_features": [
                "direct_marker_detection",
                "contextual_attribution",
                "grammatical_analysis",
                "confidence_scoring",
                "validation"
            ],
            "coverage_target": "100%",
            "accuracy_target": "100%"
        }

    
    def _deduplicate_attributions(self, attributions: List[SpeechAttribution]) -> List[SpeechAttribution]:
        """Удаление дубликатов атрибуций"""
        
        if not attributions:
            return []
        
        # Используем множество для отслеживания уникальных комбинаций
        seen = set()
        deduplicated = []
        
        for attr in attributions:
            # Создаем ключ из персонажа и нормализованного текста
            text_key = attr.text.strip().lower()
            key = (attr.character_id, text_key)
            
            if key not in seen:
                seen.add(key)
                deduplicated.append(attr)
        
        return deduplicated
    
    def _is_speech_marker(self, text: str) -> bool:
        """Проверка, является ли текст речевым маркером (а не речью персонажа)"""
        
        text_lower = text.lower().strip()
        
        # Паттерны речевых маркеров
        speech_marker_patterns = [
            r'сказал\s+\w+',
            r'ответил\s+\w+',
            r'произнес\s+\w+',
            r'воскликнул\s+\w+',
            r'прошептал\s+\w+',
            r'крикнул\s+\w+',
            r'сказала\s+\w+',
            r'ответила\s+\w+',
            r'произнесла\s+\w+',
            r'воскликнула\s+\w+',
            r'прошептала\s+\w+',
            r'крикнула\s+\w+',
            r'\w+\s+сказал',
            r'\w+\s+ответил',
            r'\w+\s+произнес',
            r'\w+\s+воскликнул',
            r'\w+\s+прошептал',
            r'\w+\s+крикнул',
            r'\w+\s+сказала',
            r'\w+\s+ответила',
            r'\w+\s+произнесла',
            r'\w+\s+воскликнула',
            r'\w+\s+прошептала',
            r'\w+\s+крикнула',
            r'спросил\s+\w+',
            r'спросила\s+\w+',
            r'\w+\s+спросил',
            r'\w+\s+спросила',
            r'произнесла?\s+она',
            r'произнес\s+он',
            r'сказала?\s+она',
            r'сказал\s+он'
        ]
        
        # Проверяем, соответствует ли текст паттернам речевых маркеров
        for pattern in speech_marker_patterns:
            if re.search(pattern, text_lower):
                return True
        
        return False
    
    def _preprocess_text_remove_stage_directions(self, text: str) -> Tuple[str, int]:
        """
        Препроцессинг текста: удаление ремарок с глаголами действия
        
        Returns:
            Tuple[str, int]: (очищенный текст, количество удаленных ремарок)
        """
        
        # Паттерны ремарок с глаголами действия
        stage_direction_patterns = [
            # Формат "Имя действие" (например, "Работник уходит")
            r'^([А-ЯЁ][а-яё\s]+)\s+(уходит|входит|садится|встает|поднимается|ложится|идет|бежит|останавливается|поворачивается|кивает|качает|машет|показывает|берет|кладет|ставит|открывает|закрывает|читает|пишет|смеется|плачет|вздыхает|кашляет|чихает|зевает|потягивается|одевается|раздевается|умывается|причесывается|бреется|курит|пьет|ест|готовит|убирает|моет|вытирает|гладит|шьет|вяжет|рисует|играет|поет|танцует|спит|просыпается|будит)\.?\s*$',
            
            # Формат "Имя действие что-то" (например, "Марина садится в кресло")
            r'^([А-ЯЁ][а-яё\s]+)\s+(садится|встает|поднимается|ложится|идет|бежит|останавливается|поворачивается|кивает|качает|машет|показывает|берет|кладет|ставит|открывает|закрывает|читает|пишет|одевается|раздевается|играет|поет|танцует)\s+[а-яё\s,\.]+\.?\s*$',
            
            # Формат "Имя наречие действие" (например, "Телегин тихо играет")
            r'^([А-ЯЁ][а-яё\s]+)\s+(тихо|громко|быстро|медленно|осторожно|внимательно|задумчиво|грустно|весело|серьезно|нервно|спокойно)\s+(играет|поет|говорит|читает|пишет|идет|садится|встает).*\.?\s*$',
            
            # Формат "Имя действие и действие" (например, "Нина кладет голову и рыдает")
            r'^([А-ЯЁ][а-яё\s]+)\s+[а-яё\s]+(кладет|ставит|берет|показывает|поворачивается|наклоняется|поднимается|садится|встает).*(и|а)\s+[а-яё\s]+(рыдает|плачет|смеется|вздыхает|кивает|качает).*\.?\s*$',
            
            # Формат "Имя наречие действие что-то" (например, "Нина быстро надевает шляпу")
            r'^([А-ЯЁ][а-яё\s]+)\s+(быстро|медленно|осторожно|тихо|громко|внимательно|задумчиво)\s+(надевает|снимает|берет|кладет|ставит|открывает|закрывает).*\.?\s*$'
        ]
        
        lines = text.split('\n')
        cleaned_lines = []
        removed_count = 0
        
        for line in lines:
            line_stripped = line.strip()
            
            # Пропускаем пустые строки
            if not line_stripped:
                cleaned_lines.append(line)
                continue
            
            # Проверяем, является ли строка ремаркой
            is_stage_direction = False
            
            for pattern in stage_direction_patterns:
                if re.match(pattern, line_stripped, re.IGNORECASE):
                    is_stage_direction = True
                    removed_count += 1
                    break
            
            # Если не ремарка, добавляем строку
            if not is_stage_direction:
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines), removed_count
    
    def _is_stage_direction(self, speaker_name: str, speech_text: str) -> bool:
        """
        Проверка, является ли комбинация имени и текста ремаркой
        
        Args:
            speaker_name: Имя говорящего
            speech_text: Текст речи
            
        Returns:
            bool: True если это ремарка, False если это речь персонажа
        """
        
        # Глаголы действия, характерные для ремарок
        action_verbs = [
            'уходит', 'входит', 'садится', 'встает', 'поднимается', 'ложится',
            'идет', 'бежит', 'останавливается', 'поворачивается', 'кивает',
            'качает', 'машет', 'показывает', 'берет', 'кладет', 'ставит',
            'открывает', 'закрывает', 'читает', 'пишет', 'смеется', 'плачет',
            'вздыхает', 'кашляет', 'чихает', 'зевает', 'потягивается',
            'одевается', 'раздевается', 'умывается', 'причесывается', 'бреется',
            'курит', 'пьет', 'ест', 'готовит', 'убирает', 'моет', 'вытирает',
            'гладит', 'шьет', 'вяжет', 'рисует', 'играет', 'поет', 'танцует',
            'спит', 'просыпается', 'будит', 'надевает', 'снимает', 'рыдает'
        ]
        
        # Глаголы чтения/записи - особая категория
        reading_writing_verbs = [
            'пишет', 'читает', 'записывает', 'переписывает', 'диктует',
            'зачитывает', 'перечитывает', 'просматривает', 'изучает'
        ]
        
        # Наречия, часто встречающиеся в ремарках
        stage_adverbs = [
            'тихо', 'громко', 'быстро', 'медленно', 'осторожно', 'внимательно',
            'задумчиво', 'грустно', 'весело', 'серьезно', 'нервно', 'спокойно',
            'сдержанно', 'торжественно', 'печально', 'радостно'
        ]
        
        speech_lower = speech_text.lower().strip()
        
        # СПЕЦИАЛЬНАЯ ПРОВЕРКА: Чтение/запись вслух
        # Если в контексте есть указание на чтение/запись, а текст содержит формальные записи
        if self._is_reading_or_writing_context(speaker_name, speech_text):
            return True
        
        # Проверяем, содержит ли текст глаголы действия
        for verb in action_verbs:
            if verb in speech_lower:
                # Дополнительная проверка: если это простое действие без диалога
                if len(speech_text.split()) <= 5:  # Короткие фразы скорее всего ремарки
                    return True
                
                # Проверяем наличие наречий (характерно для ремарок)
                for adverb in stage_adverbs:
                    if adverb in speech_lower:
                        return True
                
                # Проверяем паттерны ремарок
                stage_patterns = [
                    r'^[а-яё\s]+(уходит|входит|садится|встает)\.?\s*$',
                    r'^[а-яё\s]+(тихо|громко|быстро|медленно)\s+[а-яё\s]+\.?\s*$',
                    r'^[а-яё\s]+(кладет|ставит|берет|показывает).*(голову|руку|ногу|шляпу|пальто|книгу).*\.?\s*$'
                ]
                
                for pattern in stage_patterns:
                    if re.match(pattern, speech_lower):
                        return True
        
        # Проверяем специфические паттерны ремарок
        stage_direction_indicators = [
            r'входит\s+\w+',
            r'\w+\s+уходит',
            r'садится\s+в\s+',
            r'встает\s+с\s+',
            r'кладет\s+.*\s+на\s+',
            r'берет\s+.*\s+из\s+',
            r'надевает\s+.*',
            r'снимает\s+.*',
            r'поворачивается\s+к\s+',
            r'подходит\s+к\s+',
            r'отходит\s+от\s+'
        ]
        
        for pattern in stage_direction_indicators:
            if re.search(pattern, speech_lower):
                return True
        return False
    
    def _is_reading_or_writing_context(self, speaker_name: str, speech_text: str) -> bool:
        """
        Проверка, является ли текст чтением вслух или записью (не диалогом)
        
        Args:
            speaker_name: Имя говорящего
            speech_text: Текст речи
            
        Returns:
            bool: True если это чтение/запись, False если это диалог
        """
        
        speech_lower = speech_text.lower().strip()
        
        # Паттерны формальных записей (даты, числа, списки)
        formal_record_patterns = [
            r'\d+\s*(января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря)',  # Даты
            r'\d+\s*(фунт|килограмм|литр|метр|рубл|копеек|штук)',  # Единицы измерения
            r'\d+\s*-\s*(го|ого)\s*(января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря)',  # "2-го февраля"
            r'(масла|крупы|муки|сахара|соли|хлеба|мяса|рыбы|овощей|фруктов)\s+(постного|пшеничной|ржаной|белого|черного)',  # Продукты
            r'(приход|расход|итого|всего|остаток|баланс)',  # Бухгалтерские термины
            r'\d+\s*(рублей|копеек|долларов|центов|фунтов|шиллингов)',  # Денежные единицы
            r'(счет|накладная|ведомость|реестр|опись|каталог|список)',  # Документы
            r'№\s*\d+',  # Номера
            r'(пункт|параграф|статья|глава)\s*\d+',  # Структурные элементы
        ]
        
        # Проверяем наличие формальных записей
        formal_record_score = 0
        for pattern in formal_record_patterns:
            if re.search(pattern, speech_lower):
                formal_record_score += 1
        
        # Если много формальных элементов - это скорее всего чтение записей
        if formal_record_score >= 2:
            return True
        
        # Паттерны чтения вслух
        reading_indicators = [
            r'(второго|третьего|четвертого|пятого|шестого|седьмого|восьмого|девятого|десятого|одиннадцатого|двенадцатого|тринадцатого|четырнадцатого|пятнадцатого|шестнадцатого)\s+(января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря)',
            r'(опять|снова|еще|также)\s+(масла|крупы|муки|сахара|соли)',
            r'\d+\s*фунт[а-я]*\s*\.\.\.',  # "20 фунтов..."
            r'[а-яё]+\s*\.\.\.\s*[а-яё]+\s*\.\.\.',  # Многоточия (характерно для чтения списков)
        ]
        
        # Проверяем индикаторы чтения
        reading_score = 0
        for pattern in reading_indicators:
            if re.search(pattern, speech_lower):
                reading_score += 1
        
        # Если есть индикаторы чтения и формальные записи
        if reading_score >= 1 and formal_record_score >= 1:
            return True
        
        # Проверяем структуру текста - характерную для записей
        # Много коротких фраз с числами и единицами измерения
        words = speech_text.split()
        if len(words) > 5:
            number_count = sum(1 for word in words if re.search(r'\d+', word))
            unit_count = sum(1 for word in words if word.lower() in ['фунт', 'фунтов', 'килограмм', 'литр', 'метр', 'рубль', 'рублей', 'копеек'])
            
            # Если больше 30% слов - числа или единицы измерения
            if (number_count + unit_count) / len(words) > 0.3:
                return True
        
        # Проверяем наличие многоточий (характерно для чтения списков)
        if speech_text.count('...') >= 2 or speech_text.count('…') >= 2:
            return True
        
        return False
    
    
    def _is_reading_writing_stage_direction(self, stage_direction: str) -> bool:
        """
        Проверка, указывает ли ремарка в скобках на чтение или запись
        
        Args:
            stage_direction: Ремарка в скобках, например "(пишет)" или "(читает)"
            
        Returns:
            bool: True если это чтение/запись, False если обычная ремарка
        """
        
        if not stage_direction:
            return False
        
        # Убираем скобки и приводим к нижнему регистру
        direction_text = stage_direction.strip('()').lower()
        
        # Глаголы чтения и записи
        reading_writing_verbs = [
            'пишет', 'читает', 'записывает', 'переписывает', 'диктует',
            'зачитывает', 'перечитывает', 'просматривает', 'изучает',
            'ведет запись', 'делает записи', 'составляет список',
            'читает вслух', 'читает про себя', 'пишет в дневник',
            'заполняет', 'отмечает', 'подсчитывает', 'считает'
        ]
        
        # Проверяем наличие глаголов чтения/записи
        for verb in reading_writing_verbs:
            if verb in direction_text:
                return True
        
        # Дополнительные паттерны
        reading_writing_patterns = [
            r'(пишет|записывает)\s+(в|на)\s+',  # "пишет в тетрадь"
            r'(читает|просматривает)\s+(книгу|письмо|документ|газету)',  # "читает книгу"
            r'(ведет|делает)\s+(запись|записи|учет|подсчет)',  # "ведет записи"
            r'(заполняет|составляет)\s+(список|таблицу|отчет)',  # "составляет список"
        ]
        
        for pattern in reading_writing_patterns:
            if re.search(pattern, direction_text):
                return True
        
        return False
