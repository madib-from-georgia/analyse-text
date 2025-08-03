"""
UnifiedAnalyzer - объединенный анализ всех аспектов персонажей в одном запросе к LLM
"""

import json
import logging
import time
from typing import List, Dict, Any, Optional
from ..enhanced_character_analysis.models import (
    EnhancedCharacter, 
    BehaviorAnalysis, 
    EmotionAnalysis, 
    SpeechAttribution, 
    CharacterInteraction
)
from .models import UnifiedAnalysisResult, create_analysis_id
from .utils import chunked_logger, log_info, log_error, log_debug

logger = logging.getLogger(__name__)

class UnifiedAnalyzer:
    """Объединенный анализ поведения, эмоций, речи и взаимодействий в одном запросе"""
    
    def __init__(self, ai_router):
        self.ai_router = ai_router
        log_info("🎯 UnifiedAnalyzer инициализирован")
    
    async def analyze_chunk(self, chunk_text: str, chunk_id: str, 
                          characters: List[EnhancedCharacter]) -> UnifiedAnalysisResult:
        """
        Выполняет объединенный анализ одного чанка
        
        Args:
            chunk_text: Текст чанка для анализа
            chunk_id: Уникальный ID чанка
            characters: Список персонажей для анализа
            
        Returns:
            UnifiedAnalysisResult с результатами всех анализов
        """
        start_time = time.time()
        
        chunked_logger.log_chunk_processing(chunk_id, len(chunk_text), len(characters))
        
        if not characters:
            log_debug(f"⚠️ Нет персонажей для анализа в {chunk_id}")
            return UnifiedAnalysisResult(
                chunk_id=chunk_id,
                success=False,
                processing_time=time.time() - start_time,
                error_message="Нет персонажей для анализа"
            )
        
        try:
            # Создаем объединенный промпт
            prompt = self._create_unified_prompt(chunk_text, characters)
            characters_info = self._prepare_characters_info(characters)
            
            # Сохраняем промпт в файл
            chunked_logger.save_prompt(chunk_id, prompt, characters_info)
            
            # Отправляем запрос к LLM
            result = await self.ai_router.route_request(
                analysis_type="character_extraction",
                character_context=prompt,
                character_name=f"UNIFIED_ANALYSIS_{chunk_id}"
            )
            
            if not result.get("success", False):
                error_msg = f"AI роутер вернул ошибку: {result.get('error', 'Неизвестная ошибка')}"
                chunked_logger.log_chunk_error(chunk_id, error_msg)
                return UnifiedAnalysisResult(
                    chunk_id=chunk_id,
                    success=False,
                    processing_time=time.time() - start_time,
                    error_message=error_msg
                )
            
            # Извлекаем ответ
            raw_response = result.get("raw_response", "")
            if not raw_response:
                raw_response = str(result.get("data", {}))
            
            # Парсим ответ
            parsed_result = self._parse_unified_response(raw_response, chunk_id, characters)
            parsed_result.processing_time = time.time() - start_time
            
            # Сохраняем ответ в файл
            chunked_logger.save_response(chunk_id, raw_response, self._extract_parsed_data(parsed_result))
            
            # Логируем результат
            if parsed_result.success:
                findings = {
                    'behaviors': len(parsed_result.behaviors),
                    'emotions': len(parsed_result.emotions),
                    'speech': len(parsed_result.speech_attributions),
                    'interactions': len(parsed_result.interactions)
                }
                chunked_logger.log_chunk_success(chunk_id, parsed_result.processing_time, findings)
            else:
                chunked_logger.log_chunk_error(chunk_id, parsed_result.error_message or "Неизвестная ошибка парсинга")
            
            return parsed_result
            
        except Exception as e:
            error_msg = f"Критическая ошибка анализа: {str(e)}"
            log_error(f"❌ {chunk_id}: {error_msg}")
            chunked_logger.log_chunk_error(chunk_id, error_msg)
            
            return UnifiedAnalysisResult(
                chunk_id=chunk_id,
                success=False,
                processing_time=time.time() - start_time,
                error_message=error_msg
            )
    
    def _create_unified_prompt(self, chunk_text: str, characters: List[EnhancedCharacter]) -> str:
        """Создание объединенного промпта для всех 4 анализов"""
        
        # Форматируем список персонажей
        chars_info = []
        for char in characters:
            char_info = f"- {char.name} (ID: {char.character_id})"
            if char.aliases:
                char_info += f" [также: {', '.join(char.aliases)}]"
            char_info += f" - {char.gender.value}, {char.role_in_text.value}"
            chars_info.append(char_info)
        
        characters_list = "\n".join(chars_info)
        
        # Создаем JSON с данными о персонажах для референса
        characters_json = json.dumps([char.to_dict() for char in characters], ensure_ascii=False, indent=2)
        
        prompt = f"""
Ты - эксперт по анализу литературных персонажей с 20-летним опытом.

ЗАДАЧА: Выполни ПОЛНЫЙ анализ всех аспектов персонажей в данном фрагменте текста. Найди ВСЕ проявления для КАЖДОГО персонажа во ВСЕХ четырех категориях.

ПЕРСОНАЖИ В ТЕКСТЕ:
{characters_list}

РЕФЕРЕНСНАЯ ИНФОРМАЦИЯ О ПЕРСОНАЖАХ:
{characters_json}

ТРЕБОВАНИЯ ПО АНАЛИЗУ:

1. ПОВЕДЕНЧЕСКИЙ АНАЛИЗ:
   - Найди ВСЕ физические действия (движения, жесты, позы)
   - Найди ВСЕ ментальные состояния (размышления, воспоминания)
   - Найди ВСЕ решения и реакции
   - Типы: physical_action, mental_state, decision, reaction

2. ЭМОЦИОНАЛЬНЫЙ АНАЛИЗ:
   - Найди ВСЕ эмоциональные проявления
   - Определи триггеры и интенсивность (0.0-1.0)
   - Типы: joy, anger, fear, sadness, surprise, love, hate, shame, pride, etc.

3. АТРИБУЦИЯ РЕЧИ:
   - Найди ВСЕ реплики (в кавычках, после тире)
   - Определи говорящего по контексту
   - Методы: direct_marker, contextual, grammatical, semantic

4. АНАЛИЗ ВЗАИМОДЕЙСТВИЙ:
   - Найди ВСЕ взаимодействия между персонажами
   - Типы: dialogue, conflict, cooperation, romantic, familial, friendship

КРИТИЧЕСКИ ВАЖНО:
- Возвращай ВСЕ найденные элементы, не ограничивайся количеством
- Для каждого персонажа должно быть множество проявлений
- Не пропускай ни одного значимого элемента

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "behaviors": [
    {{
      "character_id": "char_1_anna",
      "action_type": "physical_action",
      "description": "Встала из-за стола и подошла к окну",
      "context": "После получения письма проявила беспокойство",
      "position": 150,
      "intensity": 0.7
    }}
  ],
  "emotions": [
    {{
      "character_id": "char_1_anna",
      "emotion_type": "anxiety",
      "intensity": 0.8,
      "trigger": "Получение тревожного письма",
      "description": "Сильное беспокойство из-за неопределенности",
      "position": 150,
      "duration": "short"
    }}
  ],
  "speech_attributions": [
    {{
      "text": "Что это может означать?",
      "character_id": "char_1_anna",
      "start_position": 200,
      "end_position": 220,
      "confidence": 0.95,
      "attribution_method": "direct_marker",
      "speech_markers": ["сказала Анна"],
      "reasoning": "Прямое указание после реплики"
    }}
  ],
  "interactions": [
    {{
      "character1_id": "char_1_anna",
      "character2_id": "char_2_vronsky",
      "interaction_type": "dialogue",
      "description": "Обсуждение содержания письма",
      "context": "Анна делится беспокойством с Вронским",
      "position": 200,
      "intensity": 0.6
    }}
  ]
}}

ФРАГМЕНТ ТЕКСТА ДЛЯ АНАЛИЗА:
{chunk_text}
"""
        
        return prompt
    
    def _prepare_characters_info(self, characters: List[EnhancedCharacter]) -> Dict[str, Any]:
        """Подготовка информации о персонажах для сохранения"""
        return {
            "characters": [char.to_dict() for char in characters],
            "characters_count": len(characters),
            "character_ids": [char.character_id for char in characters]
        }
    
    def _parse_unified_response(self, response: str, chunk_id: str, 
                              characters: List[EnhancedCharacter]) -> UnifiedAnalysisResult:
        """Парсинг объединенного ответа LLM"""
        
        try:
            # Извлекаем JSON из ответа
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                log_error(f"❌ Не найден JSON в ответе для {chunk_id}")
                return UnifiedAnalysisResult(
                    chunk_id=chunk_id,
                    success=False,
                    processing_time=0,
                    raw_llm_response=response,
                    error_message="JSON не найден в ответе LLM"
                )
            
            json_str = response[json_start:json_end]
            data = json.loads(json_str)
            
            char_ids = {char.character_id for char in characters}
            
            # Парсим поведения
            behaviors = self._parse_behaviors(data.get('behaviors', []), chunk_id, char_ids)
            
            # Парсим эмоции
            emotions = self._parse_emotions(data.get('emotions', []), chunk_id, char_ids)
            
            # Парсим речь
            speech_attributions = self._parse_speech(data.get('speech_attributions', []), chunk_id, char_ids)
            
            # Парсим взаимодействия
            interactions = self._parse_interactions(data.get('interactions', []), chunk_id, char_ids)
            
            # Определяем персонажей, найденных в чанке
            characters_found = set()
            for item_list in [behaviors, emotions, speech_attributions]:
                for item in item_list:
                    if hasattr(item, 'character_id'):
                        characters_found.add(item.character_id)
            
            for interaction in interactions:
                characters_found.add(interaction.character1_id)
                characters_found.add(interaction.character2_id)
            
            return UnifiedAnalysisResult(
                chunk_id=chunk_id,
                success=True,
                processing_time=0,  # Будет установлено позже
                behaviors=behaviors,
                emotions=emotions,
                speech_attributions=speech_attributions,
                interactions=interactions,
                raw_llm_response=response,
                characters_found_in_chunk=list(characters_found)
            )
            
        except json.JSONDecodeError as e:
            log_error(f"❌ Ошибка парсинга JSON в {chunk_id}: {e}")
            return UnifiedAnalysisResult(
                chunk_id=chunk_id,
                success=False,
                processing_time=0,
                raw_llm_response=response,
                error_message=f"Ошибка парсинга JSON: {str(e)}"
            )
        except Exception as e:
            log_error(f"❌ Ошибка обработки ответа в {chunk_id}: {e}")
            return UnifiedAnalysisResult(
                chunk_id=chunk_id,
                success=False,
                processing_time=0,
                raw_llm_response=response,
                error_message=f"Ошибка обработки: {str(e)}"
            )
    
    def _parse_behaviors(self, behaviors_data: List[Dict], chunk_id: str, 
                        char_ids: set) -> List[BehaviorAnalysis]:
        """Парсинг поведенческих данных"""
        behaviors = []
        
        for i, behavior_data in enumerate(behaviors_data, 1):
            character_id = behavior_data.get('character_id', '')
            
            if character_id not in char_ids:
                log_debug(f"⚠️ Неизвестный персонаж в поведении {chunk_id}: {character_id}")
                continue
            
            behavior = BehaviorAnalysis(
                behavior_id=create_analysis_id(chunk_id, "behavior", i),
                character_id=character_id,
                action_type=behavior_data.get('action_type', 'unknown'),
                description=behavior_data.get('description', ''),
                context=behavior_data.get('context', ''),
                position=behavior_data.get('position', 0),
                intensity=float(behavior_data.get('intensity', 0.5))
            )
            
            behaviors.append(behavior)
        
        return behaviors
    
    def _parse_emotions(self, emotions_data: List[Dict], chunk_id: str, 
                       char_ids: set) -> List[EmotionAnalysis]:
        """Парсинг эмоциональных данных"""
        emotions = []
        
        for i, emotion_data in enumerate(emotions_data, 1):
            character_id = emotion_data.get('character_id', '')
            
            if character_id not in char_ids:
                log_debug(f"⚠️ Неизвестный персонаж в эмоции {chunk_id}: {character_id}")
                continue
            
            emotion = EmotionAnalysis(
                emotion_id=create_analysis_id(chunk_id, "emotion", i),
                character_id=character_id,
                emotion_type=emotion_data.get('emotion_type', 'unknown'),
                intensity=float(emotion_data.get('intensity', 0.5)),
                trigger=emotion_data.get('trigger', ''),
                description=emotion_data.get('description', ''),
                position=emotion_data.get('position', 0),
                duration=emotion_data.get('duration', 'momentary')
            )
            
            emotions.append(emotion)
        
        return emotions
    
    def _parse_speech(self, speech_data: List[Dict], chunk_id: str, 
                     char_ids: set) -> List[SpeechAttribution]:
        """Парсинг данных речи"""
        speech_attributions = []
        
        for i, speech_item in enumerate(speech_data, 1):
            character_id = speech_item.get('character_id', '')
            
            if character_id not in char_ids:
                log_debug(f"⚠️ Неизвестный персонаж в речи {chunk_id}: {character_id}")
                continue
            
            attribution = SpeechAttribution(
                speech_id=create_analysis_id(chunk_id, "speech", i),
                text=speech_item.get('text', ''),
                character_id=character_id,
                start_position=speech_item.get('start_position', 0),
                end_position=speech_item.get('end_position', 0),
                confidence=float(speech_item.get('confidence', 0.5)),
                attribution_method=speech_item.get('attribution_method', 'unknown'),
                speech_markers=speech_item.get('speech_markers', []),
                reasoning=speech_item.get('reasoning', '')
            )
            
            speech_attributions.append(attribution)
        
        return speech_attributions
    
    def _parse_interactions(self, interactions_data: List[Dict], chunk_id: str, 
                          char_ids: set) -> List[CharacterInteraction]:
        """Парсинг данных взаимодействий"""
        interactions = []
        
        for i, interaction_data in enumerate(interactions_data, 1):
            character1_id = interaction_data.get('character1_id', '')
            character2_id = interaction_data.get('character2_id', '')
            
            # Проверяем существование персонажей
            if character1_id not in char_ids or character2_id not in char_ids:
                log_debug(f"⚠️ Неизвестные персонажи во взаимодействии {chunk_id}: {character1_id}, {character2_id}")
                continue
            
            # Избегаем самовзаимодействий
            if character1_id == character2_id:
                log_debug(f"⚠️ Самовзаимодействие в {chunk_id}: {character1_id}")
                continue
            
            interaction = CharacterInteraction(
                interaction_id=create_analysis_id(chunk_id, "interaction", i),
                character1_id=character1_id,
                character2_id=character2_id,
                interaction_type=interaction_data.get('interaction_type', 'unknown'),
                description=interaction_data.get('description', ''),
                context=interaction_data.get('context', ''),
                position=interaction_data.get('position', 0),
                intensity=float(interaction_data.get('intensity', 0.5))
            )
            
            interactions.append(interaction)
        
        return interactions
    
    def _extract_parsed_data(self, result: UnifiedAnalysisResult) -> Optional[Dict[str, Any]]:
        """Извлечение данных для сохранения в файл"""
        if not result.success:
            return None
        
        return {
            "behaviors_count": len(result.behaviors),
            "emotions_count": len(result.emotions),
            "speech_count": len(result.speech_attributions),
            "interactions_count": len(result.interactions),
            "total_findings": result.get_total_findings(),
            "characters_found": result.characters_found_in_chunk,
            "processing_time": result.processing_time
        }
    
    def _create_error_result(self, chunk_id: str, error_message: str) -> UnifiedAnalysisResult:
        """Создание результата с ошибкой"""
        return UnifiedAnalysisResult(
            chunk_id=chunk_id,
            success=False,
            processing_time=0,
            error_message=error_message
        )
