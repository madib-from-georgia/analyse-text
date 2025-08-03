"""
Анализатор взаимодействий между персонажами
"""

import logging
import json
from typing import List, Dict, Any
from ..models import EnhancedCharacter, CharacterInteraction
from ..utils import save_llm_response

logger = logging.getLogger(__name__)

class InteractionAnalyzer:
    """Анализ взаимодействий между персонажами"""
    
    def __init__(self, ai_router):
        self.ai_router = ai_router
        logger.info("🤝 InteractionAnalyzer инициализирован")
    
    async def analyze_interactions(self, text: str, characters: List[EnhancedCharacter]) -> List[CharacterInteraction]:
        """Анализ взаимодействий между всеми персонажами"""
        
        logger.info(f"🤝 Начинаем анализ взаимодействий для {len(characters)} персонажей")
        
        if len(characters) < 2:
            logger.warning("⚠️ Недостаточно персонажей для анализа взаимодействий")
            return []
        
        prompt = self._create_interaction_prompt(text, characters)
        
        try:
            result = await self.ai_router.route_request(
                analysis_type="character_extraction",
                character_context=prompt,
                character_name="INTERACTION_ANALYSIS"
            )
            
            if not result.get("success", False):
                raise Exception(f"AI роутер вернул ошибку: {result.get('error')}")
            
            response = result.get("raw_response", "")
            if not response:
                response = str(result.get("data", {}))
            
            interactions = self._parse_interaction_response(response, characters)
            
            logger.info(f"✅ Проанализировано {len(interactions)} взаимодействий")
            return interactions
            
        except Exception as e:
            logger.error(f"❌ Ошибка анализа взаимодействий: {e}")
            return []
    
    def _create_interaction_prompt(self, text: str, characters: List[EnhancedCharacter]) -> str:
        """Создание промпта для анализа взаимодействий"""
        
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
Ты - социальный психолог, специализирующийся на анализе взаимодействий между людьми.

ЗАДАЧА: Проанализируй ВСЕ взаимодействия между персонажами в тексте. Найди множество взаимодействий между парами персонажей.

ПЕРСОНАЖИ В ТЕКСТЕ:
{characters_list}

ПОЛНАЯ ИНФОРМАЦИЯ О ПЕРСОНАЖАХ (в формате JSON):
{characters_json}

ТИПЫ ВЗАИМОДЕЙСТВИЙ:
- dialogue (диалог, разговор)
- conflict (конфликт, спор, ссора)
- cooperation (сотрудничество, помощь)
- romantic (романтические отношения)
- familial (семейные отношения)
- friendship (дружба, товарищество)
- professional (деловые отношения)
- mentor_student (наставничество)
- rivalry (соперничество)
- manipulation (манипуляция, обман)

ТРЕБОВАНИЯ:
- Найди ВСЕ значимые взаимодействия между персонажами (не ограничивайся количеством, возвращай все найденные)
- Для каждой пары персонажей может быть множество взаимодействий
- Определи тип взаимодействия
- Оцени интенсивность (0.0 - слабое, 1.0 - очень сильное)
- Опиши контекст и суть взаимодействия
- Найди позицию в тексте

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "interactions": [
    {{
      "character1_id": "char_1_ivan",
      "character2_id": "char_2_maria",
      "interaction_type": "conflict",
      "description": "Спор о наследстве между братом и сестрой",
      "context": "После смерти отца возник конфликт по поводу раздела имущества",
      "position": 150,
      "intensity": 0.9
    }}
  ]
}}

ТЕКСТ ДЛЯ АНАЛИЗА:
{text}
"""
    
    def _parse_interaction_response(self, response: str, characters: List[EnhancedCharacter]) -> List[CharacterInteraction]:
        """Парсинг ответа LLM для анализа взаимодействий"""
        
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                logger.error("❌ Не найден JSON в ответе анализа взаимодействий")
                return []
            
            json_str = response[json_start:json_end]
            # Сохраняем JSON-ответ от LLM
            try:
                json_data = json.loads(json_str)
                save_llm_response(json_data, "interaction_analysis", "ALL_CHARACTERS")
            except json.JSONDecodeError:
                # Если не можем распарсить JSON, сохраняем как есть
                save_llm_response({"raw_response": json_str}, "interaction_analysis", "ALL_CHARACTERS")
            
            data = json.loads(json_str)
            
            interactions = []
            char_ids = {char.character_id for char in characters}
            
            for i, interaction_data in enumerate(data.get('interactions', []), 1):
                interaction_id = f"interaction_{i}"
                character1_id = interaction_data.get('character1_id', '')
                character2_id = interaction_data.get('character2_id', '')
                
                # Проверяем, что оба персонажа существуют
                if character1_id not in char_ids:
                    logger.warning(f"⚠️ Неизвестный персонаж 1 в взаимодействии: {character1_id}")
                    continue
                
                if character2_id not in char_ids:
                    logger.warning(f"⚠️ Неизвестный персонаж 2 в взаимодействии: {character2_id}")
                    continue
                
                # Избегаем самовзаимодействий
                if character1_id == character2_id:
                    logger.warning(f"⚠️ Попытка создать самовзаимодействие: {character1_id}")
                    continue
                
                interaction = CharacterInteraction(
                    interaction_id=interaction_id,
                    character1_id=character1_id,
                    character2_id=character2_id,
                    interaction_type=interaction_data.get('interaction_type', 'unknown'),
                    description=interaction_data.get('description', ''),
                    context=interaction_data.get('context', ''),
                    position=interaction_data.get('position', 0),
                    intensity=float(interaction_data.get('intensity', 0.5))
                )
                
                interactions.append(interaction)
                logger.debug(f"🤝 Взаимодействие: {character1_id} <-> {character2_id} ({interaction.interaction_type}): {interaction.description[:50]}...")
            
            return interactions
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ Ошибка парсинга JSON анализа взаимодействий: {e}")
            return []
        except Exception as e:
            logger.error(f"❌ Ошибка обработки анализа взаимодействий: {e}")
            return []
