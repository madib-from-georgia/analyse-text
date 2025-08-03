"""
Структурный слой - анализ жанра, структуры и навигации
"""

from typing import Dict, Any, List
import json
import logging
from .base import BaseLayer

logger = logging.getLogger(__name__)


class StructuralLayer(BaseLayer):
    """Слой структурного анализа (жанр, структура, навигация)"""
    
    def __init__(self, ai_router):
        super().__init__(ai_router)
        self.layer_name = "structural"
    
    async def process(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Структурный анализ в 2 запроса (оптимизировано)"""
        
        self._log_processing_start(len(text), list(context.keys()))
        
        # Запрос 1: Комбинированный структурный анализ
        combined_result = await self._combined_structural_analysis(text)
        
        # Запрос 2: Валидация и уточнение (при необходимости)
        if self._needs_refinement(combined_result):
            refined_result = await self._refine_structural_analysis(text, combined_result)
            result = refined_result
        else:
            result = combined_result
        
        quality_score = self._extract_quality_score(result)
        self._log_processing_end(len(result), quality_score)
        
        return result
    
    async def _combined_structural_analysis(self, text: str) -> Dict[str, Any]:
        """Комбинированный структурный анализ в одном запросе"""
        
        prompt = self._get_combined_structural_prompt(text)
        
        try:
            response = await self._call_llm(prompt)
            if isinstance(response, dict):
                return response
            else:
                # Если ответ не dict, пытаемся распарсить как JSON
                return await self._safe_json_parse(str(response))
        except Exception as e:
            logger.error(f"Ошибка структурного анализа: {e}")
            # Возвращаем базовую структуру
            return self._get_fallback_structural_result()
    
    def _get_combined_structural_prompt(self, text: str) -> str:
        """Комбинированный промпт для структурного анализа"""
        
        return f"""
Ты - эксперт по структурному анализу художественных текстов.

ЗАДАЧА: Выполни ПОЛНЫЙ структурный анализ в одном запросе.

АНАЛИЗИРУЙ:
1. **Жанровое детектирование**:
   - Определение жанра и поджанровой специфики
   - Адаптация алгоритмов под жанр
   - Гибридная обработка смешанных жанров

2. **Структурное парсирование**:
   - Повествовательная форма (1-е/3-е лицо)
   - Временная структура (хронология, флешбеки)
   - Композиционные единицы (части, главы, сцены)
   - Текстовые типы (диалоги, монологи, авторский текст)

3. **Навигационное картирование**:
   - Структурная иерархия (части → главы → сцены → абзацы)
   - Позиционирование всех текстовых элементов
   - Границы сегментов
   - Метаданные структуры

ФОРМАТ ВЫВОДА - строго JSON:
{{
  "genre_analysis": {{
    "primary_genre": "роман/повесть/рассказ/драма",
    "subgenre": "детективный/любовный/исторический",
    "genre_confidence": 0.0-1.0,
    "mixed_genre_elements": ["список элементов"]
  }},
  "narrative_structure": {{
    "narrative_person": "first/third/mixed",
    "narrative_type": "linear/non_linear/circular",
    "time_structure": "chronological/flashback/parallel",
    "composition_units": [
      {{
        "type": "part/chapter/scene",
        "title": "название",
        "start_position": число,
        "end_position": число,
        "content_type": "dialogue/monologue/narrative"
      }}
    ]
  }},
  "navigation_map": {{
    "text_hierarchy": {{
      "total_parts": число,
      "total_chapters": число,
      "total_scenes": число,
      "total_paragraphs": число
    }},
    "segment_boundaries": [
      {{
        "segment_id": "уникальный_id",
        "start_char": число,
        "end_char": число,
        "segment_type": "dialogue/narrative/description"
      }}
    ],
    "structural_metadata": {{
      "has_titles": true/false,
      "has_numbering": true/false,
      "special_formatting": ["список особенностей"]
    }}
  }},
  "quality_assessment": {{
    "structural_completeness": 0.0-1.0,
    "parsing_confidence": 0.0-1.0,
    "identified_issues": ["список проблем"]
  }}
}}

ТЕКСТ ДЛЯ АНАЛИЗА:
{text[:2000]}...
"""
    
    def _needs_refinement(self, result: Dict[str, Any]) -> bool:
        """Проверка необходимости уточнения"""
        
        quality = result.get('quality_assessment', {})
        completeness = quality.get('structural_completeness', 0.0)
        confidence = quality.get('parsing_confidence', 0.0)
        
        return completeness < 0.95 or confidence < 0.90
    
    async def _refine_structural_analysis(self, text: str, original_result: Dict[str, Any]) -> Dict[str, Any]:
        """Уточнение структурного анализа"""
        
        refinement_prompt = f"""
Улучши структурный анализ художественного текста.

ИСХОДНЫЙ АНАЛИЗ: {json.dumps(original_result, ensure_ascii=False, indent=2)}

ТРЕБОВАНИЯ К УЛУЧШЕНИЮ:
- Достигни структурной полноты ≥95%
- Убедись в правильности жанрового определения
- Проверь точность сегментации

Верни УЛУЧШЕННЫЙ результат в том же JSON формате.
"""
        
        try:
            response = await self._call_llm(refinement_prompt)
            if isinstance(response, dict):
                return response
            else:
                return await self._safe_json_parse(str(response))
        except Exception as e:
            logger.error(f"Ошибка улучшения структурного анализа: {e}")
            return original_result
    
    async def refine_result(self, result: Dict[str, Any], 
                          suggestions: List[str]) -> Dict[str, Any]:
        """Улучшение результата на основе валидации"""
        
        refinement_prompt = f"""
Улучши структурный анализ на основе найденных проблем.

НАЙДЕННЫЕ ПРОБЛЕМЫ: {suggestions}

ИСХОДНЫЙ АНАЛИЗ: {json.dumps(result, ensure_ascii=False, indent=2)}

ТРЕБОВАНИЯ К ИСПРАВЛЕНИЮ:
- Исправь все указанные проблемы
- Достигни структурной полноты ≥95%
- Убедись в правильности жанрового определения
- Проверь точность сегментации

Верни ИСПРАВЛЕННЫЙ результат в том же JSON формате.
"""
        
        try:
            response = await self._call_llm(refinement_prompt)
            if isinstance(response, dict):
                return response
            else:
                return await self._safe_json_parse(str(response))
        except Exception as e:
            logger.error(f"Ошибка улучшения структурного анализа: {e}")
            return result
    
    def get_prompts(self) -> Dict[str, str]:
        """Получение всех промптов слоя"""
        return {
            'combined_analysis': 'Комбинированный структурный анализ',
            'refinement': 'Улучшение структурного анализа'
        }
    
    def _get_fallback_structural_result(self) -> Dict[str, Any]:
        """Базовый результат при ошибке"""
        return {
            "genre_analysis": {
                "primary_genre": "неопределен",
                "subgenre": "неопределен",
                "genre_confidence": 0.5,
                "mixed_genre_elements": []
            },
            "narrative_structure": {
                "narrative_person": "third",
                "narrative_type": "linear",
                "time_structure": "chronological",
                "composition_units": []
            },
            "navigation_map": {
                "text_hierarchy": {
                    "total_parts": 1,
                    "total_chapters": 1,
                    "total_scenes": 1,
                    "total_paragraphs": 1
                },
                "segment_boundaries": [],
                "structural_metadata": {
                    "has_titles": False,
                    "has_numbering": False,
                    "special_formatting": []
                }
            },
            "quality_assessment": {
                "structural_completeness": 0.5,
                "parsing_confidence": 0.5,
                "identified_issues": ["Ошибка LLM анализа"]
            }
        }
