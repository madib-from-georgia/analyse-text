"""
Контекстуальный слой - анализ контекстных связей и зависимостей
Понимание ситуативного контекста и прагматических отношений
"""

from typing import Dict, Any, List
import logging
from .base import BaseLayer

logger = logging.getLogger(__name__)


class ContextualLayer(BaseLayer):
    """
    Контекстуальный анализ текста
    Извлечение ситуативного контекста и прагматических связей
    """
    
    def __init__(self, ai_router):
        super().__init__(ai_router)
        self.layer_name = "contextual"
        
        # Специализированные промпты для контекстуального анализа
        self.situational_context_prompt = """
Ты - эксперт по контекстуальному анализу с глубоким пониманием прагматики текста.

ЗАДАЧА: Определи ситуативный контекст и прагматические отношения в тексте.

АНАЛИЗИРУЙ КОНТЕКСТУАЛЬНЫЕ СЛОИ:
1. **Временной контекст**: Когда происходят события
2. **Пространственный контекст**: Где разворачивается действие
3. **Социальный контекст**: Социальные роли и отношения
4. **Культурный контекст**: Культурные коды и референции
5. **Эмоциональный контекст**: Эмоциональная атмосфера
6. **Коммуникативный контекст**: Цели и намерения коммуникации

ОПРЕДЕЛИ:
- Дейктические элементы (я, ты, здесь, сейчас)
- Пресуппозиции и импликатуры
- Речевые акты и их функции
- Контекстуальные связи между событиями
- Фоновые знания, необходимые для понимания

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "situational_context": {{
    "temporal_context": {{
      "time_references": ["сейчас", "вчера", "завтра"],
      "temporal_sequence": ["событие1", "событие2"],
      "time_deixis": ["тогда", "потом"],
      "chronological_markers": ["сначала", "затем", "наконец"]
    }},
    "spatial_context": {{
      "location_references": ["здесь", "там", "дома"],
      "spatial_relations": ["рядом", "далеко", "внутри"],
      "place_deixis": ["тут", "туда"],
      "geographical_markers": ["север", "центр", "окраина"]
    }},
    "social_context": {{
      "social_roles": ["учитель", "ученик", "родитель"],
      "power_relations": ["начальник-подчиненный"],
      "social_distance": "formal/informal/intimate",
      "group_membership": ["семья", "коллеги", "друзья"]
    }},
    "communicative_context": {{
      "speech_acts": [
        {{
          "type": "request/command/question/assertion",
          "function": "цель_высказывания",
          "directness": "direct/indirect",
          "politeness_level": "formal/neutral/informal"
        }}
      ],
      "discourse_markers": ["однако", "кроме того", "в результате"],
      "conversational_implicatures": ["скрытый_смысл1", "скрытый_смысл2"]
    }}
  }},
  "contextual_coherence": 0.92,
  "pragmatic_completeness": 0.89
}}

ПЕРСОНАЖНЫЙ КОНТЕКСТ:
{character_context}

СЕМАНТИЧЕСКИЙ КОНТЕКСТ:
{semantic_context}

ТЕКСТ ДЛЯ АНАЛИЗА:
{text}
"""
        
        self.discourse_analysis_prompt = """
Ты - специалист по дискурс-анализу с экспертизой в структуре текста.

ЗАДАЧА: Проанализируй дискурсивную структуру и связность текста.

АНАЛИЗИРУЙ:
1. **Когезия**: Формальные связи между элементами
2. **Когерентность**: Смысловая связность
3. **Тема-рематическая структура**: Данное и новое
4. **Информационная структура**: Фокус и фон
5. **Дискурсивные маркеры**: Связующие элементы

ОПРЕДЕЛИ:
- Анафорические и катафорические связи
- Лексические повторы и синонимические замены
- Эллипсис и субституцию
- Тематические прогрессии
- Дискурсивные стратегии

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "discourse_structure": {{
    "cohesion_devices": {{
      "anaphoric_references": [
        {{
          "anaphor": "он",
          "antecedent": "Иван",
          "distance": 2,
          "type": "pronominal"
        }}
      ],
      "lexical_cohesion": [
        {{
          "type": "repetition/synonym/hyponym",
          "items": ["слово1", "слово2"],
          "cohesive_strength": 0.8
        }}
      ],
      "conjunctive_relations": [
        {{
          "marker": "однако",
          "relation_type": "contrast",
          "scope": "sentence/paragraph"
        }}
      ]
    }},
    "thematic_progression": {{
      "progression_type": "linear/constant/derived",
      "theme_rheme_pairs": [
        {{
          "theme": "тема",
          "rheme": "новая_информация",
          "sentence_position": 1
        }}
      ]
    }},
    "information_structure": {{
      "topic_focus_articulation": [
        {{
          "topic": "о_чем_говорим",
          "focus": "что_новое",
          "background": "фоновая_информация"
        }}
      ],
      "given_new_distribution": {{
        "given_ratio": 0.6,
        "new_ratio": 0.4
      }}
    }}
  }},
  "discourse_coherence": 0.91,
  "textual_unity": 0.88
}}

СИТУАТИВНЫЙ КОНТЕКСТ:
{situational_context}

ТЕКСТ ДЛЯ АНАЛИЗА:
{text}
"""
        
        logger.info("🔗 ContextualLayer инициализирован с продвинутыми промптами")
    
    async def process(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Контекстуальный анализ в 2 запроса"""
        
        self._log_processing_start(len(text), list(context.keys()))
        
        logger.info("🔗 Контекстуальный анализ - извлечение ситуативного контекста")
        
        try:
            # Запрос 1: Ситуативный контекст
            logger.info("🔗 Этап 1: Анализ ситуативного контекста")
            situational_result = await self._analyze_situational_context(text, context)
            
            # Запрос 2: Дискурсивная структура
            logger.info("🔗 Этап 2: Анализ дискурсивной структуры")
            discourse_result = await self._analyze_discourse_structure(text, situational_result)
            
            result = {
                'situational_analysis': situational_result,
                'discourse_structure': discourse_result,
                'contextual_dependencies': self._extract_contextual_dependencies(text),
                'pragmatic_inferences': self._extract_pragmatic_inferences(text, context),
                'quality_assessment': {
                    'contextual_coherence': situational_result.get('contextual_coherence', 0.9),
                    'discourse_coherence': discourse_result.get('discourse_coherence', 0.9),
                    'pragmatic_completeness': situational_result.get('pragmatic_completeness', 0.9),
                    'analysis_confidence': 0.91
                }
            }
            
            quality_score = self._extract_quality_score(result)
            self._log_processing_end(len(result), quality_score)
            
            logger.info(f"🔗 ✅ Контекстуальный анализ завершен с качеством {quality_score:.3f}")
            
            return result
            
        except Exception as e:
            logger.error(f"🔗 ❌ Ошибка контекстуального анализа: {str(e)}")
            return self._fallback_contextual_analysis(text, context)
    
    async def _analyze_situational_context(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Анализ ситуативного контекста"""
        
        prompt = self.situational_context_prompt.format(
            text=text,
            character_context=context.get('characters', {}),
            semantic_context=context.get('semantic', {})
        )
        
        try:
            response = await self._call_llm(prompt)
            if isinstance(response, dict) and 'situational_context' in response:
                logger.info("🔗 Ситуативный контекст успешно проанализирован")
                return response
            else:
                logger.warning("🔗 Неожиданный формат ответа для ситуативного контекста")
                return self._fallback_situational_context()
        except Exception as e:
            logger.error(f"🔗 Ошибка анализа ситуативного контекста: {str(e)}")
            return self._fallback_situational_context()
    
    async def _analyze_discourse_structure(self, text: str, situational_context: Dict[str, Any]) -> Dict[str, Any]:
        """Анализ дискурсивной структуры"""
        
        prompt = self.discourse_analysis_prompt.format(
            text=text,
            situational_context=situational_context
        )
        
        try:
            response = await self._call_llm(prompt)
            if isinstance(response, dict) and 'discourse_structure' in response:
                logger.info("🔗 Дискурсивная структура успешно проанализирована")
                return response
            else:
                logger.warning("🔗 Неожиданный формат ответа для дискурса")
                return self._fallback_discourse_structure()
        except Exception as e:
            logger.error(f"🔗 Ошибка анализа дискурса: {str(e)}")
            return self._fallback_discourse_structure()
    
    def _extract_contextual_dependencies(self, text: str) -> Dict[str, Any]:
        """Локальное извлечение контекстуальных зависимостей"""
        
        import re
        
        # Простой анализ контекстуальных маркеров
        dependencies = {
            'temporal_markers': len(re.findall(r'\b(когда|пока|после|до|во время)\b', text, re.IGNORECASE)),
            'causal_markers': len(re.findall(r'\b(потому что|из-за|поэтому|следовательно)\b', text, re.IGNORECASE)),
            'conditional_markers': len(re.findall(r'\b(если|когда|в случае)\b', text, re.IGNORECASE)),
            'contrastive_markers': len(re.findall(r'\b(но|однако|зато|тем не менее)\b', text, re.IGNORECASE)),
            'additive_markers': len(re.findall(r'\b(и|также|кроме того|более того)\b', text, re.IGNORECASE)),
            'referential_density': len(re.findall(r'\b(он|она|они|это|то|такой)\b', text, re.IGNORECASE)) / len(text.split()) * 100
        }
        
        return dependencies
    
    def _extract_pragmatic_inferences(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Извлечение прагматических выводов"""
        
        import re
        
        # Простой анализ прагматических элементов
        inferences = {
            'speech_act_indicators': {
                'questions': len(re.findall(r'\?', text)),
                'exclamations': len(re.findall(r'!', text)),
                'imperatives': len(re.findall(r'\b(давай|пойдем|сделай|не делай)\b', text, re.IGNORECASE)),
                'requests': len(re.findall(r'\b(пожалуйста|можно|разрешите)\b', text, re.IGNORECASE))
            },
            'politeness_markers': {
                'formal_address': len(re.findall(r'\b(Вы|Ваш|господин|госпожа)\b', text)),
                'informal_address': len(re.findall(r'\b(ты|твой|приятель|друг)\b', text, re.IGNORECASE)),
                'courtesy_expressions': len(re.findall(r'\b(спасибо|извините|простите|благодарю)\b', text, re.IGNORECASE))
            },
            'modal_expressions': {
                'certainty': len(re.findall(r'\b(конечно|безусловно|определенно|точно)\b', text, re.IGNORECASE)),
                'uncertainty': len(re.findall(r'\b(возможно|может быть|вероятно|кажется)\b', text, re.IGNORECASE)),
                'necessity': len(re.findall(r'\b(должен|нужно|необходимо|обязательно)\b', text, re.IGNORECASE))
            }
        }
        
        return inferences
    
    def _fallback_contextual_analysis(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Резервный контекстуальный анализ"""
        
        logger.warning("🔗 Используем резервный контекстуальный анализ")
        
        return {
            'situational_analysis': self._fallback_situational_context(),
            'discourse_structure': self._fallback_discourse_structure(),
            'contextual_dependencies': self._extract_contextual_dependencies(text),
            'pragmatic_inferences': self._extract_pragmatic_inferences(text, context),
            'quality_assessment': {
                'contextual_coherence': 0.7,
                'discourse_coherence': 0.7,
                'pragmatic_completeness': 0.7,
                'analysis_confidence': 0.7
            }
        }
    
    def _fallback_situational_context(self) -> Dict[str, Any]:
        """Резервный ситуативный контекст"""
        return {
            'situational_context': {
                'temporal_context': {'time_references': [], 'temporal_sequence': []},
                'spatial_context': {'location_references': [], 'spatial_relations': []},
                'social_context': {'social_roles': [], 'power_relations': []},
                'communicative_context': {'speech_acts': [], 'discourse_markers': []}
            },
            'contextual_coherence': 0.7,
            'pragmatic_completeness': 0.7
        }
    
    def _fallback_discourse_structure(self) -> Dict[str, Any]:
        """Резервная дискурсивная структура"""
        return {
            'discourse_structure': {
                'cohesion_devices': {
                    'anaphoric_references': [],
                    'lexical_cohesion': [],
                    'conjunctive_relations': []
                },
                'thematic_progression': {'progression_type': 'linear'},
                'information_structure': {'given_new_distribution': {'given_ratio': 0.5, 'new_ratio': 0.5}}
            },
            'discourse_coherence': 0.7,
            'textual_unity': 0.7
        }
    
    async def refine_result(self, result: Dict[str, Any], 
                          suggestions: List[str]) -> Dict[str, Any]:
        """Улучшение контекстуального анализа"""
        
        logger.info("🔧 Улучшение контекстуального анализа на основе валидации")
        
        # TODO: Реализовать улучшение на основе предложений валидатора
        return result
    
    def get_prompts(self) -> Dict[str, str]:
        """Получение всех промптов слоя"""
        return {
            'situational_context': 'Анализ ситуативного контекста и прагматических отношений',
            'discourse_analysis': 'Анализ дискурсивной структуры и связности текста',
            'contextual_dependencies': 'Извлечение контекстуальных зависимостей',
            'pragmatic_inferences': 'Анализ прагматических выводов и речевых актов'
        }
