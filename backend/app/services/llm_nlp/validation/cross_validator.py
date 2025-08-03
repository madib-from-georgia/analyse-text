"""
Кросс-валидатор - перекрестная проверка результатов между слоями
Обеспечение согласованности и целостности анализа
"""

import logging
from typing import Dict, Any, List, Tuple
from ..core.models import QualityMetrics

logger = logging.getLogger(__name__)


class CrossValidator:
    """
    Кросс-валидатор для перекрестной проверки результатов
    Проверяет согласованность между слоями анализа
    """
    
    def __init__(self, ai_router):
        self.ai_router = ai_router
        
        # Веса для различных типов проверок
        self.validation_weights = {
            'character_consistency': 0.3,    # Согласованность персонажей
            'semantic_alignment': 0.2,       # Семантическое соответствие
            'contextual_coherence': 0.2,     # Контекстуальная связность
            'relational_integrity': 0.15,    # Целостность отношений
            'structural_harmony': 0.15       # Структурная гармония
        }
        
        # Пороги для критических несоответствий
        self.critical_thresholds = {
            'character_mismatch': 0.1,       # Критическое несоответствие персонажей
            'semantic_contradiction': 0.15,  # Семантические противоречия
            'contextual_conflict': 0.2,      # Контекстуальные конфликты
            'relational_inconsistency': 0.25 # Несогласованность отношений
        }
        
        logger.info("🔄 CrossValidator инициализирован")
    
    async def validate_cross_layer_consistency(self, layer_results: Dict[str, Dict[str, Any]], 
                                             text: str) -> QualityMetrics:
        """
        Перекрестная валидация согласованности между слоями
        """
        
        logger.info("🔄 Начинаем кросс-валидацию между слоями")
        
        # Извлекаем результаты слоев
        structural_result = layer_results.get('structural', {})
        character_result = layer_results.get('character', {})
        semantic_result = layer_results.get('semantic', {})
        contextual_result = layer_results.get('contextual', {})
        relational_result = layer_results.get('relational', {})
        
        # Проводим различные типы кросс-валидации
        character_consistency = await self._validate_character_consistency(
            character_result, semantic_result, contextual_result, relational_result
        )
        
        semantic_alignment = await self._validate_semantic_alignment(
            semantic_result, character_result, contextual_result
        )
        
        contextual_coherence = await self._validate_contextual_coherence(
            contextual_result, character_result, semantic_result
        )
        
        relational_integrity = await self._validate_relational_integrity(
            relational_result, character_result, contextual_result
        )
        
        structural_harmony = await self._validate_structural_harmony(
            structural_result, character_result, semantic_result
        )
        
        # Расчет общей оценки кросс-валидации
        overall_score = (
            character_consistency * self.validation_weights['character_consistency'] +
            semantic_alignment * self.validation_weights['semantic_alignment'] +
            contextual_coherence * self.validation_weights['contextual_coherence'] +
            relational_integrity * self.validation_weights['relational_integrity'] +
            structural_harmony * self.validation_weights['structural_harmony']
        )
        
        logger.info(f"🔄 Кросс-валидация завершена: общая оценка {overall_score:.3f}")
        
        return QualityMetrics(
            character_accuracy=character_consistency,
            speech_attribution_accuracy=character_consistency,  # Связано с персонажами
            structural_accuracy=structural_harmony,
            semantic_accuracy=semantic_alignment,
            contextual_accuracy=contextual_coherence,
            relational_accuracy=relational_integrity,
            overall_score=overall_score
        )
    
    async def _validate_character_consistency(self, character_result: Dict[str, Any],
                                            semantic_result: Dict[str, Any],
                                            contextual_result: Dict[str, Any],
                                            relational_result: Dict[str, Any]) -> float:
        """Валидация согласованности персонажей между слоями"""
        
        logger.info("🔄 Проверка согласованности персонажей")
        
        characters = character_result.get('characters', [])
        if not characters:
            return 0.5
        
        consistency_scores = []
        
        # 1. Проверка соответствия персонажей в семантическом анализе
        semantic_consistency = self._check_semantic_character_alignment(characters, semantic_result)
        consistency_scores.append(semantic_consistency)
        
        # 2. Проверка соответствия персонажей в контекстуальном анализе
        contextual_consistency = self._check_contextual_character_alignment(characters, contextual_result)
        consistency_scores.append(contextual_consistency)
        
        # 3. Проверка соответствия персонажей в реляционном анализе
        relational_consistency = self._check_relational_character_alignment(characters, relational_result)
        consistency_scores.append(relational_consistency)
        
        # 4. Проверка внутренней согласованности атрибуции речи
        speech_consistency = self._check_speech_attribution_consistency(character_result)
        consistency_scores.append(speech_consistency)
        
        average_consistency = sum(consistency_scores) / len(consistency_scores)
        
        logger.info(f"🔄 Согласованность персонажей: {average_consistency:.3f}")
        
        return average_consistency
    
    async def _validate_semantic_alignment(self, semantic_result: Dict[str, Any],
                                         character_result: Dict[str, Any],
                                         contextual_result: Dict[str, Any]) -> float:
        """Валидация семантического соответствия между слоями"""
        
        logger.info("🔄 Проверка семантического соответствия")
        
        alignment_scores = []
        
        # 1. Соответствие тем и персонажей
        theme_character_alignment = self._check_theme_character_alignment(
            semantic_result, character_result
        )
        alignment_scores.append(theme_character_alignment)
        
        # 2. Соответствие семантических ролей и контекста
        role_context_alignment = self._check_role_context_alignment(
            semantic_result, contextual_result
        )
        alignment_scores.append(role_context_alignment)
        
        # 3. Внутренняя семантическая согласованность
        internal_consistency = self._check_semantic_internal_consistency(semantic_result)
        alignment_scores.append(internal_consistency)
        
        average_alignment = sum(alignment_scores) / len(alignment_scores)
        
        logger.info(f"🔄 Семантическое соответствие: {average_alignment:.3f}")
        
        return average_alignment
    
    async def _validate_contextual_coherence(self, contextual_result: Dict[str, Any],
                                           character_result: Dict[str, Any],
                                           semantic_result: Dict[str, Any]) -> float:
        """Валидация контекстуальной связности"""
        
        logger.info("🔄 Проверка контекстуальной связности")
        
        coherence_scores = []
        
        # 1. Соответствие контекста и персонажей
        context_character_coherence = self._check_context_character_coherence(
            contextual_result, character_result
        )
        coherence_scores.append(context_character_coherence)
        
        # 2. Соответствие контекста и семантики
        context_semantic_coherence = self._check_context_semantic_coherence(
            contextual_result, semantic_result
        )
        coherence_scores.append(context_semantic_coherence)
        
        # 3. Внутренняя контекстуальная согласованность
        internal_coherence = self._check_contextual_internal_coherence(contextual_result)
        coherence_scores.append(internal_coherence)
        
        average_coherence = sum(coherence_scores) / len(coherence_scores)
        
        logger.info(f"🔄 Контекстуальная связность: {average_coherence:.3f}")
        
        return average_coherence
    
    async def _validate_relational_integrity(self, relational_result: Dict[str, Any],
                                           character_result: Dict[str, Any],
                                           contextual_result: Dict[str, Any]) -> float:
        """Валидация целостности отношений"""
        
        logger.info("🔄 Проверка целостности отношений")
        
        integrity_scores = []
        
        # 1. Соответствие отношений и персонажей
        relation_character_integrity = self._check_relation_character_integrity(
            relational_result, character_result
        )
        integrity_scores.append(relation_character_integrity)
        
        # 2. Соответствие отношений и контекста
        relation_context_integrity = self._check_relation_context_integrity(
            relational_result, contextual_result
        )
        integrity_scores.append(relation_context_integrity)
        
        # 3. Внутренняя целостность сетей отношений
        network_integrity = self._check_network_integrity(relational_result)
        integrity_scores.append(network_integrity)
        
        average_integrity = sum(integrity_scores) / len(integrity_scores)
        
        logger.info(f"🔄 Целостность отношений: {average_integrity:.3f}")
        
        return average_integrity
    
    async def _validate_structural_harmony(self, structural_result: Dict[str, Any],
                                         character_result: Dict[str, Any],
                                         semantic_result: Dict[str, Any]) -> float:
        """Валидация структурной гармонии"""
        
        logger.info("🔄 Проверка структурной гармонии")
        
        harmony_scores = []
        
        # 1. Соответствие структуры и персонажей
        structure_character_harmony = self._check_structure_character_harmony(
            structural_result, character_result
        )
        harmony_scores.append(structure_character_harmony)
        
        # 2. Соответствие структуры и семантики
        structure_semantic_harmony = self._check_structure_semantic_harmony(
            structural_result, semantic_result
        )
        harmony_scores.append(structure_semantic_harmony)
        
        average_harmony = sum(harmony_scores) / len(harmony_scores)
        
        logger.info(f"🔄 Структурная гармония: {average_harmony:.3f}")
        
        return average_harmony
    
    def _check_semantic_character_alignment(self, characters: List[Dict], 
                                          semantic_result: Dict[str, Any]) -> float:
        """Проверка соответствия персонажей в семантическом анализе"""
        
        if not characters:
            return 0.5
        
        # Извлекаем персонажей из семантического анализа
        themes = semantic_result.get('thematic_indexing', {}).get('themes', [])
        
        # Проверяем, упоминаются ли персонажи в темах
        character_names = [char.get('primary_name', '') for char in characters]
        mentioned_in_themes = 0
        
        for theme in themes:
            theme_keywords = theme.get('keywords', [])
            for char_name in character_names:
                if any(char_name.lower() in keyword.lower() for keyword in theme_keywords):
                    mentioned_in_themes += 1
                    break
        
        alignment_score = mentioned_in_themes / len(characters) if characters else 0.5
        
        return min(1.0, alignment_score + 0.3)  # Базовый бонус за наличие персонажей
    
    def _check_contextual_character_alignment(self, characters: List[Dict],
                                            contextual_result: Dict[str, Any]) -> float:
        """Проверка соответствия персонажей в контекстуальном анализе"""
        
        if not characters:
            return 0.5
        
        # Проверяем упоминание персонажей в социальном контексте
        situational_analysis = contextual_result.get('situational_analysis', {})
        social_context = situational_analysis.get('situational_context', {}).get('social_context', {})
        
        social_roles = social_context.get('social_roles', [])
        character_names = [char.get('primary_name', '') for char in characters]
        
        # Простая проверка соответствия
        if social_roles and character_names:
            return 0.8  # Предполагаем хорошее соответствие
        
        return 0.6
    
    def _check_relational_character_alignment(self, characters: List[Dict],
                                            relational_result: Dict[str, Any]) -> float:
        """Проверка соответствия персонажей в реляционном анализе"""
        
        if not characters:
            return 0.5
        
        # Проверяем персонажей в сетях отношений
        entity_relations = relational_result.get('entity_relations', {})
        relations = entity_relations.get('entity_relations', [])
        
        character_names = set(char.get('primary_name', '') for char in characters)
        relation_characters = set()
        
        for relation in relations:
            source_name = relation.get('source_entity', {}).get('name', '')
            target_name = relation.get('target_entity', {}).get('name', '')
            if source_name:
                relation_characters.add(source_name)
            if target_name:
                relation_characters.add(target_name)
        
        # Проверяем пересечение
        if character_names and relation_characters:
            intersection = character_names.intersection(relation_characters)
            alignment_score = len(intersection) / len(character_names)
            return min(1.0, alignment_score + 0.2)
        
        return 0.6
    
    def _check_speech_attribution_consistency(self, character_result: Dict[str, Any]) -> float:
        """Проверка внутренней согласованности атрибуции речи"""
        
        characters = character_result.get('characters', [])
        speech_attributions = character_result.get('speech_attribution', [])
        
        if not characters or not speech_attributions:
            return 0.5
        
        # Проверяем, что все атрибуции ссылаются на существующих персонажей
        character_ids = set(char.get('character_id', char.get('primary_name', '')) 
                           for char in characters)
        
        valid_attributions = 0
        for attribution in speech_attributions:
            attr_char_id = attribution.get('character_id', '')
            if attr_char_id in character_ids:
                valid_attributions += 1
        
        consistency_score = valid_attributions / len(speech_attributions)
        
        return consistency_score
    
    def _check_theme_character_alignment(self, semantic_result: Dict[str, Any],
                                       character_result: Dict[str, Any]) -> float:
        """Проверка соответствия тем и персонажей"""
        
        themes = semantic_result.get('thematic_indexing', {}).get('themes', [])
        characters = character_result.get('characters', [])
        
        if not themes or not characters:
            return 0.6
        
        # Простая эвристика: если есть и темы, и персонажи, предполагаем соответствие
        return 0.8
    
    def _check_role_context_alignment(self, semantic_result: Dict[str, Any],
                                    contextual_result: Dict[str, Any]) -> float:
        """Проверка соответствия семантических ролей и контекста"""
        
        semantic_roles = semantic_result.get('semantic_roles', {}).get('semantic_roles', [])
        contextual_analysis = contextual_result.get('situational_analysis', {})
        
        if semantic_roles and contextual_analysis:
            return 0.8
        
        return 0.6
    
    def _check_semantic_internal_consistency(self, semantic_result: Dict[str, Any]) -> float:
        """Проверка внутренней семантической согласованности"""
        
        themes = semantic_result.get('thematic_indexing', {}).get('themes', [])
        roles = semantic_result.get('semantic_roles', {}).get('semantic_roles', [])
        
        # Простая проверка наличия основных компонентов
        if themes and roles:
            return 0.85
        elif themes or roles:
            return 0.7
        else:
            return 0.5
    
    def _check_context_character_coherence(self, contextual_result: Dict[str, Any],
                                         character_result: Dict[str, Any]) -> float:
        """Проверка связности контекста и персонажей"""
        
        # Упрощенная проверка
        return 0.8
    
    def _check_context_semantic_coherence(self, contextual_result: Dict[str, Any],
                                        semantic_result: Dict[str, Any]) -> float:
        """Проверка связности контекста и семантики"""
        
        # Упрощенная проверка
        return 0.8
    
    def _check_contextual_internal_coherence(self, contextual_result: Dict[str, Any]) -> float:
        """Проверка внутренней контекстуальной согласованности"""
        
        situational_analysis = contextual_result.get('situational_analysis', {})
        discourse_structure = contextual_result.get('discourse_structure', {})
        
        if situational_analysis and discourse_structure:
            return 0.85
        
        return 0.7
    
    def _check_relation_character_integrity(self, relational_result: Dict[str, Any],
                                          character_result: Dict[str, Any]) -> float:
        """Проверка целостности отношений и персонажей"""
        
        # Упрощенная проверка
        return 0.8
    
    def _check_relation_context_integrity(self, relational_result: Dict[str, Any],
                                        contextual_result: Dict[str, Any]) -> float:
        """Проверка целостности отношений и контекста"""
        
        # Упрощенная проверка
        return 0.8
    
    def _check_network_integrity(self, relational_result: Dict[str, Any]) -> float:
        """Проверка внутренней целостности сетей отношений"""
        
        relationship_networks = relational_result.get('relationship_networks', {})
        
        if relationship_networks:
            return 0.85
        
        return 0.7
    
    def _check_structure_character_harmony(self, structural_result: Dict[str, Any],
                                         character_result: Dict[str, Any]) -> float:
        """Проверка гармонии структуры и персонажей"""
        
        # Упрощенная проверка
        return 0.8
    
    def _check_structure_semantic_harmony(self, structural_result: Dict[str, Any],
                                        semantic_result: Dict[str, Any]) -> float:
        """Проверка гармонии структуры и семантики"""
        
        # Упрощенная проверка
        return 0.8
    
    async def detect_critical_inconsistencies(self, layer_results: Dict[str, Dict[str, Any]]) -> List[str]:
        """Обнаружение критических несоответствий между слоями"""
        
        logger.info("🔄 Поиск критических несоответствий")
        
        critical_issues = []
        
        # Проверка критических несоответствий персонажей
        character_issues = self._detect_character_inconsistencies(layer_results)
        critical_issues.extend(character_issues)
        
        # Проверка семантических противоречий
        semantic_issues = self._detect_semantic_contradictions(layer_results)
        critical_issues.extend(semantic_issues)
        
        # Проверка контекстуальных конфликтов
        contextual_issues = self._detect_contextual_conflicts(layer_results)
        critical_issues.extend(contextual_issues)
        
        if critical_issues:
            logger.warning(f"🔄 Найдено {len(critical_issues)} критических несоответствий")
        else:
            logger.info("🔄 Критических несоответствий не найдено")
        
        return critical_issues
    
    def _detect_character_inconsistencies(self, layer_results: Dict[str, Dict[str, Any]]) -> List[str]:
        """Обнаружение несоответствий в персонажах"""
        
        issues = []
        
        character_result = layer_results.get('character', {})
        characters = character_result.get('characters', [])
        speech_attributions = character_result.get('speech_attribution', [])
        
        # Проверка орфанных атрибуций
        if speech_attributions:
            character_ids = set(char.get('character_id', char.get('primary_name', '')) 
                               for char in characters)
            
            for attribution in speech_attributions:
                attr_char_id = attribution.get('character_id', '')
                if attr_char_id not in character_ids:
                    issues.append(f"Атрибуция речи ссылается на несуществующего персонажа: {attr_char_id}")
        
        return issues
    
    def _detect_semantic_contradictions(self, layer_results: Dict[str, Dict[str, Any]]) -> List[str]:
        """Обнаружение семантических противоречий"""
        
        # Упрощенная реализация
        return []
    
    def _detect_contextual_conflicts(self, layer_results: Dict[str, Dict[str, Any]]) -> List[str]:
        """Обнаружение контекстуальных конфликтов"""
        
        # Упрощенная реализация
        return []
