"""
Анализатор эмоций персонажей
"""

import logging
import json
from typing import List, Dict, Any
from ..models import EnhancedCharacter, EmotionAnalysis
from ..utils import save_llm_response

logger = logging.getLogger(__name__)

class EmotionAnalyzer:
    """Анализ эмоциональных состояний персонажей"""
    
    def __init__(self, ai_router):
        self.ai_router = ai_router
        logger.info("😊 EmotionAnalyzer инициализирован")
    
    async def analyze_emotions(self, text: str, characters: List[EnhancedCharacter]) -> List[EmotionAnalysis]:
        """Анализ эмоций всех персонажей"""
        
        logger.info(f"😊 Начинаем анализ эмоций для {len(characters)} персонажей")
        
        if not characters:
            logger.warning("⚠️ Нет персонажей для анализа эмоций")
            return []
        
        prompt = self._create_emotion_prompt(text, characters)
        
        try:
            result = await self.ai_router.route_request(
                analysis_type="character_extraction",
                character_context=prompt,
                character_name="EMOTION_ANALYSIS"
            )
            
            if not result.get("success", False):
                raise Exception(f"AI роутер вернул ошибку: {result.get('error')}")
            
            response = result.get("raw_response", "")
            if not response:
                response = str(result.get("data", {}))
            
            emotions = self._parse_emotion_response(response, characters)
            
            logger.info(f"✅ Проанализировано {len(emotions)} эмоциональных проявлений")
            return emotions
            
        except Exception as e:
            logger.error(f"❌ Ошибка анализа эмоций: {e}")
            return []
    
    def _create_emotion_prompt(self, text: str, characters: List[EnhancedCharacter]) -> str:
        """Создание промпта для анализа эмоций"""
        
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
Ты - психолог, специализирующийся на анализе эмоций литературных персонажей.

ЗАДАЧА: Проанализируй ВСЕ эмоциональные состояния всех персонажей в тексте. Для каждого персонажа найди множество эмоциональных проявлений.

ПЕРСОНАЖИ В ТЕКСТЕ:
{characters_list}

ПОЛНАЯ ИНФОРМАЦИЯ О ПЕРСОНАЖАХ (в формате JSON):
{characters_json}

ОСНОВНЫЕ ЭМОЦИИ ДЛЯ АНАЛИЗА:
- joy (радость, счастье, восторг)
- anger (гнев, злость, раздражение)
- fear (страх, тревога, беспокойство)
- sadness (грусть, печаль, уныние)
- surprise (удивление, изумление)
- disgust (отвращение, презрение)
- love (любовь, нежность, привязанность)
- hate (ненависть, враждебность)
- shame (стыд, смущение)
- pride (гордость, самодовольство)
- guilt (вина, раскаяние)
- hope (надежда, оптимизм)
- despair (отчаяние, безнадежность)

ДЛИТЕЛЬНОСТЬ ЭМОЦИЙ:
- momentary (мгновенная)
- short (кратковременная)
- extended (продолжительная)

ТРЕБОВАНИЯ:
- Найди ВСЕ значимые эмоциональные проявления для КАЖДОГО персонажа (не ограничивайся количеством, возвращай все найденные)
- Для каждого персонажа должно быть множество эмоциональных проявлений
- Определи тип эмоции и её интенсивность (0.0-1.0)
- Укажи триггер (что вызвало эмоцию)
- Определи длительность эмоции
- Найди позицию в тексте

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "emotions": [
    {{
      "character_id": "char_1_ivan",
      "emotion_type": "anger",
      "intensity": 0.8,
      "trigger": "Получил оскорбительное письмо",
      "description": "Сильный гнев из-за несправедливых обвинений",
      "position": 150,
      "duration": "short"
    }}
  ]
}}

ТЕКСТ ДЛЯ АНАЛИЗА:
{text}
"""
    
    def _parse_emotion_response(self, response: str, characters: List[EnhancedCharacter]) -> List[EmotionAnalysis]:
        """Парсинг ответа LLM для анализа эмоций"""
        
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                logger.error("❌ Не найден JSON в ответе анализа эмоций")
                return []
            
            json_str = response[json_start:json_end]
            # Сохраняем JSON-ответ от LLM
            try:
                json_data = json.loads(json_str)
                save_llm_response(json_data, "emotion_analysis", "ALL_CHARACTERS")
            except json.JSONDecodeError:
                # Если не можем распарсить JSON, сохраняем как есть
                save_llm_response({"raw_response": json_str}, "emotion_analysis", "ALL_CHARACTERS")
            
            data = json.loads(json_str)
            
            emotions = []
            char_ids = {char.character_id for char in characters}
            
            for i, emotion_data in enumerate(data.get('emotions', []), 1):
                emotion_id = f"emotion_{i}"
                character_id = emotion_data.get('character_id', '')
                
                # Проверяем, что персонаж существует
                if character_id not in char_ids:
                    logger.warning(f"⚠️ Неизвестный персонаж в анализе эмоций: {character_id}")
                    continue
                
                emotion = EmotionAnalysis(
                    emotion_id=emotion_id,
                    character_id=character_id,
                    emotion_type=emotion_data.get('emotion_type', 'unknown'),
                    intensity=float(emotion_data.get('intensity', 0.5)),
                    trigger=emotion_data.get('trigger', ''),
                    description=emotion_data.get('description', ''),
                    position=emotion_data.get('position', 0),
                    duration=emotion_data.get('duration', 'momentary')
                )
                
                emotions.append(emotion)
                logger.debug(f"😊 Эмоция: {character_id} -> {emotion.emotion_type} ({emotion.intensity:.2f}): {emotion.description[:50]}...")
            
            return emotions
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ Ошибка парсинга JSON анализа эмоций: {e}")
            return []
        except Exception as e:
            logger.error(f"❌ Ошибка обработки анализа эмоций: {e}")
            return []
