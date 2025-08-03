"""
Экстрактор для комплексного извлечения персонажей
"""

import logging
import json
from typing import List, Dict, Any
from ..models import EnhancedCharacter, Gender, RoleInText, create_character_id, parse_gender, parse_role
from ..utils import save_llm_response

from ...llm_nlp.monitoring.log_formatter import start_analysis_block, end_analysis_block
logger = logging.getLogger(__name__)

class CharacterExtractor:
    """Комплексное извлечение персонажей с расширенной информацией"""
    
    def __init__(self, ai_router):
        self.ai_router = ai_router
        logger.info("🎭 CharacterExtractor инициализирован")
    
    async def extract_characters(self, text: str) -> List[EnhancedCharacter]:
        """Извлечение всех персонажей с полной информацией"""
        
        
        start_analysis_block(logger, "Комплексное извлечение персонажей")
        
        prompt = self._create_extraction_prompt(text)
        try:
            # Отправляем запрос к LLM
            result = await self.ai_router.route_request(
                analysis_type="character_extraction",
                character_context=prompt,
                character_name="ALL_CHARACTERS"
            )
            
            if not result.get("success", False):
                raise Exception(f"AI роутер вернул ошибку: {result.get('error', 'Неизвестная ошибка')}")
            
            # Извлекаем ответ
            response = result.get("raw_response", "")
            if not response:
                response = str(result.get("data", {}))
            
            # Парсим ответ
            characters = self._parse_characters_response(response, text)
            
            
            logger.info(f"✅ Извлечено {len(characters)} персонажей")
            end_analysis_block(logger, "Комплексное извлечение персонажей")
            return characters
        except Exception as e:
            logger.error(f"❌ Ошибка извлечения персонажей: {e}")
            return []
    
    def _create_extraction_prompt(self, text: str) -> str:
        """Создание промпта для извлечения персонажей"""
        start_analysis_block(logger, "Создание промпта для извлечения персонажей")
        logger.info(f"📄 Длина текста: {len(text)} символов")
        
        prompt = f"""
Ты - эксперт-филолог с 20-летним опытом анализа персонажей художественных произведений.

ЗАДАЧА: Найди ВСЕХ персонажей в тексте с максимальной точностью и полной информацией.

ТРЕБОВАНИЯ:
1. Найди ВСЕ упоминания персонажей (прямые и косвенные)
2. Определи основное имя и все альтернативные формы
3. Установи пол персонажа (мужской/женский/неизвестный)
4. Определи роль в тексте (главный/второстепенный/эпизодический)
5. Оцени социальный статус и важность
6. Подсчитай упоминания и найди первое упоминание

АНАЛИЗИРУЙ:
- Имена, фамилии, отчества, прозвища
- Местоимения и их связи с персонажами
- Социальные роли, профессии, титулы
- Родственные связи и отношения
- Коллективные сущности (семья, народ)

ФОРМАТ ОТВЕТА - строго JSON:
{{
 "characters": [
   {{
     "name": "Основное имя персонажа",
     "aliases": ["альтернативные имена", "прозвища"],
     "description": "Краткое описание роли и характеристик",
     "gender": "male/female/unknown",
     "role_in_text": "main/secondary/episodic",
     "social_status": "описание социального положения",
     "importance": 0.9,
     "mentions": ["первое упоминание", "второе упоминание"]
   }}
 ]
}}

ТЕКСТ ДЛЯ АНАЛИЗА:
{text}
"""
        
        logger.info(f"✅ Промпт создан, длина: {len(prompt)} символов")
        end_analysis_block(logger, "Создание промпта для извлечения персонажей")
        return prompt
    
    def _parse_characters_response(self, response: str, original_text: str) -> List[EnhancedCharacter]:
        """Парсинг ответа LLM и создание объектов персонажей"""
        start_analysis_block(logger, "Парсинг ответа LLM и создание персонажей")
        logger.info(f"📄 Длина ответа LLM: {len(response)} символов")
        
        try:
            # Извлекаем JSON из ответа
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                logger.error("❌ Не найден JSON в ответе LLM")
                end_analysis_block(logger, "Парсинг ответа LLM и создание персонажей")
                return []
            
            json_str = response[json_start:json_end]
            # Сохраняем JSON-ответ от LLM
            try:
                json_data = json.loads(json_str)
                save_llm_response(json_data, "character_extraction", "ALL_CHARACTERS")
            except json.JSONDecodeError:
                # Если не можем распарсить JSON, сохраняем как есть
                save_llm_response({"raw_response": json_str}, "character_extraction", "ALL_CHARACTERS")
            
            data = json.loads(json_str)
            
            characters = []
            char_list = data.get('characters', [])
            logger.info(f"👥 Найдено персонажей в ответе: {len(char_list)}")
            
            for i, char_data in enumerate(char_list, 1):
                logger.info(f"🔄 Обрабатываем персонажа {i}: {char_data.get('name', 'unknown')}")
                
                # Создаем уникальный ID
                character_id = create_character_id(char_data.get('name', 'unknown'), i)
                
                # Определяем пол
                gender = parse_gender(char_data.get('gender', 'unknown'))
                
                # Определяем роль
                role = parse_role(char_data.get('role_in_text', 'episodic'))
                
                # Находим позицию первого упоминания
                first_position = self._find_first_mention_position(
                    original_text,
                    char_data.get('name', ''),
                    char_data.get('aliases', [])
                )
                
                # Подсчитываем упоминания
                total_mentions = self._count_total_mentions(
                    original_text,
                    char_data.get('name', ''),
                    char_data.get('aliases', [])
                )
                
                character = EnhancedCharacter(
                    name=char_data.get('name', ''),
                    aliases=char_data.get('aliases', []),
                    description=char_data.get('description', ''),
                    importance=float(char_data.get('importance', 0.5)),
                    first_mention_position=first_position,
                    total_mentions=total_mentions,
                    character_id=character_id,
                    gender=gender,
                    role_in_text=role,
                    social_status=char_data.get('social_status', '')
                )
                
                characters.append(character)
                logger.info(f"📝 Персонаж: {character.name} ({character.gender.value}, {character.role_in_text.value}, важность: {character.importance:.2f})")
            
            # Сортируем по важности
            characters.sort(key=lambda x: x.importance, reverse=True)
            logger.info(f"✅ Создано {len(characters)} персонажей")
            
            end_analysis_block(logger, "Парсинг ответа LLM и создание персонажей")
            return characters
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ Ошибка парсинга JSON: {e}")
            logger.error(f"Ответ LLM: {response}")
            end_analysis_block(logger, "Парсинг ответа LLM и создание персонажей")
            return []
        except Exception as e:
            logger.error(f"❌ Ошибка обработки ответа: {e}")
            end_analysis_block(logger, "Парсинг ответа LLM и создание персонажей")
            return []
    
    def _find_first_mention_position(self, text: str, name: str, aliases: List[str]) -> int:
        """Находит позицию первого упоминания персонажа"""
        start_analysis_block(logger, "Поиск позиции первого упоминания персонажа")
        logger.info(f"🔍 Ищем первое упоминание для: {name}")
        logger.info(f"📝 Алиасы: {aliases}")
        
        all_names = [name] + aliases
        positions = []
        
        for char_name in all_names:
            if char_name:
                pos = text.lower().find(char_name.lower())
                if pos != -1:
                    positions.append(pos)
                    logger.info(f"📍 Найдено упоминание '{char_name}' на позиции {pos}")
        
        first_position = min(positions) if positions else -1
        logger.info(f"🎯 Первая позиция упоминания: {first_position}")
        end_analysis_block(logger, "Поиск позиции первого упоминания персонажа")
        
        return first_position
    
    def _count_total_mentions(self, text: str, name: str, aliases: List[str]) -> int:
        """Подсчитывает общее количество упоминаний персонажа"""
        start_analysis_block(logger, "Подсчет общего количества упоминаний персонажа")
        logger.info(f"🔍 Подсчитываем упоминания для: {name}")
        logger.info(f"📝 Алиасы: {aliases}")
        
        all_names = [name] + aliases
        total_count = 0
        text_lower = text.lower()
        
        for char_name in all_names:
            if char_name:
                count = text_lower.count(char_name.lower())
                total_count += count
                logger.info(f"🔢 Упоминаний '{char_name}': {count}")
        
        logger.info(f"📊 Общее количество упоминаний: {total_count}")
        end_analysis_block(logger, "Подсчет общего количества упоминаний персонажа")
        
        return total_count
