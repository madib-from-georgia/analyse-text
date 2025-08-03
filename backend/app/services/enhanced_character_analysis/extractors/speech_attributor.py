"""
Анализатор для атрибуции речи персонажам
"""

import logging
import json
from typing import List, Dict, Any
from ..models import EnhancedCharacter, SpeechAttribution
from ..utils import save_llm_response

logger = logging.getLogger(__name__)

class SpeechAttributor:
    """Атрибуция речи персонажам"""
    
    def __init__(self, ai_router):
        self.ai_router = ai_router
        logger.info("🗣️ SpeechAttributor инициализирован")
    
    async def attribute_speech(self, text: str, characters: List[EnhancedCharacter]) -> List[SpeechAttribution]:
        """Атрибуция всех реплик персонажам"""
        
        logger.info(f"🗣️ Начинаем атрибуцию речи для {len(characters)} персонажей")
        
        if not characters:
            logger.warning("⚠️ Нет персонажей для атрибуции речи")
            return []
        
        prompt = self._create_attribution_prompt(text, characters)
        
        try:
            result = await self.ai_router.route_request(
                analysis_type="character_extraction",
                character_context=prompt,
                character_name="SPEECH_ATTRIBUTION"
            )
            
            if not result.get("success", False):
                raise Exception(f"AI роутер вернул ошибку: {result.get('error')}")
            
            response = result.get("raw_response", "")
            if not response:
                response = str(result.get("data", {}))
            
            attributions = self._parse_speech_response(response, characters)
            
            logger.info(f"✅ Атрибутировано {len(attributions)} реплик")
            return attributions
            
        except Exception as e:
            logger.error(f"❌ Ошибка атрибуции речи: {e}")
            return []
    
    def _create_attribution_prompt(self, text: str, characters: List[EnhancedCharacter]) -> str:
        """Создание промпта для атрибуции речи"""
        
        # Форматируем список персонажей
        chars_info = []
        for char in characters:
            char_info = f"- {char.name} (ID: {char.character_id})"
            if char.aliases:
                char_info += f" [также: {', '.join(char.aliases)}]"
            char_info += f" - {char.gender.value}, {char.role_in_text.value}"
            chars_info.append(char_info)
        
        characters_list = "\n".join(chars_info)
        
        # Создаем JSON с данными о персонажах
        characters_json = json.dumps([char.to_dict() for char in characters], ensure_ascii=False, indent=2)
        
        return f"""
Ты - эксперт по атрибуции речи в художественных текстах.

ЗАДАЧА: Найди ВСЕ реплики в тексте и точно определи, кто их произносит. Для каждого персонажа найди множество реплик.

ПЕРСОНАЖИ В ТЕКСТЕ:
{characters_list}

ПОЛНАЯ ИНФОРМАЦИЯ О ПЕРСОНАЖАХ (в формате JSON):
{characters_json}

ТРЕБОВАНИЯ:
1. Найди ВСЕ реплики (в кавычках, после тире) - не ограничивайся количеством, возвращай все найденные
2. Для каждого персонажа должно быть множество реплик
3. Определи говорящего по контекстным маркерам
4. Используй грамматические согласования
5. Учитывай порядок в диалоге
6. Анализируй стиль речи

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
      "character_id": "char_1_ivan",
      "start_position": 150,
      "end_position": 200,
      "confidence": 0.95,
      "attribution_method": "direct_marker",
      "speech_markers": ["сказал Иван"],
      "reasoning": "Прямое указание 'сказал Иван' после реплики"
    }}
  ]
}}

ТЕКСТ ДЛЯ АНАЛИЗА:
{text}
"""
    
    def _parse_speech_response(self, response: str, characters: List[EnhancedCharacter]) -> List[SpeechAttribution]:
        """Парсинг ответа LLM для атрибуции речи"""
        
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                logger.error("❌ Не найден JSON в ответе атрибуции речи")
                return []
            
            json_str = response[json_start:json_end]
            # Сохраняем JSON-ответ от LLM
            try:
                json_data = json.loads(json_str)
                save_llm_response(json_data, "speech_attribution", "ALL_CHARACTERS")
            except json.JSONDecodeError:
                # Если не можем распарсить JSON, сохраняем как есть
                save_llm_response({"raw_response": json_str}, "speech_attribution", "ALL_CHARACTERS")
            
            data = json.loads(json_str)
            
            attributions = []
            char_ids = {char.character_id for char in characters}
            
            for i, speech_data in enumerate(data.get('speech_attributions', []), 1):
                speech_id = f"speech_{i}"
                character_id = speech_data.get('character_id', '')
                
                # Проверяем, что персонаж существует
                if character_id not in char_ids:
                    logger.warning(f"⚠️ Неизвестный персонаж в атрибуции: {character_id}")
                    continue
                
                attribution = SpeechAttribution(
                    speech_id=speech_id,
                    text=speech_data.get('text', ''),
                    character_id=character_id,
                    start_position=speech_data.get('start_position', 0),
                    end_position=speech_data.get('end_position', 0),
                    confidence=float(speech_data.get('confidence', 0.5)),
                    attribution_method=speech_data.get('attribution_method', 'unknown'),
                    speech_markers=speech_data.get('speech_markers', []),
                    reasoning=speech_data.get('reasoning', '')
                )
                
                attributions.append(attribution)
                logger.debug(f"🗣️ Реплика: '{attribution.text[:50]}...' -> {character_id}")
            
            return attributions
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ Ошибка парсинга JSON атрибуции речи: {e}")
            return []
        except Exception as e:
            logger.error(f"❌ Ошибка обработки атрибуции речи: {e}")
            return []
