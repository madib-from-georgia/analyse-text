"""
Модуль 01: Физический портрет персонажа
Анализ внешности и физических характеристик персонажа
"""

import logging
from typing import Dict, Any, List, Optional
# from ..services.ai_router import route_ai_request  # ВРЕМЕННО ОТКЛЮЧЕНО

def route_ai_request(*args, **kwargs):
    """Заглушка для route_ai_request"""
    return {"success": False, "error": "AI Router временно отключен"}
from ..services.nlp_processing import process_text_for_analysis

logger = logging.getLogger(__name__)

class PhysicalPortraitAnalyzer:
    """Анализатор физического портрета персонажа"""
    
    def __init__(self):
        self.analysis_type = "physical_portrait"
        self.required_confidence = 0.6  # Минимальная уверенность для результата
    
    def extract_character_context(self, text: str, character_name: str, nlp_result=None) -> str:
        """Извлечение контекста персонажа из текста с улучшенным поиском"""
        # Используем переданный NLP результат или выполняем анализ (гибридный подход)
        if nlp_result is None:
            nlp_result = process_text_for_analysis(text)
        
        # Улучшенный поиск персонажа в результатах NLP
        target_character = None
        character_name_lower = character_name.lower().strip()
        
        # 1. Точное совпадение
        for char in nlp_result.characters:
            if char.name.lower() == character_name_lower:
                target_character = char
                break
        
        # 2. Поиск по частям имени
        if not target_character:
            character_parts = character_name_lower.split()
            for char in nlp_result.characters:
                char_name_lower = char.name.lower()
                # Проверяем, содержит ли имя персонажа любую часть искомого имени
                for part in character_parts:
                    if len(part) > 2 and (part in char_name_lower or char_name_lower in part):
                        target_character = char
                        logger.info(f"Найден персонаж по частичному совпадению: {char.name} для {character_name}")
                        break
                if target_character:
                    break
        
        # 3. Поиск по подстрокам
        if not target_character:
            for char in nlp_result.characters:
                char_name_lower = char.name.lower()
                if (character_name_lower in char_name_lower or 
                    char_name_lower in character_name_lower):
                    if len(character_name_lower) > 3 and len(char_name_lower) > 3:
                        target_character = char
                        logger.info(f"Найден персонаж по подстроке: {char.name} для {character_name}")
                        break
        
        if not target_character:
            logger.warning(f"Персонаж {character_name} не найден в NLP результатах, используем fallback поиск")
            return self._extract_context_by_name(text, character_name)
        
        # Собираем контекст из различных источников
        context_parts = []
        
        # Добавляем речь персонажа для контекста
        character_speech = []
        for speech in nlp_result.speech_attribution:
            # Гибкое сопоставление имен в атрибуции речи
            speech_char_lower = speech.character_name.lower()
            if (speech_char_lower == character_name_lower or
                character_name_lower in speech_char_lower or
                speech_char_lower in character_name_lower or
                target_character.name.lower() == speech_char_lower):
                character_speech.append(speech.text)
        
        if character_speech:
            context_parts.append("Речь персонажа:")
            context_parts.extend(character_speech[:5])  # Первые 5 фрагментов речи
        
        # Добавляем описания из текста
        descriptions = self._find_physical_descriptions(text, character_name)
        if descriptions:
            context_parts.append("Описания внешности:")
            context_parts.extend(descriptions)
        
        # Если контекст все еще пустой, используем расширенный поиск
        if not context_parts:
            logger.info(f"Расширенный поиск контекста для {character_name}")
            extended_context = self._extract_extended_context(text, character_name, target_character)
            if extended_context:
                context_parts.append(extended_context)
        
        return "\n".join(context_parts)
    
    def _extract_context_by_name(self, text: str, character_name: str) -> str:
        """Простое извлечение контекста по имени персонажа"""
        import re
        
        # Ищем предложения, содержащие имя персонажа
        sentences = re.split(r'[.!?]+', text)
        relevant_sentences = []
        
        for sentence in sentences:
            if character_name.lower() in sentence.lower():
                relevant_sentences.append(sentence.strip())
        
        return "\n".join(relevant_sentences[:10])  # Первые 10 релевантных предложений
    
    def _find_physical_descriptions(self, text: str, character_name: str) -> List[str]:
        """Поиск физических описаний персонажа"""
        import re
        
        # Ключевые слова для физических описаний
        physical_keywords = [
            'высокий', 'низкий', 'рост', 'волосы', 'глаза', 'лицо', 'руки', 'ноги',
            'телосложение', 'фигура', 'одежда', 'костюм', 'платье', 'внешность',
            'красивый', 'некрасивый', 'молодой', 'старый', 'возраст', 'лет',
            'блондин', 'брюнет', 'рыжий', 'седой', 'кудрявый', 'прямые',
            'карие', 'голубые', 'зеленые', 'серые', 'черные', 'светлые'
        ]
        
        descriptions = []
        sentences = re.split(r'[.!?]+', text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if character_name.lower() in sentence.lower():
                # Проверяем наличие физических описаний
                if any(keyword in sentence.lower() for keyword in physical_keywords):
                    descriptions.append(sentence)
        
        return descriptions
    
    async def analyze(self, character_name: str, text: str, nlp_result=None) -> Dict[str, Any]:
        """Основной метод анализа физического портрета"""
        try:
            logger.info(f"Начало анализа физического портрета персонажа: {character_name}")
            
            # Извлекаем контекст персонажа (используем переданный NLP результат если есть)
            character_context = self.extract_character_context(text, character_name, nlp_result)
            
            if not character_context.strip():
                logger.warning(f"Не найден контекст для персонажа {character_name}")
                return {
                    "success": False,
                    "error": "Недостаточно данных о персонаже для анализа",
                    "character_name": character_name,
                    "analysis_type": self.analysis_type
                }
            
            # Анализируем с помощью AI маршрутизатора
            gpt_result = route_ai_request(
                analysis_type=self.analysis_type,
                character_context=character_context,
                character_name=character_name
            )
            
            if not gpt_result["success"]:
                logger.error(f"Ошибка анализа через Yandex GPT: {gpt_result.get('error')}")
                return {
                    "success": False,
                    "error": f"Ошибка AI анализа: {gpt_result.get('error')}",
                    "character_name": character_name,
                    "analysis_type": self.analysis_type
                }
            
            # Обрабатываем результат
            analysis_data = gpt_result["data"]
            
            # Проверяем уверенность
            confidence_score = analysis_data.get("confidence_score", 0.0)
            if confidence_score < self.required_confidence:
                logger.warning(f"Низкая уверенность в анализе: {confidence_score}")
            
            # Структурируем результат
            result = {
                "success": True,
                "character_name": character_name,
                "analysis_type": self.analysis_type,
                "data": {
                    "height": analysis_data.get("height"),
                    "build": analysis_data.get("build"),
                    "hair": analysis_data.get("hair"),
                    "eyes": analysis_data.get("eyes"),
                    "age": analysis_data.get("age"),
                    "distinctive_features": analysis_data.get("distinctive_features", []),
                    "clothing_style": analysis_data.get("clothing_style"),
                    "posture": analysis_data.get("posture"),
                    "gestures": analysis_data.get("gestures", []),
                    "confidence_score": confidence_score
                },
                "metadata": {
                    "ai_service": analysis_data.get("ai_service", "yandex_gpt"),
                    "model": analysis_data.get("model"),
                    "context_length": len(character_context),
                    "raw_response": gpt_result.get("raw_response")
                }
            }
            
            logger.info(f"Анализ физического портрета завершен для {character_name}")
            return result
            
        except Exception as e:
            logger.error(f"Ошибка при анализе физического портрета {character_name}: {e}")
            return {
                "success": False,
                "error": str(e),
                "character_name": character_name,
                "analysis_type": self.analysis_type
            }
    
    def validate_result(self, result: Dict[str, Any]) -> bool:
        """Валидация результата анализа"""
        if not result.get("success"):
            return False
        
        data = result.get("data", {})
        
        # Проверяем наличие хотя бы одного физического параметра
        physical_params = ["height", "build", "hair", "eyes", "age", "clothing_style"]
        has_physical_data = any(data.get(param) for param in physical_params)
        
        if not has_physical_data:
            logger.warning("Результат анализа не содержит физических характеристик")
            return False
        
        # Проверяем уверенность
        confidence = data.get("confidence_score", 0.0)
        if confidence < self.required_confidence:
            logger.warning(f"Низкая уверенность в результате: {confidence}")
            return False
        
        return True
    
    def format_for_display(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Форматирование результата для отображения"""
        if not result.get("success"):
            return result
        
        data = result["data"]
        formatted = {
            "character_name": result["character_name"],
            "physical_characteristics": {},
            "confidence": data.get("confidence_score", 0.0),
            "summary": []
        }
        
        # Форматируем основные характеристики
        if data.get("height"):
            formatted["physical_characteristics"]["Рост"] = data["height"]
            formatted["summary"].append(f"Рост: {data['height']}")
        
        if data.get("build"):
            formatted["physical_characteristics"]["Телосложение"] = data["build"]
            formatted["summary"].append(f"Телосложение: {data['build']}")
        
        if data.get("hair"):
            formatted["physical_characteristics"]["Волосы"] = data["hair"]
            formatted["summary"].append(f"Волосы: {data['hair']}")
        
        if data.get("eyes"):
            formatted["physical_characteristics"]["Глаза"] = data["eyes"]
            formatted["summary"].append(f"Глаза: {data['eyes']}")
        
        if data.get("age"):
            formatted["physical_characteristics"]["Возраст"] = data["age"]
            formatted["summary"].append(f"Возраст: {data['age']}")
        
        if data.get("clothing_style"):
            formatted["physical_characteristics"]["Стиль одежды"] = data["clothing_style"]
        
        if data.get("distinctive_features"):
            formatted["physical_characteristics"]["Особые приметы"] = data["distinctive_features"]
        
        return formatted
    
    def _extract_extended_context(self, text: str, character_name: str, target_character) -> str:
        """Расширенный поиск контекста персонажа"""
        import re
        
        context_parts = []
        
        # Поиск по всем возможным вариантам имени
        name_variants = [character_name.lower()]
        if target_character:
            name_variants.append(target_character.name.lower())
            # Добавляем части имени
            name_variants.extend(target_character.name.lower().split())
        
        # Поиск предложений с упоминанием персонажа
        sentences = re.split(r'[.!?]+', text)
        relevant_sentences = []
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            for variant in name_variants:
                if len(variant) > 2 and variant in sentence_lower:
                    relevant_sentences.append(sentence.strip())
                    break
        
        if relevant_sentences:
            context_parts.extend(relevant_sentences[:10])  # Первые 10 релевантных предложений
        
        return "\n".join(context_parts)
    

# Глобальный экземпляр анализатора
physical_portrait_analyzer = PhysicalPortraitAnalyzer()

async def analyze_physical_portrait(character_name: str, text: str, nlp_result=None) -> Dict[str, Any]:
    """Функция-обертка для анализа физического портрета"""
    return await physical_portrait_analyzer.analyze(character_name, text, nlp_result)
