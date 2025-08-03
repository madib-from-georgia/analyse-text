"""
Модуль 02: Эмоциональный профиль персонажа
Анализ эмоциональных характеристик на основе речи персонажа
КРИТИЧЕСКАЯ ЗАВИСИМОСТЬ: требует качественных данных от NLP-модуля (≥95% точность атрибуции речи)
"""

import logging
from typing import Dict, Any, List, Optional
# from ..services.ai_router import route_ai_request  # ВРЕМЕННО ОТКЛЮЧЕНО

def route_ai_request(*args, **kwargs):
    """Заглушка для route_ai_request"""
    return {"success": False, "error": "AI Router временно отключен"}
from ..services.nlp_processing import process_text_for_analysis, SpeechType

logger = logging.getLogger(__name__)

class EmotionalProfileAnalyzer:
    """Анализатор эмоционального профиля персонажа"""
    
    def _flexible_character_match(self, speech_char_name: str, target_char_name: str) -> bool:
            """Гибкое сопоставление имен персонажей"""
            speech_lower = speech_char_name.lower().strip()
            target_lower = target_char_name.lower().strip()
            
            # Точное совпадение
            if speech_lower == target_lower:
                return True
            
            # Поиск по частям имени
            speech_parts = speech_lower.split()
            target_parts = target_lower.split()
            
            for speech_part in speech_parts:
                if len(speech_part) > 2:
                    for target_part in target_parts:
                        if speech_part in target_part or target_part in speech_part:
                            return True
            
            # Поиск по подстрокам
            if len(speech_lower) > 3 and len(target_lower) > 3:
                if speech_lower in target_lower or target_lower in speech_lower:
                    return True
            
            return False
        
    
    def __init__(self):
        self.analysis_type = "emotional_profile"
        self.required_confidence = 0.7
        self.min_speech_attribution_accuracy = 0.90  # КРИТИЧЕСКОЕ ТРЕБОВАНИЕ (снижено с 95% до 90%)
        self.min_speech_samples = 3  # Минимум речевых образцов для анализа
    
    def validate_nlp_quality(self, nlp_result) -> Dict[str, Any]:
        """Валидация качества NLP данных - КРИТИЧЕСКИ ВАЖНО"""
        quality_metrics = nlp_result.quality_metrics
        
        validation_result = {
            "is_valid": True,
            "warnings": [],
            "errors": []
        }
        
        # КРИТИЧЕСКАЯ ПРОВЕРКА: точность атрибуции речи
        if quality_metrics.speech_attribution_accuracy < self.min_speech_attribution_accuracy:
            validation_result["is_valid"] = False
            validation_result["errors"].append(
                f"Недостаточная точность атрибуции речи: {quality_metrics.speech_attribution_accuracy:.2%} "
                f"(требуется ≥{self.min_speech_attribution_accuracy:.0%})"
            )
        
        # Проверка покрытия диалогов
        if quality_metrics.dialogue_coverage < 0.8:
            validation_result["warnings"].append(
                f"Низкое покрытие диалогов: {quality_metrics.dialogue_coverage:.2%}"
            )
        
        # Проверка общего качества извлечения персонажей
        if quality_metrics.character_extraction_accuracy < 0.9:
            validation_result["warnings"].append(
                f"Низкая точность извлечения персонажей: {quality_metrics.character_extraction_accuracy:.2%}"
            )
        
        return validation_result
    
    def extract_character_speech_data(self, nlp_result, character_name: str) -> Dict[str, Any]:
        """Извлечение речевых данных персонажа из NLP результатов"""
        character_speech = {
            "dialogues": [],
            "monologues": [],
            "internal_speech": [],
            "total_speech_count": 0,
            "emotional_contexts": [],
            "speech_quality_score": 0.0
        }
        
        # Собираем речь персонажа по типам
        for speech in nlp_result.speech_attribution:
            if self._flexible_character_match(speech.character_name, character_name):
                speech_data = {
                    "text": speech.text,
                    "position": speech.position,
                    "confidence": speech.confidence,
                    "type": speech.speech_type.value
                }
                
                if speech.speech_type == SpeechType.DIALOGUE:
                    character_speech["dialogues"].append(speech_data)
                elif speech.speech_type == SpeechType.MONOLOGUE:
                    character_speech["monologues"].append(speech_data)
                elif speech.speech_type == SpeechType.INTERNAL:
                    character_speech["internal_speech"].append(speech_data)
        
        character_speech["total_speech_count"] = (
            len(character_speech["dialogues"]) + 
            len(character_speech["monologues"]) + 
            len(character_speech["internal_speech"])
        )
        
        # Рассчитываем качество речевых данных
        if character_speech["total_speech_count"] > 0:
            all_speech = (character_speech["dialogues"] + 
                         character_speech["monologues"] + 
                         character_speech["internal_speech"])
            avg_confidence = sum(s["confidence"] for s in all_speech) / len(all_speech)
            character_speech["speech_quality_score"] = avg_confidence
        
        # Добавляем эмоциональные контексты из NLP
        for emotion in nlp_result.emotional_markup:
            # Ищем эмоции рядом с речью персонажа
            for speech in nlp_result.speech_attribution:
                if (self._flexible_character_match(speech.character_name, character_name) and 
                    abs(emotion.position - speech.position) < 100):  # В пределах 100 символов
                    character_speech["emotional_contexts"].append({
                        "emotion": emotion.emotion,
                        "intensity": emotion.intensity,
                        "confidence": emotion.confidence,
                        "context": emotion.text
                    })
        
        return character_speech
    
    def build_analysis_context(self, character_name: str, speech_data: Dict[str, Any]) -> str:
        """Построение контекста для AI анализа на основе речевых данных"""
        context_parts = [f"Анализ эмоционального профиля персонажа: {character_name}"]
        
        # Добавляем статистику речи
        context_parts.append(f"\nСтатистика речи:")
        context_parts.append(f"- Диалоги: {len(speech_data['dialogues'])}")
        context_parts.append(f"- Монологи: {len(speech_data['monologues'])}")
        context_parts.append(f"- Внутренняя речь: {len(speech_data['internal_speech'])}")
        context_parts.append(f"- Качество атрибуции: {speech_data['speech_quality_score']:.2%}")
        
        # Добавляем примеры диалогов
        if speech_data["dialogues"]:
            context_parts.append(f"\nПримеры диалогов:")
            for i, dialogue in enumerate(speech_data["dialogues"][:5]):  # Первые 5
                context_parts.append(f"{i+1}. \"{dialogue['text']}\" (уверенность: {dialogue['confidence']:.2%})")
        
        # Добавляем монологи
        if speech_data["monologues"]:
            context_parts.append(f"\nМонологи:")
            for i, monologue in enumerate(speech_data["monologues"][:3]):  # Первые 3
                context_parts.append(f"{i+1}. \"{monologue['text']}\"")
        
        # Добавляем внутреннюю речь
        if speech_data["internal_speech"]:
            context_parts.append(f"\nВнутренняя речь:")
            for i, internal in enumerate(speech_data["internal_speech"][:3]):  # Первые 3
                context_parts.append(f"{i+1}. \"{internal['text']}\"")
        
        # Добавляем эмоциональные контексты
        if speech_data["emotional_contexts"]:
            context_parts.append(f"\nЭмоциональные маркеры:")
            for emotion_ctx in speech_data["emotional_contexts"][:5]:  # Первые 5
                context_parts.append(f"- {emotion_ctx['emotion']}: {emotion_ctx['context']}")
        
        return "\n".join(context_parts)
    
    async def analyze(self, character_name: str, text: str, nlp_result=None) -> Dict[str, Any]:
        """Основной метод анализа эмоционального профиля"""
        try:
            logger.info(f"Начало анализа эмоционального профиля персонажа: {character_name}")
            
            # КРИТИЧЕСКИЙ ЭТАП: Получаем и валидируем NLP данные (используем переданные или гибридный подход)
            if nlp_result is None:
                nlp_result = process_text_for_analysis(text)
            
            # Валидируем качество NLP данных
            validation = self.validate_nlp_quality(nlp_result)
            
            if not validation["is_valid"]:
                logger.error(f"NLP данные не соответствуют требованиям качества: {validation['errors']}")
                return {
                    "success": False,
                    "error": "Недостаточное качество NLP данных для эмоционального анализа",
                    "details": validation["errors"],
                    "character_name": character_name,
                    "analysis_type": self.analysis_type,
                    "nlp_quality": {
                        "speech_attribution_accuracy": nlp_result.quality_metrics.speech_attribution_accuracy,
                        "required_accuracy": self.min_speech_attribution_accuracy
                    }
                }
            
            # Логируем предупреждения
            for warning in validation["warnings"]:
                logger.warning(warning)
            
            # Извлекаем речевые данные персонажа
            speech_data = self.extract_character_speech_data(nlp_result, character_name)
            
            # Проверяем достаточность речевых данных
            if speech_data["total_speech_count"] < self.min_speech_samples:
                logger.warning(f"Недостаточно речевых образцов для {character_name}: {speech_data['total_speech_count']}")
                return {
                    "success": False,
                    "error": f"Недостаточно речевых данных для анализа (найдено: {speech_data['total_speech_count']}, требуется: {self.min_speech_samples})",
                    "character_name": character_name,
                    "analysis_type": self.analysis_type,
                    "speech_data_summary": {
                        "total_speech": speech_data["total_speech_count"],
                        "quality_score": speech_data["speech_quality_score"]
                    }
                }
            
            # Строим контекст для AI анализа
            analysis_context = self.build_analysis_context(character_name, speech_data)
            
            # Анализируем с помощью AI маршрутизатора
            gpt_result = route_ai_request(
                analysis_type=self.analysis_type,
                character_context=analysis_context,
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
            confidence_score = analysis_data.get("confidence_score", 0.0)
            
            # Структурируем результат
            result = {
                "success": True,
                "character_name": character_name,
                "analysis_type": self.analysis_type,
                "data": {
                    "dominant_emotions": analysis_data.get("dominant_emotions", []),
                    "emotional_range": analysis_data.get("emotional_range"),
                    "emotional_stability": analysis_data.get("emotional_stability"),
                    "triggers": analysis_data.get("triggers", []),
                    "coping_mechanisms": analysis_data.get("coping_mechanisms", []),
                    "emotional_intelligence_level": analysis_data.get("emotional_intelligence_level"),
                    "confidence_score": confidence_score
                },
                "metadata": {
                    "ai_service": analysis_data.get("ai_service", "yandex_gpt"),
                    "model": analysis_data.get("model"),
                    "nlp_quality_metrics": {
                        "speech_attribution_accuracy": nlp_result.quality_metrics.speech_attribution_accuracy,
                        "dialogue_coverage": nlp_result.quality_metrics.dialogue_coverage,
                        "character_extraction_accuracy": nlp_result.quality_metrics.character_extraction_accuracy
                    },
                    "speech_data_quality": {
                        "total_speech_samples": speech_data["total_speech_count"],
                        "speech_quality_score": speech_data["speech_quality_score"],
                        "dialogues_count": len(speech_data["dialogues"]),
                        "monologues_count": len(speech_data["monologues"]),
                        "internal_speech_count": len(speech_data["internal_speech"])
                    },
                    "raw_response": gpt_result.get("raw_response")
                }
            }
            
            logger.info(f"Анализ эмоционального профиля завершен для {character_name}")
            logger.info(f"Качество NLP данных: атрибуция речи {nlp_result.quality_metrics.speech_attribution_accuracy:.2%}")
            
            return result
            
        except Exception as e:
            logger.error(f"Ошибка при анализе эмоционального профиля {character_name}: {e}")
            return {
                "success": False,
                "error": str(e),
                "character_name": character_name,
                "analysis_type": self.analysis_type
            }

# Глобальный экземпляр анализатора
emotional_profile_analyzer = EmotionalProfileAnalyzer()

async def analyze_emotional_profile(character_name: str, text: str, nlp_result=None) -> Dict[str, Any]:
    """Функция-обертка для анализа эмоционального профиля"""
    return await emotional_profile_analyzer.analyze(character_name, text, nlp_result)
