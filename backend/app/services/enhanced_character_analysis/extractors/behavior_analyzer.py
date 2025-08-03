"""
Анализатор поведения персонажей
"""

import logging
import json
from typing import List, Dict, Any
from ..models import EnhancedCharacter, BehaviorAnalysis
from ..utils import save_llm_response

logger = logging.getLogger(__name__)

class BehaviorAnalyzer:
    """Анализ поведенческих проявлений персонажей"""
    
    def __init__(self, ai_router):
        self.ai_router = ai_router
        logger.info("🎭 BehaviorAnalyzer инициализирован")
    
    async def analyze_behaviors(self, text: str, characters: List[EnhancedCharacter]) -> List[BehaviorAnalysis]:
        """Анализ поведения всех персонажей"""
        
        logger.info(f"🎭 Начинаем анализ поведения для {len(characters)} персонажей")
        
        if not characters:
            logger.warning("⚠️ Нет персонажей для анализа поведения")
            return []
        
        prompt = self._create_behavior_prompt(text, characters)
        
        try:
            result = await self.ai_router.route_request(
                analysis_type="character_extraction",
                character_context=prompt,
                character_name="BEHAVIOR_ANALYSIS"
            )
            
            if not result.get("success", False):
                raise Exception(f"AI роутер вернул ошибку: {result.get('error')}")
            
            response = result.get("raw_response", "")
            if not response:
                response = str(result.get("data", {}))
            
            behaviors = self._parse_behavior_response(response, characters)
            
            logger.info(f"✅ Проанализировано {len(behaviors)} поведенческих проявлений")
            return behaviors
            
        except Exception as e:
            logger.error(f"❌ Ошибка анализа поведения: {e}")
            return []
    
    def _create_behavior_prompt(self, text: str, characters: List[EnhancedCharacter]) -> str:
        """Создание промпта для анализа поведения"""
        
        # Форматируем список персонажей
        chars_info = []
        for char in characters:
            char_info = f"- {char.name} (ID: {char.character_id})"
            if char.aliases:
                char_info += f" [также: {', '.join(char.aliases)}]"
            chars_info.append(char_info)
        
        characters_list = "\n".join(chars_info)
        
        # Создаем JSON с данными о персонажах
        characters_json = json.dumps([char.to_dict() for char in characters], ensure_ascii=False, indent=2)
        
        return f"""
Ты - психолог, специализирующийся на анализе поведения литературных персонажей.

ЗАДАЧА: Проанализируй ВСЕ поведенческие проявления всех персонажей в тексте. Для каждого персонажа найди множество поведенческих проявлений.

ПЕРСОНАЖИ В ТЕКСТЕ:
{characters_list}

ПОЛНАЯ ИНФОРМАЦИЯ О ПЕРСОНАЖАХ (в формате JSON):
{characters_json}

ТИПЫ ПОВЕДЕНИЯ ДЛЯ АНАЛИЗА:
1. physical_action - физические действия (ходьба, жесты, движения)
2. mental_state - ментальные состояния (размышления, воспоминания)
3. decision - принятие решений
4. reaction - реакции на события или других персонажей
5. habit - привычки и повторяющиеся действия

ТРЕБОВАНИЯ:
- Найди ВСЕ поведенческие проявления для КАЖДОГО персонажа (не ограничивайся первым найденным, возвращай все найденные)
- Для каждого персонажа должно быть множество проявлений поведения (не ограничивайся первым найденным, возвращай все найденные)
- Определи тип поведения
- Оцени интенсивность (0.0 - слабое, 1.0 - очень сильное)
- Укажи контекст и описание
- Найди позицию в тексте

ФОРМАТ ОТВЕТА - строго JSON:
{{
 "behaviors": [
   {{
     "character_id": "char_1_ivan",
     "action_type": "physical_action 1",
     "description": "Встал из-за стола и подошел к окну",
     "context": "После получения письма персонаж проявил беспокойство",
     "position": 150,
     "intensity": 0.7
   }},
   {{
     "character_id": "char_1_ivan",
     "action_type": "physical_action 2",
     "description": "Раскрыл окно и вздохнул",
     "context": "Попытался успокоиться",
     "position": 200,
     "intensity": 0.7
   }}
 ]
}}

ТЕКСТ ДЛЯ АНАЛИЗА:
{text}
"""
    
    def _parse_behavior_response(self, response: str, characters: List[EnhancedCharacter]) -> List[BehaviorAnalysis]:
        """Парсинг ответа LLM для анализа поведения"""
        
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                logger.error("❌ Не найден JSON в ответе анализа поведения")
                return []
            
            json_str = response[json_start:json_end]
            # Сохраняем JSON-ответ от LLM
            try:
                json_data = json.loads(json_str)
                save_llm_response(json_data, "behavior_analysis", "ALL_CHARACTERS")
            except json.JSONDecodeError:
                # Если не можем распарсить JSON, сохраняем как есть
                save_llm_response({"raw_response": json_str}, "behavior_analysis", "ALL_CHARACTERS")
            
            data = json.loads(json_str)
            
            behaviors = []
            char_ids = {char.character_id for char in characters}
            
            for i, behavior_data in enumerate(data.get('behaviors', []), 1):
                behavior_id = f"behavior_{i}"
                character_id = behavior_data.get('character_id', '')
                
                # Проверяем, что персонаж существует
                if character_id not in char_ids:
                    logger.warning(f"⚠️ Неизвестный персонаж в анализе поведения: {character_id}")
                    continue
                
                behavior = BehaviorAnalysis(
                    behavior_id=behavior_id,
                    character_id=character_id,
                    action_type=behavior_data.get('action_type', 'unknown'),
                    description=behavior_data.get('description', ''),
                    context=behavior_data.get('context', ''),
                    position=behavior_data.get('position', 0),
                    intensity=float(behavior_data.get('intensity', 0.5))
                )
                
                behaviors.append(behavior)
                logger.debug(f"🎭 Поведение: {character_id} -> {behavior.action_type}: {behavior.description[:50]}...")
            
            return behaviors
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ Ошибка парсинга JSON анализа поведения: {e}")
            return []
        except Exception as e:
            logger.error(f"❌ Ошибка обработки анализа поведения: {e}")
            return []
