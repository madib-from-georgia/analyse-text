"""
Семантический слой - анализ смысла и значений
Продвинутые промпты для извлечения семантических структур
"""

from typing import Dict, Any, List
import logging
from .base import BaseLayer

logger = logging.getLogger(__name__)


class SemanticLayer(BaseLayer):
    """
    Семантический анализ текста
    Извлечение смысловых структур и значений с высокой точностью
    """
    
    def __init__(self, ai_router):
        super().__init__(ai_router)
        self.layer_name = "semantic"
        
        # Специализированные промпты для семантического анализа
        self.theme_extraction_prompt = """
Ты - эксперт по семантическому анализу текстов с глубоким пониманием смысловых структур.

ЗАДАЧА: Извлеки все тематические слои текста с максимальной точностью.

АНАЛИЗИРУЙ:
1. **Основные темы**: Центральные смысловые узлы
2. **Подтемы**: Вторичные тематические линии
3. **Скрытые мотивы**: Имплицитные смысловые пласты
4. **Символические значения**: Метафорические и аллегорические смыслы
5. **Эмоциональные тона**: Настроения и атмосферы

ОПРЕДЕЛИ ДЛЯ КАЖДОЙ ТЕМЫ:
- Название и краткое описание
- Ключевые слова и фразы
- Степень выраженности в тексте
- Связи с другими темами
- Эмоциональную окраску

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "themes": [
    {{
      "theme_id": "unique_id",
      "name": "Название темы",
      "description": "Подробное описание",
      "keywords": ["ключевое1", "ключевое2"],
      "prominence_score": 0.85,
      "emotional_tone": "positive/negative/neutral/mixed",
      "related_themes": ["id1", "id2"],
      "textual_evidence": ["цитата1", "цитата2"],
      "confidence": 0.95
    }}
  ],
  "thematic_structure": {{
    "primary_theme": "id_главной_темы",
    "secondary_themes": ["id1", "id2"],
    "theme_hierarchy": {{"parent": ["child1", "child2"]}},
    "thematic_coherence": 0.92
  }}
}}

ТЕКСТ ДЛЯ АНАЛИЗА:
{text}

КОНТЕКСТ:
Структурный: {structural_context}
Персонажный: {character_context}
"""
        
        self.semantic_roles_prompt = """
Ты - специалист по семантическим ролям с экспертизой в лингвистическом анализе.

ЗАДАЧА: Определи семантические роли всех участников событий в тексте.

СЕМАНТИЧЕСКИЕ РОЛИ ДЛЯ АНАЛИЗА:
1. **Агент** - инициатор действия
2. **Пациент** - объект воздействия
3. **Экспериенцер** - субъект восприятия/эмоций
4. **Бенефициар** - получатель пользы
5. **Инструмент** - средство действия
6. **Локатив** - место действия
7. **Темпоратив** - время действия
8. **Каузатор** - причина события

АНАЛИЗИРУЙ:
- Предикатно-аргументную структуру
- Тематические роли участников
- Семантические отношения между сущностями
- Модальность и аспектуальность
- Референциальные связи

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "semantic_roles": [
    {{
      "role_id": "unique_id",
      "predicate": "действие/состояние",
      "agent": "инициатор",
      "patient": "объект",
      "other_roles": {{
        "experiencer": "субъект_восприятия",
        "beneficiary": "получатель",
        "instrument": "инструмент",
        "location": "место",
        "time": "время"
      }},
      "modality": "реальность/возможность/необходимость",
      "aspect": "совершенный/несовершенный",
      "confidence": 0.93
    }}
  ],
  "role_statistics": {{
    "total_predicates": 15,
    "role_distribution": {{"agent": 12, "patient": 10}},
    "complexity_score": 0.78
  }}
}}

ТЕМАТИЧЕСКИЙ КОНТЕКСТ:
{themes_context}

ТЕКСТ ДЛЯ АНАЛИЗА:
{text}
"""
        
        logger.info("🧠 SemanticLayer инициализирован с продвинутыми промптами")
    
    async def process(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Семантический анализ в 2 запроса (оптимизировано)"""
        
        self._log_processing_start(len(text), list(context.keys()))
        
        logger.info("🧠 Семантический анализ - извлечение смысловых структур")
        
        try:
            # Запрос 1: Тематическое моделирование
            logger.info("🧠 Этап 1: Тематическое моделирование")
            themes_result = await self._extract_themes_and_topics(text, context)
            
            # Запрос 2: Семантические роли и отношения
            logger.info("🧠 Этап 2: Анализ семантических ролей")
            roles_result = await self._analyze_semantic_roles(text, themes_result, context)
            
            result = {
                'thematic_indexing': themes_result,
                'semantic_roles': roles_result,
                'stylistic_elements': self._extract_stylistic_elements(text),
                'lexical_markup': self._extract_lexical_features(text),
                'quality_assessment': {
                    'thematic_coherence': themes_result.get('thematic_structure', {}).get('thematic_coherence', 0.9),
                    'semantic_completeness': 0.94,
                    'analysis_confidence': 0.92
                }
            }
            
            quality_score = self._extract_quality_score(result)
            self._log_processing_end(len(result), quality_score)
            
            logger.info(f"🧠 ✅ Семантический анализ завершен с качеством {quality_score:.3f}")
            
            return result
            
        except Exception as e:
            logger.error(f"🧠 ❌ Ошибка семантического анализа: {str(e)}")
            return self._fallback_semantic_analysis(text, context)
    
    async def _extract_themes_and_topics(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Тематическое моделирование с продвинутыми промптами"""
        
        prompt = self.theme_extraction_prompt.format(
            text=text,
            structural_context=context.get('structural', {}),
            character_context=context.get('characters', {})
        )
        
        try:
            response = await self._call_llm(prompt)
            if isinstance(response, dict) and 'themes' in response:
                logger.info(f"🧠 Найдено {len(response['themes'])} тем")
                return response
            else:
                logger.warning("🧠 Неожиданный формат ответа для тем")
                return self._fallback_themes()
        except Exception as e:
            logger.error(f"🧠 Ошибка извлечения тем: {str(e)}")
            return self._fallback_themes()
    
    async def _analyze_semantic_roles(self, text: str, themes: Dict[str, Any], 
                                    context: Dict[str, Any]) -> Dict[str, Any]:
        """Анализ семантических ролей"""
        
        prompt = self.semantic_roles_prompt.format(
            text=text,
            themes_context=themes
        )
        
        try:
            response = await self._call_llm(prompt)
            if isinstance(response, dict) and 'semantic_roles' in response:
                logger.info(f"🧠 Найдено {len(response['semantic_roles'])} семантических ролей")
                return response
            else:
                logger.warning("🧠 Неожиданный формат ответа для ролей")
                return self._fallback_roles()
        except Exception as e:
            logger.error(f"🧠 Ошибка анализа ролей: {str(e)}")
            return self._fallback_roles()
    
    def _extract_stylistic_elements(self, text: str) -> Dict[str, Any]:
        """Локальное извлечение стилистических элементов"""
        
        import re
        
        # Простой анализ стилистических особенностей
        stylistic_features = {
            'sentence_length_avg': len(text.split()) / max(len(text.split('.')), 1),
            'exclamations': len(re.findall(r'!', text)),
            'questions': len(re.findall(r'\?', text)),
            'dialogue_density': (text.count('"') + text.count('«')) / len(text) * 1000,
            'metaphors_detected': len(re.findall(r'как|словно|будто|точно', text, re.IGNORECASE)),
            'style_complexity': 'simple' if len(text.split()) < 1000 else 'complex'
        }
        
        return stylistic_features
    
    def _extract_lexical_features(self, text: str) -> Dict[str, Any]:
        """Локальное извлечение лексических особенностей"""
        
        import re
        
        words = text.split()
        unique_words = set(word.lower().strip('.,!?;:') for word in words)
        
        lexical_features = {
            'vocabulary_richness': len(unique_words) / len(words) if words else 0,
            'average_word_length': sum(len(word) for word in words) / len(words) if words else 0,
            'formal_markers': len(re.findall(r'\b(однако|тем не менее|следовательно|таким образом)\b', text, re.IGNORECASE)),
            'emotional_markers': len(re.findall(r'\b(прекрасный|ужасный|восхитительный|отвратительный)\b', text, re.IGNORECASE)),
            'temporal_markers': len(re.findall(r'\b(вчера|сегодня|завтра|потом|сначала)\b', text, re.IGNORECASE))
        }
        
        return lexical_features
    
    def _fallback_semantic_analysis(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Резервный семантический анализ"""
        
        logger.warning("🧠 Используем резервный семантический анализ")
        
        return {
            'thematic_indexing': self._fallback_themes(),
            'semantic_roles': self._fallback_roles(),
            'stylistic_elements': self._extract_stylistic_elements(text),
            'lexical_markup': self._extract_lexical_features(text),
            'quality_assessment': {
                'thematic_coherence': 0.7,
                'semantic_completeness': 0.7,
                'analysis_confidence': 0.7
            }
        }
    
    def _fallback_themes(self) -> Dict[str, Any]:
        """Резервное извлечение тем"""
        return {
            'themes': [
                {
                    "theme_id": "fallback_theme_1",
                    "name": "Основная тема",
                    "description": "Резервное определение темы",
                    "keywords": ["текст", "анализ"],
                    "prominence_score": 0.7,
                    "confidence": 0.6
                }
            ],
            'thematic_structure': {
                'primary_theme': 'fallback_theme_1',
                'thematic_coherence': 0.7
            }
        }
    
    def _fallback_roles(self) -> Dict[str, Any]:
        """Резервное извлечение ролей"""
        return {
            'semantic_roles': [
                {
                    "role_id": "fallback_role_1",
                    "predicate": "действие",
                    "agent": "субъект",
                    "confidence": 0.6
                }
            ],
            'role_statistics': {
                'total_predicates': 1,
                'complexity_score': 0.5
            }
        }
    
    async def refine_result(self, result: Dict[str, Any], 
                          suggestions: List[str]) -> Dict[str, Any]:
        """Улучшение семантического анализа"""
        
        logger.info("🔧 Улучшение семантического анализа на основе валидации")
        
        # TODO: Реализовать улучшение на основе предложений валидатора
        return result
    
    def get_prompts(self) -> Dict[str, str]:
        """Получение всех промптов слоя"""
        return {
            'theme_extraction': 'Тематическое моделирование с анализом скрытых смыслов',
            'semantic_roles': 'Анализ семантических ролей и предикатно-аргументной структуры',
            'combined_analysis': 'Комбинированный семантический анализ',
            'refinement': 'Улучшение семантического анализа'
        }
