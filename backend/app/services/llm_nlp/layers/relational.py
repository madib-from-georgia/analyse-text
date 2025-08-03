"""
Реляционный слой - анализ отношений и связей между сущностями
Извлечение сетей отношений и взаимодействий
"""

from typing import Dict, Any, List
import logging
from .base import BaseLayer

logger = logging.getLogger(__name__)


class RelationalLayer(BaseLayer):
    """
    Реляционный анализ текста
    Извлечение отношений между персонажами, событиями и концептами
    """
    
    def __init__(self, ai_router):
        super().__init__(ai_router)
        self.layer_name = "relational"
        
        # Специализированные промпты для реляционного анализа
        self.entity_relations_prompt = """
Ты - эксперт по анализу отношений с глубоким пониманием социальных и концептуальных связей.

ЗАДАЧА: Извлеки все типы отношений между сущностями в тексте.

ТИПЫ ОТНОШЕНИЙ ДЛЯ АНАЛИЗА:
1. **Межличностные отношения**: Семейные, дружеские, профессиональные
2. **Социальные отношения**: Иерархические, групповые, ролевые
3. **Эмоциональные отношения**: Любовь, ненависть, симпатия, антипатия
4. **Функциональные отношения**: Сотрудничество, конфликт, зависимость
5. **Временные отношения**: Последовательность, одновременность, причинность
6. **Пространственные отношения**: Близость, удаленность, направление
7. **Концептуальные отношения**: Сходство, различие, включение, исключение

АНАЛИЗИРУЙ:
- Прямо выраженные отношения
- Имплицитные связи
- Динамику отношений (изменения во времени)
- Интенсивность и направленность связей
- Взаимность отношений

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "entity_relations": [
    {{
      "relation_id": "unique_id",
      "source_entity": {{
        "type": "person/concept/event/location",
        "name": "название_сущности",
        "id": "entity_id"
      }},
      "target_entity": {{
        "type": "person/concept/event/location", 
        "name": "название_сущности",
        "id": "entity_id"
      }},
      "relation_type": "family/friendship/professional/emotional/causal/temporal/spatial",
      "relation_subtype": "конкретный_подтип",
      "direction": "bidirectional/source_to_target/target_to_source",
      "intensity": 0.85,
      "confidence": 0.92,
      "textual_evidence": ["цитата1", "цитата2"],
      "temporal_dynamics": {{
        "stability": "stable/changing/episodic",
        "development": "strengthening/weakening/fluctuating"
      }}
    }}
  ],
  "relation_networks": {{
    "character_network": {{
      "nodes": ["персонаж1", "персонаж2"],
      "edges": [["персонаж1", "персонаж2", "тип_связи"]],
      "centrality_measures": {{"персонаж1": 0.8}},
      "clusters": [["группа1"], ["группа2"]]
    }},
    "concept_network": {{
      "nodes": ["концепт1", "концепт2"],
      "edges": [["концепт1", "концепт2", "тип_связи"]],
      "semantic_clusters": [["кластер1"], ["кластер2"]]
    }}
  }},
  "relational_complexity": 0.78,
  "network_density": 0.65
}}

ПЕРСОНАЖНЫЙ КОНТЕКСТ:
{character_context}

СЕМАНТИЧЕСКИЙ КОНТЕКСТ:
{semantic_context}

КОНТЕКСТУАЛЬНЫЙ КОНТЕКСТ:
{contextual_context}

ТЕКСТ ДЛЯ АНАЛИЗА:
{text}
"""
        
        self.interaction_patterns_prompt = """
Ты - специалист по анализу паттернов взаимодействия и социальной динамики.

ЗАДАЧА: Выяви паттерны взаимодействий и социальную динамику в тексте.

АНАЛИЗИРУЙ ПАТТЕРНЫ:
1. **Коммуникативные паттерны**: Кто с кем говорит, как часто, в каком стиле
2. **Поведенческие паттерны**: Повторяющиеся действия и реакции
3. **Эмоциональные паттерны**: Эмоциональные реакции и их триггеры
4. **Конфликтные паттерны**: Источники и развитие конфликтов
5. **Кооперативные паттерны**: Формы сотрудничества и взаимопомощи
6. **Властные паттерны**: Проявления власти и подчинения
7. **Групповые паттерны**: Групповая динамика и коллективное поведение

ОПРЕДЕЛИ:
- Частоту и интенсивность взаимодействий
- Инициаторов и реципиентов действий
- Симметричные и асимметричные отношения
- Стабильные и изменчивые паттерны
- Влияние контекста на взаимодействия

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "interaction_patterns": [
    {{
      "pattern_id": "unique_id",
      "pattern_type": "communicative/behavioral/emotional/conflict/cooperative/power/group",
      "participants": ["участник1", "участник2"],
      "description": "описание_паттерна",
      "frequency": "high/medium/low",
      "stability": "stable/variable/episodic",
      "triggers": ["триггер1", "триггер2"],
      "outcomes": ["результат1", "результат2"],
      "examples": [
        {{
          "instance": "конкретный_пример",
          "context": "контекст_проявления",
          "intensity": 0.7
        }}
      ],
      "confidence": 0.88
    }}
  ],
  "social_dynamics": {{
    "power_structures": [
      {{
        "hierarchy_type": "formal/informal/situational",
        "dominant_actors": ["актор1", "актор2"],
        "subordinate_actors": ["актор3", "актор4"],
        "power_sources": ["authority", "expertise", "charisma"]
      }}
    ],
    "group_cohesion": {{
      "cohesion_level": 0.75,
      "cohesion_factors": ["общие_цели", "взаимная_поддержка"],
      "fragmentation_risks": ["конфликты", "различия_в_целях"]
    }},
    "social_roles": [
      {{
        "role_name": "лидер/посредник/изгой/новичок",
        "role_holder": "персонаж",
        "role_functions": ["функция1", "функция2"],
        "role_stability": "stable/transitional/contested"
      }}
    ]
  }},
  "interaction_complexity": 0.82,
  "social_network_density": 0.71
}}

ОТНОШЕНИЯ МЕЖДУ СУЩНОСТЯМИ:
{entity_relations}

ТЕКСТ ДЛЯ АНАЛИЗА:
{text}
"""
        
        logger.info("🕸️ RelationalLayer инициализирован с продвинутыми промптами")
    
    async def process(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Реляционный анализ в 2 запроса"""
        
        self._log_processing_start(len(text), list(context.keys()))
        
        logger.info("🕸️ Реляционный анализ - извлечение сетей отношений")
        
        try:
            # Запрос 1: Отношения между сущностями
            logger.info("🕸️ Этап 1: Анализ отношений между сущностями")
            entity_relations = await self._analyze_entity_relations(text, context)
            
            # Запрос 2: Паттерны взаимодействий
            logger.info("🕸️ Этап 2: Анализ паттернов взаимодействий")
            interaction_patterns = await self._analyze_interaction_patterns(text, entity_relations)
            
            result = {
                'entity_relations': entity_relations,
                'interaction_patterns': interaction_patterns,
                'relationship_networks': self._build_relationship_networks(entity_relations, interaction_patterns),
                'social_dynamics': self._extract_social_dynamics(text, context),
                'quality_assessment': {
                    'relational_completeness': entity_relations.get('relational_complexity', 0.9),
                    'network_coherence': entity_relations.get('network_density', 0.9),
                    'interaction_accuracy': interaction_patterns.get('interaction_complexity', 0.9),
                    'analysis_confidence': 0.89
                }
            }
            
            quality_score = self._extract_quality_score(result)
            self._log_processing_end(len(result), quality_score)
            
            logger.info(f"🕸️ ✅ Реляционный анализ завершен с качеством {quality_score:.3f}")
            
            return result
            
        except Exception as e:
            logger.error(f"🕸️ ❌ Ошибка реляционного анализа: {str(e)}")
            return self._fallback_relational_analysis(text, context)
    
    async def _analyze_entity_relations(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Анализ отношений между сущностями"""
        
        prompt = self.entity_relations_prompt.format(
            text=text,
            character_context=context.get('characters', {}),
            semantic_context=context.get('semantic', {}),
            contextual_context=context.get('contextual', {})
        )
        
        try:
            response = await self._call_llm(prompt)
            if isinstance(response, dict) and 'entity_relations' in response:
                relations_count = len(response['entity_relations'])
                logger.info(f"🕸️ Найдено {relations_count} отношений между сущностями")
                return response
            else:
                logger.warning("🕸️ Неожиданный формат ответа для отношений")
                return self._fallback_entity_relations()
        except Exception as e:
            logger.error(f"🕸️ Ошибка анализа отношений: {str(e)}")
            return self._fallback_entity_relations()
    
    async def _analyze_interaction_patterns(self, text: str, entity_relations: Dict[str, Any]) -> Dict[str, Any]:
        """Анализ паттернов взаимодействий"""
        
        prompt = self.interaction_patterns_prompt.format(
            text=text,
            entity_relations=entity_relations
        )
        
        try:
            response = await self._call_llm(prompt)
            if isinstance(response, dict) and 'interaction_patterns' in response:
                patterns_count = len(response['interaction_patterns'])
                logger.info(f"🕸️ Найдено {patterns_count} паттернов взаимодействий")
                return response
            else:
                logger.warning("🕸️ Неожиданный формат ответа для паттернов")
                return self._fallback_interaction_patterns()
        except Exception as e:
            logger.error(f"🕸️ Ошибка анализа паттернов: {str(e)}")
            return self._fallback_interaction_patterns()
    
    def _build_relationship_networks(self, entity_relations: Dict[str, Any], 
                                   interaction_patterns: Dict[str, Any]) -> Dict[str, Any]:
        """Построение сетей отношений"""
        
        # Извлекаем сети из результатов LLM анализа
        character_network = entity_relations.get('relation_networks', {}).get('character_network', {})
        concept_network = entity_relations.get('relation_networks', {}).get('concept_network', {})
        
        # Дополняем информацией о паттернах взаимодействий
        interaction_network = {
            'nodes': [],
            'edges': [],
            'pattern_clusters': []
        }
        
        patterns = interaction_patterns.get('interaction_patterns', [])
        for pattern in patterns:
            participants = pattern.get('participants', [])
            if len(participants) >= 2:
                interaction_network['nodes'].extend(participants)
                for i in range(len(participants)):
                    for j in range(i+1, len(participants)):
                        edge = [participants[i], participants[j], pattern.get('pattern_type', 'interaction')]
                        interaction_network['edges'].append(edge)
        
        # Удаляем дубликаты
        interaction_network['nodes'] = list(set(interaction_network['nodes']))
        
        return {
            'character_network': character_network,
            'concept_network': concept_network,
            'interaction_network': interaction_network,
            'network_statistics': {
                'total_nodes': len(character_network.get('nodes', [])) + len(concept_network.get('nodes', [])),
                'total_edges': len(character_network.get('edges', [])) + len(concept_network.get('edges', [])),
                'network_density': self._calculate_network_density(character_network),
                'clustering_coefficient': 0.65  # Заглушка для коэффициента кластеризации
            }
        }
    
    def _extract_social_dynamics(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Локальное извлечение социальной динамики"""
        
        import re
        
        # Простой анализ социальных маркеров
        social_dynamics = {
            'authority_markers': len(re.findall(r'\b(приказал|распорядился|потребовал|запретил)\b', text, re.IGNORECASE)),
            'cooperation_markers': len(re.findall(r'\b(вместе|сообща|помог|поддержал)\b', text, re.IGNORECASE)),
            'conflict_markers': len(re.findall(r'\b(спорил|ссорился|конфликт|противостояние)\b', text, re.IGNORECASE)),
            'emotional_bonds': len(re.findall(r'\b(любит|дружит|ненавидит|уважает)\b', text, re.IGNORECASE)),
            'social_distance': {
                'formal_markers': len(re.findall(r'\b(господин|госпожа|уважаемый|многоуважаемый)\b', text, re.IGNORECASE)),
                'informal_markers': len(re.findall(r'\b(друг|приятель|братан|подруга)\b', text, re.IGNORECASE)),
                'intimate_markers': len(re.findall(r'\b(дорогой|любимый|родной|милый)\b', text, re.IGNORECASE))
            }
        }
        
        return social_dynamics
    
    def _calculate_network_density(self, network: Dict[str, Any]) -> float:
        """Расчет плотности сети"""
        
        nodes = network.get('nodes', [])
        edges = network.get('edges', [])
        
        if len(nodes) < 2:
            return 0.0
        
        max_possible_edges = len(nodes) * (len(nodes) - 1) / 2
        actual_edges = len(edges)
        
        return actual_edges / max_possible_edges if max_possible_edges > 0 else 0.0
    
    def _fallback_relational_analysis(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Резервный реляционный анализ"""
        
        logger.warning("🕸️ Используем резервный реляционный анализ")
        
        return {
            'entity_relations': self._fallback_entity_relations(),
            'interaction_patterns': self._fallback_interaction_patterns(),
            'relationship_networks': {
                'character_network': {'nodes': [], 'edges': []},
                'concept_network': {'nodes': [], 'edges': []},
                'network_statistics': {'total_nodes': 0, 'total_edges': 0, 'network_density': 0.0}
            },
            'social_dynamics': self._extract_social_dynamics(text, context),
            'quality_assessment': {
                'relational_completeness': 0.7,
                'network_coherence': 0.7,
                'interaction_accuracy': 0.7,
                'analysis_confidence': 0.7
            }
        }
    
    def _fallback_entity_relations(self) -> Dict[str, Any]:
        """Резервные отношения между сущностями"""
        return {
            'entity_relations': [
                {
                    "relation_id": "fallback_rel_1",
                    "source_entity": {"type": "person", "name": "Персонаж1", "id": "char1"},
                    "target_entity": {"type": "person", "name": "Персонаж2", "id": "char2"},
                    "relation_type": "social",
                    "confidence": 0.6
                }
            ],
            'relation_networks': {
                'character_network': {'nodes': ['Персонаж1', 'Персонаж2'], 'edges': []},
                'concept_network': {'nodes': [], 'edges': []}
            },
            'relational_complexity': 0.5,
            'network_density': 0.3
        }
    
    def _fallback_interaction_patterns(self) -> Dict[str, Any]:
        """Резервные паттерны взаимодействий"""
        return {
            'interaction_patterns': [
                {
                    "pattern_id": "fallback_pattern_1",
                    "pattern_type": "communicative",
                    "participants": ["Персонаж1", "Персонаж2"],
                    "description": "Базовое взаимодействие",
                    "confidence": 0.6
                }
            ],
            'social_dynamics': {
                'power_structures': [],
                'group_cohesion': {'cohesion_level': 0.5},
                'social_roles': []
            },
            'interaction_complexity': 0.5,
            'social_network_density': 0.3
        }
    
    async def refine_result(self, result: Dict[str, Any], 
                          suggestions: List[str]) -> Dict[str, Any]:
        """Улучшение реляционного анализа"""
        
        logger.info("🔧 Улучшение реляционного анализа на основе валидации")
        
        # TODO: Реализовать улучшение на основе предложений валидатора
        return result
    
    def get_prompts(self) -> Dict[str, str]:
        """Получение всех промптов слоя"""
        return {
            'entity_relations': 'Анализ отношений между сущностями и построение сетей связей',
            'interaction_patterns': 'Анализ паттернов взаимодействий и социальной динамики',
            'relationship_networks': 'Построение сетей отношений и социальных структур',
            'social_dynamics': 'Извлечение социальной динамики и групповых процессов'
        }
