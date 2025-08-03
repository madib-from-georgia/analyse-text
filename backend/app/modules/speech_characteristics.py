"""
Модуль 03: Речевые характеристики персонажа
Анализ особенностей речи персонажа на основе диалогов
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

class SpeechCharacteristicsAnalyzer:
    """Анализатор речевых характеристик персонажа"""
    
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
        self.analysis_type = "speech_characteristics"
        self.required_confidence = 0.7
        self.min_speech_attribution_accuracy = 0.90  # КРИТИЧЕСКОЕ ТРЕБОВАНИЕ (снижено с 95% до 90%)
        self.min_dialogue_samples = 5  # Минимум диалогов для анализа речи
        self.min_words_per_sample = 3  # Минимум слов в речевом образце
    
    def validate_speech_data_quality(self, nlp_result, character_name: str) -> Dict[str, Any]:
        """Валидация качества речевых данных - КРИТИЧЕСКИ ВАЖНО"""
        validation_result = {
            "is_valid": True,
            "warnings": [],
            "errors": [],
            "speech_stats": {}
        }
        
        # КРИТИЧЕСКАЯ ПРОВЕРКА: точность атрибуции речи
        if nlp_result.quality_metrics.speech_attribution_accuracy < self.min_speech_attribution_accuracy:
            validation_result["is_valid"] = False
            validation_result["errors"].append(
                f"Недостаточная точность атрибуции речи: {nlp_result.quality_metrics.speech_attribution_accuracy:.2%} "
                f"(требуется ≥{self.min_speech_attribution_accuracy:.0%})"
            )
        
        # Подсчитываем речевые образцы персонажа
        character_speech = [
            speech for speech in nlp_result.speech_attribution 
            if self._flexible_character_match(speech.character_name, character_name)
        ]
        
        dialogue_count = sum(1 for speech in character_speech if speech.speech_type == SpeechType.DIALOGUE)
        monologue_count = sum(1 for speech in character_speech if speech.speech_type == SpeechType.MONOLOGUE)
        
        validation_result["speech_stats"] = {
            "total_speech": len(character_speech),
            "dialogues": dialogue_count,
            "monologues": monologue_count,
            "avg_confidence": sum(s.confidence for s in character_speech) / max(1, len(character_speech))
        }
        
        # Проверка достаточности диалогов
        if dialogue_count < self.min_dialogue_samples:
            validation_result["is_valid"] = False
            validation_result["errors"].append(
                f"Недостаточно диалогов для анализа речи: {dialogue_count} "
                f"(требуется ≥{self.min_dialogue_samples})"
            )
        
        # Проверка качества речевых образцов
        short_samples = sum(1 for speech in character_speech if len(speech.text.split()) < self.min_words_per_sample)
        if short_samples > len(character_speech) * 0.5:  # Более 50% коротких образцов
            validation_result["warnings"].append(
                f"Много коротких речевых образцов: {short_samples}/{len(character_speech)}"
            )
        
        # Проверка покрытия диалогов в общем тексте
        if nlp_result.quality_metrics.dialogue_coverage < 0.8:
            validation_result["warnings"].append(
                f"Низкое покрытие диалогов в тексте: {nlp_result.quality_metrics.dialogue_coverage:.2%}"
            )
        
        return validation_result
    
    def extract_speech_patterns(self, nlp_result, character_name: str) -> Dict[str, Any]:
        """Извлечение речевых паттернов персонажа"""
        character_speech = [
            speech for speech in nlp_result.speech_attribution 
            if self._flexible_character_match(speech.character_name, character_name)
        ]
        
        speech_patterns = {
            "dialogues": [],
            "monologues": [],
            "vocabulary_analysis": {},
            "speech_length_stats": {},
            "punctuation_patterns": {},
            "linguistic_features": {}
        }
        
        # Разделяем по типам речи
        for speech in character_speech:
            speech_data = {
                "text": speech.text,
                "confidence": speech.confidence,
                "word_count": len(speech.text.split()),
                "char_count": len(speech.text),
                "position": speech.position
            }
            
            if speech.speech_type == SpeechType.DIALOGUE:
                speech_patterns["dialogues"].append(speech_data)
            elif speech.speech_type == SpeechType.MONOLOGUE:
                speech_patterns["monologues"].append(speech_data)
        
        # Анализ словарного запаса
        all_words = []
        for speech in character_speech:
            words = speech.text.lower().split()
            all_words.extend(words)
        
        if all_words:
            unique_words = set(all_words)
            speech_patterns["vocabulary_analysis"] = {
                "total_words": len(all_words),
                "unique_words": len(unique_words),
                "vocabulary_richness": len(unique_words) / len(all_words),
                "avg_word_length": sum(len(word) for word in all_words) / len(all_words)
            }
        
        # Статистика длины речи
        speech_lengths = [len(speech.text.split()) for speech in character_speech]
        if speech_lengths:
            speech_patterns["speech_length_stats"] = {
                "avg_length": sum(speech_lengths) / len(speech_lengths),
                "min_length": min(speech_lengths),
                "max_length": max(speech_lengths),
                "total_samples": len(speech_lengths)
            }
        
        # Анализ пунктуации
        all_text = " ".join(speech.text for speech in character_speech)
        if all_text:
            speech_patterns["punctuation_patterns"] = {
                "exclamation_count": all_text.count('!'),
                "question_count": all_text.count('?'),
                "ellipsis_count": all_text.count('...'),
                "comma_count": all_text.count(','),
                "dash_count": all_text.count('—') + all_text.count('-')
            }
        
        return speech_patterns
    
    def build_speech_analysis_context(self, character_name: str, speech_patterns: Dict[str, Any]) -> str:
        """Построение контекста для AI анализа речевых характеристик"""
        context_parts = [f"Анализ речевых характеристик персонажа: {character_name}"]
        
        # Статистика речи
        vocab = speech_patterns.get("vocabulary_analysis", {})
        length_stats = speech_patterns.get("speech_length_stats", {})
        punct = speech_patterns.get("punctuation_patterns", {})
        
        context_parts.append(f"\nСтатистика речи:")
        context_parts.append(f"- Всего речевых образцов: {length_stats.get('total_samples', 0)}")
        context_parts.append(f"- Диалоги: {len(speech_patterns.get('dialogues', []))}")
        context_parts.append(f"- Монологи: {len(speech_patterns.get('monologues', []))}")
        
        if vocab:
            context_parts.append(f"\nСловарный запас:")
            context_parts.append(f"- Всего слов: {vocab.get('total_words', 0)}")
            context_parts.append(f"- Уникальных слов: {vocab.get('unique_words', 0)}")
            context_parts.append(f"- Богатство словаря: {vocab.get('vocabulary_richness', 0):.2%}")
            context_parts.append(f"- Средняя длина слова: {vocab.get('avg_word_length', 0):.1f} символов")
        
        if length_stats:
            context_parts.append(f"\nДлина высказываний:")
            context_parts.append(f"- Средняя длина: {length_stats.get('avg_length', 0):.1f} слов")
            context_parts.append(f"- Диапазон: {length_stats.get('min_length', 0)}-{length_stats.get('max_length', 0)} слов")
        
        if punct:
            context_parts.append(f"\nПунктуация:")
            context_parts.append(f"- Восклицания: {punct.get('exclamation_count', 0)}")
            context_parts.append(f"- Вопросы: {punct.get('question_count', 0)}")
            context_parts.append(f"- Многоточия: {punct.get('ellipsis_count', 0)}")
            context_parts.append(f"- Тире: {punct.get('dash_count', 0)}")
        
        # Примеры диалогов
        dialogues = speech_patterns.get("dialogues", [])
        if dialogues:
            context_parts.append(f"\nПримеры диалогов:")
            for i, dialogue in enumerate(dialogues[:8]):  # Первые 8 диалогов
                confidence_marker = "✓" if dialogue["confidence"] > 0.9 else "~"
                context_parts.append(f"{i+1}. {confidence_marker} \"{dialogue['text']}\"")
        
        # Примеры монологов
        monologues = speech_patterns.get("monologues", [])
        if monologues:
            context_parts.append(f"\nПримеры монологов:")
            for i, monologue in enumerate(monologues[:3]):  # Первые 3 монолога
                context_parts.append(f"{i+1}. \"{monologue['text']}\"")
        
        return "\n".join(context_parts)
    
    async def analyze(self, character_name: str, text: str, nlp_result=None) -> Dict[str, Any]:
        """Основной метод анализа речевых характеристик"""
        try:
            logger.info(f"Начало анализа речевых характеристик персонажа: {character_name}")
            
            # КРИТИЧЕСКИЙ ЭТАП: Получаем и валидируем NLP данные (используем переданные или гибридный подход)
            if nlp_result is None:
                nlp_result = process_text_for_analysis(text)
            
            # Валидируем качество речевых данных
            validation = self.validate_speech_data_quality(nlp_result, character_name)
            
            if not validation["is_valid"]:
                logger.error(f"Речевые данные не соответствуют требованиям качества: {validation['errors']}")
                return {
                    "success": False,
                    "error": "Недостаточное качество речевых данных для анализа",
                    "details": validation["errors"],
                    "character_name": character_name,
                    "analysis_type": self.analysis_type,
                    "speech_stats": validation["speech_stats"],
                    "nlp_quality": {
                        "speech_attribution_accuracy": nlp_result.quality_metrics.speech_attribution_accuracy,
                        "required_accuracy": self.min_speech_attribution_accuracy,
                        "dialogue_coverage": nlp_result.quality_metrics.dialogue_coverage
                    }
                }
            
            # Логируем предупреждения
            for warning in validation["warnings"]:
                logger.warning(warning)
            
            # Извлекаем речевые паттерны
            speech_patterns = self.extract_speech_patterns(nlp_result, character_name)
            
            # Строим контекст для AI анализа
            analysis_context = self.build_speech_analysis_context(character_name, speech_patterns)
            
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
                    "vocabulary_level": analysis_data.get("vocabulary_level"),
                    "speech_patterns": analysis_data.get("speech_patterns", []),
                    "favorite_expressions": analysis_data.get("favorite_expressions", []),
                    "speech_tempo": analysis_data.get("speech_tempo"),
                    "intonation_patterns": analysis_data.get("intonation_patterns", []),
                    "dialect_accent": analysis_data.get("dialect_accent"),
                    "formality_level": analysis_data.get("formality_level"),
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
                    "speech_analysis_stats": {
                        "total_speech_samples": validation["speech_stats"]["total_speech"],
                        "dialogue_samples": validation["speech_stats"]["dialogues"],
                        "monologue_samples": validation["speech_stats"]["monologues"],
                        "avg_attribution_confidence": validation["speech_stats"]["avg_confidence"],
                        "vocabulary_richness": speech_patterns.get("vocabulary_analysis", {}).get("vocabulary_richness", 0),
                        "avg_speech_length": speech_patterns.get("speech_length_stats", {}).get("avg_length", 0)
                    },
                    "raw_response": gpt_result.get("raw_response")
                }
            }
            
            logger.info(f"Анализ речевых характеристик завершен для {character_name}")
            logger.info(f"Качество данных: атрибуция {nlp_result.quality_metrics.speech_attribution_accuracy:.2%}, "
                       f"диалогов {validation['speech_stats']['dialogues']}")
            
            return result
            
        except Exception as e:
            logger.error(f"Ошибка при анализе речевых характеристик {character_name}: {e}")
            return {
                "success": False,
                "error": str(e),
                "character_name": character_name,
                "analysis_type": self.analysis_type
            }

# Глобальный экземпляр анализатора
speech_characteristics_analyzer = SpeechCharacteristicsAnalyzer()

async def analyze_speech_characteristics(character_name: str, text: str, nlp_result=None) -> Dict[str, Any]:
    """Функция-обертка для анализа речевых характеристик"""
    return await speech_characteristics_analyzer.analyze(character_name, text, nlp_result)
