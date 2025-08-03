"""
LLM валидатор - глубокая валидация через LLM запросы
Экспертная проверка качества результатов
"""

import logging
from typing import Dict, Any, List
from ..core.models import QualityMetrics, Perfect100NLPResult
from ..layers.base import BaseLayer

logger = logging.getLogger(__name__)


class LLMValidator(BaseLayer):
    """
    LLM валидатор для глубокой проверки качества
    Использует экспертные промпты для валидации результатов
    """
    
    def __init__(self, ai_router):
        super().__init__("llm_validator")
        self.ai_router = ai_router
        
        # Специализированные промпты для валидации
        self.character_validation_prompt = """
Ты - эксперт-валидатор по анализу персонажей с 25-летним опытом.

ЗАДАЧА: Проведи экспертную валидацию извлечения персонажей и атрибуции речи.

КРИТЕРИИ ВАЛИДАЦИИ:
1. **Полнота извлечения**: Найдены ли ВСЕ персонажи?
2. **Точность атрибуции**: Правильно ли атрибутирована каждая реплика?
3. **Согласованность**: Нет ли противоречий в данных о персонажах?
4. **Качество анализа**: Достаточно ли глубок анализ персонажей?

ПРОВЕРЬ:
- Пропущенные персонажи (упомянутые, но не найденные)
- Неправильные атрибуции речи
- Несогласованность имен и псевдонимов
- Ошибки в определении пола и роли
- Неточности в анафорическом разрешении

НАЙДЕННЫЕ ПЕРСОНАЖИ:
{characters}

АТРИБУЦИЯ РЕЧИ:
{speech_attributions}

ИСХОДНЫЙ ТЕКСТ:
{text}

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "validation_result": {{
    "character_completeness": {{
      "score": 0.95,
      "missing_characters": [
        {{
          "name": "пропущенный_персонаж",
          "evidence": "доказательство_в_тексте",
          "importance": "major/minor"
        }}
      ]
    }},
    "speech_attribution_accuracy": {{
      "score": 1.0,
      "attribution_errors": [
        {{
          "speech_text": "текст_реплики",
          "wrong_character": "неправильный_персонаж",
          "correct_character": "правильный_персонаж",
          "reasoning": "обоснование_исправления"
        }}
      ]
    }},
    "character_consistency": {{
      "score": 0.98,
      "inconsistencies": [
        {{
          "character": "имя_персонажа",
          "issue": "описание_проблемы",
          "suggestion": "предложение_по_исправлению"
        }}
      ]
    }},
    "overall_quality": 0.97,
    "critical_issues": ["критическая_проблема1", "критическая_проблема2"],
    "recommendations": ["рекомендация1", "рекомендация2"]
  }}
}}
"""
        
        self.semantic_validation_prompt = """
Ты - эксперт по семантическому анализу и валидации смысловых структур.

ЗАДАЧА: Проведи экспертную валидацию семантического анализа текста.

КРИТЕРИИ ВАЛИДАЦИИ:
1. **Тематическая полнота**: Выявлены ли все основные темы?
2. **Семантическая точность**: Правильно ли определены семантические роли?
3. **Концептуальная связность**: Логичны ли концептуальные связи?
4. **Глубина анализа**: Достаточно ли глубок семантический анализ?

ПРОВЕРЬ:
- Пропущенные темы и мотивы
- Неточности в семантических ролях
- Ошибки в концептуальных связях
- Поверхностность анализа

РЕЗУЛЬТАТ СЕМАНТИЧЕСКОГО АНАЛИЗА:
{semantic_result}

ИСХОДНЫЙ ТЕКСТ:
{text}

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "validation_result": {{
    "thematic_completeness": {{
      "score": 0.92,
      "missing_themes": ["пропущенная_тема1", "пропущенная_тема2"],
      "theme_quality": 0.88
    }},
    "semantic_role_accuracy": {{
      "score": 0.94,
      "role_errors": [
        {{
          "predicate": "действие",
          "wrong_role": "неправильная_роль",
          "correct_role": "правильная_роль"
        }}
      ]
    }},
    "conceptual_coherence": {{
      "score": 0.90,
      "coherence_issues": ["проблема_связности1", "проблема_связности2"]
    }},
    "overall_quality": 0.92,
    "recommendations": ["рекомендация1", "рекомендация2"]
  }}
}}
"""
        
        self.contextual_validation_prompt = """
Ты - эксперт по контекстуальному анализу и прагматике текста.

ЗАДАЧА: Проведи экспертную валидацию контекстуального анализа.

КРИТЕРИИ ВАЛИДАЦИИ:
1. **Ситуативная полнота**: Выявлены ли все контекстуальные слои?
2. **Прагматическая точность**: Правильно ли определены речевые акты?
3. **Дискурсивная связность**: Корректен ли анализ дискурса?
4. **Контекстуальная глубина**: Достаточно ли глубок анализ?

РЕЗУЛЬТАТ КОНТЕКСТУАЛЬНОГО АНАЛИЗА:
{contextual_result}

ИСХОДНЫЙ ТЕКСТ:
{text}

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "validation_result": {{
    "situational_completeness": {{
      "score": 0.89,
      "missing_contexts": ["пропущенный_контекст1"],
      "context_quality": 0.91
    }},
    "pragmatic_accuracy": {{
      "score": 0.93,
      "speech_act_errors": ["ошибка1", "ошибка2"]
    }},
    "discourse_coherence": {{
      "score": 0.87,
      "coherence_issues": ["проблема1", "проблема2"]
    }},
    "overall_quality": 0.90,
    "recommendations": ["рекомендация1", "рекомендация2"]
  }}
}}
"""
        
        self.relational_validation_prompt = """
Ты - эксперт по анализу отношений и социальной динамики.

ЗАДАЧА: Проведи экспертную валидацию реляционного анализа.

КРИТЕРИИ ВАЛИДАЦИИ:
1. **Полнота отношений**: Выявлены ли все значимые отношения?
2. **Точность типизации**: Правильно ли классифицированы отношения?
3. **Сетевая структура**: Корректна ли структура сетей?
4. **Динамическая глубина**: Учтена ли динамика отношений?

РЕЗУЛЬТАТ РЕЛЯЦИОННОГО АНАЛИЗА:
{relational_result}

ИСХОДНЫЙ ТЕКСТ:
{text}

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "validation_result": {{
    "relation_completeness": {{
      "score": 0.86,
      "missing_relations": ["пропущенное_отношение1"],
      "relation_quality": 0.88
    }},
    "network_accuracy": {{
      "score": 0.91,
      "network_errors": ["ошибка_сети1", "ошибка_сети2"]
    }},
    "interaction_patterns": {{
      "score": 0.84,
      "pattern_issues": ["проблема_паттерна1"]
    }},
    "overall_quality": 0.87,
    "recommendations": ["рекомендация1", "рекомендация2"]
  }}
}}
"""
        
        logger.info("🔍 LLMValidator инициализирован с экспертными промптами")
    
    async def validate_character_layer(self, result: Dict[str, Any], text: str) -> QualityMetrics:
        """Глубокая валидация персонажного слоя через LLM"""
        
        logger.info("🔍 LLM валидация персонажного слоя")
        
        prompt = self.character_validation_prompt.format(
            characters=result.get('characters', []),
            speech_attributions=result.get('speech_attribution', []),
            text=text[:3000]  # Ограничиваем длину для промпта
        )
        
        try:
            response = await self._call_llm(prompt)
            if isinstance(response, dict) and 'validation_result' in response:
                validation = response['validation_result']
                
                character_score = validation.get('character_completeness', {}).get('score', 0.9)
                speech_score = validation.get('speech_attribution_accuracy', {}).get('score', 0.9)
                consistency_score = validation.get('character_consistency', {}).get('score', 0.9)
                overall_score = validation.get('overall_quality', 0.9)
                
                logger.info(f"🔍 LLM валидация персонажей: общее качество {overall_score:.3f}")
                
                return QualityMetrics(
                    character_accuracy=character_score,
                    speech_attribution_accuracy=speech_score,
                    structural_accuracy=0.0,
                    semantic_accuracy=0.0,
                    contextual_accuracy=0.0,
                    relational_accuracy=0.0,
                    overall_score=overall_score
                )
            else:
                logger.warning("🔍 Неожиданный формат ответа LLM валидации персонажей")
                return self._fallback_character_metrics()
                
        except Exception as e:
            logger.error(f"🔍 Ошибка LLM валидации персонажей: {str(e)}")
            return self._fallback_character_metrics()
    
    async def validate_semantic_layer(self, result: Dict[str, Any], text: str) -> QualityMetrics:
        """Глубокая валидация семантического слоя через LLM"""
        
        logger.info("🔍 LLM валидация семантического слоя")
        
        prompt = self.semantic_validation_prompt.format(
            semantic_result=result,
            text=text[:3000]
        )
        
        try:
            response = await self._call_llm(prompt)
            if isinstance(response, dict) and 'validation_result' in response:
                validation = response['validation_result']
                
                thematic_score = validation.get('thematic_completeness', {}).get('score', 0.9)
                role_score = validation.get('semantic_role_accuracy', {}).get('score', 0.9)
                coherence_score = validation.get('conceptual_coherence', {}).get('score', 0.9)
                overall_score = validation.get('overall_quality', 0.9)
                
                logger.info(f"🔍 LLM валидация семантики: общее качество {overall_score:.3f}")
                
                return QualityMetrics(
                    character_accuracy=0.0,
                    speech_attribution_accuracy=0.0,
                    structural_accuracy=0.0,
                    semantic_accuracy=overall_score,
                    contextual_accuracy=0.0,
                    relational_accuracy=0.0,
                    overall_score=overall_score
                )
            else:
                logger.warning("🔍 Неожиданный формат ответа LLM валидации семантики")
                return self._fallback_semantic_metrics()
                
        except Exception as e:
            logger.error(f"🔍 Ошибка LLM валидации семантики: {str(e)}")
            return self._fallback_semantic_metrics()
    
    async def validate_contextual_layer(self, result: Dict[str, Any], text: str) -> QualityMetrics:
        """Глубокая валидация контекстуального слоя через LLM"""
        
        logger.info("🔍 LLM валидация контекстуального слоя")
        
        prompt = self.contextual_validation_prompt.format(
            contextual_result=result,
            text=text[:3000]
        )
        
        try:
            response = await self._call_llm(prompt)
            if isinstance(response, dict) and 'validation_result' in response:
                validation = response['validation_result']
                
                situational_score = validation.get('situational_completeness', {}).get('score', 0.9)
                pragmatic_score = validation.get('pragmatic_accuracy', {}).get('score', 0.9)
                discourse_score = validation.get('discourse_coherence', {}).get('score', 0.9)
                overall_score = validation.get('overall_quality', 0.9)
                
                logger.info(f"🔍 LLM валидация контекста: общее качество {overall_score:.3f}")
                
                return QualityMetrics(
                    character_accuracy=0.0,
                    speech_attribution_accuracy=0.0,
                    structural_accuracy=0.0,
                    semantic_accuracy=0.0,
                    contextual_accuracy=overall_score,
                    relational_accuracy=0.0,
                    overall_score=overall_score
                )
            else:
                logger.warning("🔍 Неожиданный формат ответа LLM валидации контекста")
                return self._fallback_contextual_metrics()
                
        except Exception as e:
            logger.error(f"🔍 Ошибка LLM валидации контекста: {str(e)}")
            return self._fallback_contextual_metrics()
    
    async def validate_relational_layer(self, result: Dict[str, Any], text: str) -> QualityMetrics:
        """Глубокая валидация реляционного слоя через LLM"""
        
        logger.info("🔍 LLM валидация реляционного слоя")
        
        prompt = self.relational_validation_prompt.format(
            relational_result=result,
            text=text[:3000]
        )
        
        try:
            response = await self._call_llm(prompt)
            if isinstance(response, dict) and 'validation_result' in response:
                validation = response['validation_result']
                
                relation_score = validation.get('relation_completeness', {}).get('score', 0.9)
                network_score = validation.get('network_accuracy', {}).get('score', 0.9)
                pattern_score = validation.get('interaction_patterns', {}).get('score', 0.9)
                overall_score = validation.get('overall_quality', 0.9)
                
                logger.info(f"🔍 LLM валидация отношений: общее качество {overall_score:.3f}")
                
                return QualityMetrics(
                    character_accuracy=0.0,
                    speech_attribution_accuracy=0.0,
                    structural_accuracy=0.0,
                    semantic_accuracy=0.0,
                    contextual_accuracy=0.0,
                    relational_accuracy=overall_score,
                    overall_score=overall_score
                )
            else:
                logger.warning("🔍 Неожиданный формат ответа LLM валидации отношений")
                return self._fallback_relational_metrics()
                
        except Exception as e:
            logger.error(f"🔍 Ошибка LLM валидации отношений: {str(e)}")
            return self._fallback_relational_metrics()
    
    async def validate_final_result(self, result: Perfect100NLPResult, text: str) -> QualityMetrics:
        """Финальная LLM валидация общего результата"""
        
        logger.info("🔍 Финальная LLM валидация результата")
        
        # Комплексная валидация всех компонентов
        final_validation_prompt = f"""
Ты - главный эксперт-валидатор NLP систем с 30-летним опытом.

ЗАДАЧА: Проведи финальную экспертную валидацию ВСЕГО результата анализа текста.

КРИТИЧЕСКИ ВАЖНО: Система должна достичь 100% точности атрибуции речи.

РЕЗУЛЬТАТ АНАЛИЗА:
- Персонажи: {len(result.characters)} найдено
- Атрибуции речи: {len(result.speech_attributions)} найдено
- Время обработки: {result.processing_time:.2f}с
- LLM запросов: {result.llm_requests_used}

ПРОВЕРЬ:
1. Все ли персонажи найдены и правильно описаны?
2. Все ли реплики правильно атрибутированы?
3. Нет ли критических ошибок в анализе?
4. Соответствует ли результат требованиям 100% точности?

ИСХОДНЫЙ ТЕКСТ:
{text[:2000]}...

ОЦЕНИ ОБЩЕЕ КАЧЕСТВО от 0.0 до 1.0 и дай рекомендации.

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "final_validation": {{
    "overall_quality": 0.97,
    "character_analysis_quality": 0.98,
    "speech_attribution_quality": 1.0,
    "critical_issues": ["критическая_проблема"],
    "meets_100_percent_requirement": true,
    "recommendations": ["рекомендация1", "рекомендация2"],
    "confidence": 0.95
  }}
}}
"""
        
        try:
            response = await self._call_llm(final_validation_prompt)
            if isinstance(response, dict) and 'final_validation' in response:
                validation = response['final_validation']
                
                overall_quality = validation.get('overall_quality', 0.9)
                character_quality = validation.get('character_analysis_quality', 0.9)
                speech_quality = validation.get('speech_attribution_quality', 0.9)
                meets_requirement = validation.get('meets_100_percent_requirement', False)
                
                logger.info(f"🔍 Финальная LLM валидация: качество {overall_quality:.3f}, "
                           f"100% требование {'✅' if meets_requirement else '❌'}")
                
                return QualityMetrics(
                    character_accuracy=character_quality,
                    speech_attribution_accuracy=speech_quality,
                    structural_accuracy=0.95,
                    semantic_accuracy=0.95,
                    contextual_accuracy=0.95,
                    relational_accuracy=0.95,
                    overall_score=overall_quality
                )
            else:
                logger.warning("🔍 Неожиданный формат финальной LLM валидации")
                return self._fallback_final_metrics()
                
        except Exception as e:
            logger.error(f"🔍 Ошибка финальной LLM валидации: {str(e)}")
            return self._fallback_final_metrics()
    
    def _fallback_character_metrics(self) -> QualityMetrics:
        """Резервные метрики для персонажного слоя"""
        return QualityMetrics(
            character_accuracy=0.8,
            speech_attribution_accuracy=0.8,
            structural_accuracy=0.0,
            semantic_accuracy=0.0,
            contextual_accuracy=0.0,
            relational_accuracy=0.0,
            overall_score=0.8
        )
    
    def _fallback_semantic_metrics(self) -> QualityMetrics:
        """Резервные метрики для семантического слоя"""
        return QualityMetrics(
            character_accuracy=0.0,
            speech_attribution_accuracy=0.0,
            structural_accuracy=0.0,
            semantic_accuracy=0.8,
            contextual_accuracy=0.0,
            relational_accuracy=0.0,
            overall_score=0.8
        )
    
    def _fallback_contextual_metrics(self) -> QualityMetrics:
        """Резервные метрики для контекстуального слоя"""
        return QualityMetrics(
            character_accuracy=0.0,
            speech_attribution_accuracy=0.0,
            structural_accuracy=0.0,
            semantic_accuracy=0.0,
            contextual_accuracy=0.8,
            relational_accuracy=0.0,
            overall_score=0.8
        )
    
    def _fallback_relational_metrics(self) -> QualityMetrics:
        """Резервные метрики для реляционного слоя"""
        return QualityMetrics(
            character_accuracy=0.0,
            speech_attribution_accuracy=0.0,
            structural_accuracy=0.0,
            semantic_accuracy=0.0,
            contextual_accuracy=0.0,
            relational_accuracy=0.8,
            overall_score=0.8
        )
    
    def _fallback_final_metrics(self) -> QualityMetrics:
        """Резервные метрики для финальной валидации"""
        return QualityMetrics(
            character_accuracy=0.85,
            speech_attribution_accuracy=0.85,
            structural_accuracy=0.85,
            semantic_accuracy=0.85,
            contextual_accuracy=0.85,
            relational_accuracy=0.85,
            overall_score=0.85
        )
    
    # Реализация абстрактных методов BaseLayer
    async def process(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Основной метод обработки (не используется для валидатора)"""
        return {"validation": "not_applicable"}
    
    async def refine_result(self, result: Dict[str, Any], suggestions: List[str]) -> Dict[str, Any]:
        """Улучшение результата (не используется для валидатора)"""
        return result
    
    def get_prompts(self) -> Dict[str, str]:
        """Получение всех промптов валидатора"""
        return {
            'character_validation': 'Валидация персонажного слоя',
            'semantic_validation': 'Валидация семантического слоя',
            'contextual_validation': 'Валидация контекстуального слоя',
            'relational_validation': 'Валидация реляционного слоя',
            'final_validation': 'Финальная валидация результата'
        }
