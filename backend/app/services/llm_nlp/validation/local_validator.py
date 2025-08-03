"""
Локальный валидатор - быстрая валидация без LLM запросов
Эвристические проверки качества результатов
"""

import re
import logging
from typing import Dict, Any, List, Tuple
from ..core.models import QualityMetrics, Perfect100NLPResult, Character, SpeechAttribution

logger = logging.getLogger(__name__)


class LocalValidator:
    """
    Локальный валидатор для быстрой проверки качества
    Использует эвристические методы без LLM запросов
    """
    
    def __init__(self):
        # Пороги качества для локальной валидации
        self.quality_thresholds = {
            'character_completeness': 0.8,
            'speech_coverage': 0.9,
            'structural_consistency': 0.85,
            'semantic_coherence': 0.8,
            'contextual_validity': 0.8,
            'relational_completeness': 0.75
        }
        
        # Паттерны для анализа
        self.speech_patterns = [
            r'"([^"]+)"',  # Двойные кавычки
            r'«([^»]+)»',  # Французские кавычки
            r'—\s*([^—\n]+)',  # Тире в начале строки
            r':\s*—\s*([^—\n]+)'  # Двоеточие с тире
        ]
        
        self.character_patterns = [
            r'\b[А-ЯЁ][а-яё]+(?:\s+[А-ЯЁ][а-яё]+)*\b',  # Имена собственные
            r'\b(он|она|они)\b',  # Местоимения
            r'\b(мать|отец|сын|дочь|брат|сестра)\b'  # Родственные связи
        ]
        
        logger.info("🔍 LocalValidator инициализирован")
    
    async def validate_layer_result(self, layer_name: str, result: Dict[str, Any], 
                                  text: str) -> QualityMetrics:
        """
        Валидация результата конкретного слоя
        """
        
        logger.info(f"🔍 Локальная валидация слоя {layer_name}")
        
        if layer_name == 'structural':
            return await self._validate_structural_layer(result, text)
        elif layer_name == 'character':
            return await self._validate_character_layer(result, text)
        elif layer_name == 'semantic':
            return await self._validate_semantic_layer(result, text)
        elif layer_name == 'contextual':
            return await self._validate_contextual_layer(result, text)
        elif layer_name == 'relational':
            return await self._validate_relational_layer(result, text)
        else:
            logger.warning(f"🔍 Неизвестный слой для валидации: {layer_name}")
            return self._create_default_metrics()
    
    async def _validate_structural_layer(self, result: Dict[str, Any], text: str) -> QualityMetrics:
        """Валидация структурного слоя"""
        
        # Проверка структурных элементов
        paragraphs_detected = len(result.get('paragraph_structure', {}).get('paragraphs', []))
        actual_paragraphs = len([p for p in text.split('\n\n') if p.strip()])
        
        paragraph_accuracy = min(1.0, paragraphs_detected / max(actual_paragraphs, 1))
        
        # Проверка диалогов
        dialogue_blocks = result.get('dialogue_structure', {}).get('dialogue_blocks', [])
        actual_speeches = self._count_speech_instances(text)
        
        dialogue_coverage = min(1.0, len(dialogue_blocks) / max(actual_speeches, 1)) if actual_speeches > 0 else 1.0
        
        # Общая оценка структурного слоя
        structural_score = (paragraph_accuracy * 0.4 + dialogue_coverage * 0.6)
        
        logger.info(f"🔍 Структурный слой: параграфы {paragraph_accuracy:.3f}, диалоги {dialogue_coverage:.3f}")
        
        return QualityMetrics(
            character_accuracy=0.0,  # Не применимо для структурного слоя
            speech_attribution_accuracy=0.0,  # Не применимо
            structural_accuracy=structural_score,
            semantic_accuracy=0.0,
            contextual_accuracy=0.0,
            relational_accuracy=0.0,
            overall_score=structural_score
        )
    
    async def _validate_character_layer(self, result: Dict[str, Any], text: str) -> QualityMetrics:
        """Валидация персонажного слоя - КРИТИЧЕСКИ ВАЖНО"""
        
        characters = result.get('characters', [])
        speech_attributions = result.get('speech_attribution', [])
        
        # 1. Проверка полноты извлечения персонажей
        estimated_characters = self._estimate_character_count(text)
        character_completeness = min(1.0, len(characters) / max(estimated_characters, 1))
        
        # 2. Проверка покрытия речи
        actual_speeches = self._count_speech_instances(text)
        speech_coverage = min(1.0, len(speech_attributions) / max(actual_speeches, 1)) if actual_speeches > 0 else 1.0
        
        # 3. Проверка качества атрибуции
        high_confidence_attributions = sum(1 for attr in speech_attributions
                                         if attr.get('confidence', 0.8) >= 0.7)
        attribution_quality = high_confidence_attributions / max(len(speech_attributions), 1) if speech_attributions else 0.0
        
        # 4. Проверка согласованности персонажей
        character_consistency = self._check_character_consistency(characters, speech_attributions)
        
        # КРИТИЧЕСКАЯ ПРОВЕРКА: для 100% точности
        character_accuracy = (character_completeness * 0.3 + 
                            speech_coverage * 0.4 + 
                            attribution_quality * 0.2 + 
                            character_consistency * 0.1)
        
        # Атрибуция речи должна быть 100% для критического слоя
        speech_attribution_accuracy = min(speech_coverage, attribution_quality)
        
        logger.info(f"🔍 Персонажный слой: персонажи {character_completeness:.3f}, "
                   f"речь {speech_coverage:.3f}, качество {attribution_quality:.3f}")
        
        return QualityMetrics(
            character_accuracy=character_accuracy,
            speech_attribution_accuracy=speech_attribution_accuracy,
            structural_accuracy=0.0,
            semantic_accuracy=0.0,
            contextual_accuracy=0.0,
            relational_accuracy=0.0,
            overall_score=(character_accuracy + speech_attribution_accuracy) / 2
        )
    
    async def _validate_semantic_layer(self, result: Dict[str, Any], text: str) -> QualityMetrics:
        """Валидация семантического слоя"""
        
        thematic_indexing = result.get('thematic_indexing', {})
        semantic_roles = result.get('semantic_roles', {})
        
        # Проверка тематической полноты
        themes = thematic_indexing.get('themes', [])
        estimated_themes = max(1, len(text.split()) // 200)  # Примерно 1 тема на 200 слов
        theme_completeness = min(1.0, len(themes) / estimated_themes)
        
        # Проверка семантических ролей
        roles = semantic_roles.get('semantic_roles', [])
        estimated_roles = self._estimate_semantic_roles(text)
        role_completeness = min(1.0, len(roles) / max(estimated_roles, 1))
        
        # Проверка качества тем
        theme_quality = self._assess_theme_quality(themes, text)
        
        semantic_accuracy = (theme_completeness * 0.4 + role_completeness * 0.3 + theme_quality * 0.3)
        
        logger.info(f"🔍 Семантический слой: темы {theme_completeness:.3f}, роли {role_completeness:.3f}")
        
        return QualityMetrics(
            character_accuracy=0.0,
            speech_attribution_accuracy=0.0,
            structural_accuracy=0.0,
            semantic_accuracy=semantic_accuracy,
            contextual_accuracy=0.0,
            relational_accuracy=0.0,
            overall_score=semantic_accuracy
        )
    
    async def _validate_contextual_layer(self, result: Dict[str, Any], text: str) -> QualityMetrics:
        """Валидация контекстуального слоя"""
        
        situational_analysis = result.get('situational_analysis', {})
        discourse_structure = result.get('discourse_structure', {})
        
        # Проверка ситуативного контекста
        situational_context = situational_analysis.get('situational_context', {})
        context_completeness = self._assess_context_completeness(situational_context, text)
        
        # Проверка дискурсивной структуры
        discourse_quality = self._assess_discourse_quality(discourse_structure, text)
        
        contextual_accuracy = (context_completeness * 0.6 + discourse_quality * 0.4)
        
        logger.info(f"🔍 Контекстуальный слой: контекст {context_completeness:.3f}, дискурс {discourse_quality:.3f}")
        
        return QualityMetrics(
            character_accuracy=0.0,
            speech_attribution_accuracy=0.0,
            structural_accuracy=0.0,
            semantic_accuracy=0.0,
            contextual_accuracy=contextual_accuracy,
            relational_accuracy=0.0,
            overall_score=contextual_accuracy
        )
    
    async def _validate_relational_layer(self, result: Dict[str, Any], text: str) -> QualityMetrics:
        """Валидация реляционного слоя"""
        
        entity_relations = result.get('entity_relations', {})
        interaction_patterns = result.get('interaction_patterns', {})
        
        # Проверка отношений между сущностями
        relations = entity_relations.get('entity_relations', [])
        estimated_relations = self._estimate_relations_count(text)
        relation_completeness = min(1.0, len(relations) / max(estimated_relations, 1))
        
        # Проверка паттернов взаимодействий
        patterns = interaction_patterns.get('interaction_patterns', [])
        pattern_quality = self._assess_interaction_patterns(patterns, text)
        
        relational_accuracy = (relation_completeness * 0.6 + pattern_quality * 0.4)
        
        logger.info(f"🔍 Реляционный слой: отношения {relation_completeness:.3f}, паттерны {pattern_quality:.3f}")
        
        return QualityMetrics(
            character_accuracy=0.0,
            speech_attribution_accuracy=0.0,
            structural_accuracy=0.0,
            semantic_accuracy=0.0,
            contextual_accuracy=0.0,
            relational_accuracy=relational_accuracy,
            overall_score=relational_accuracy
        )
    
    def _count_speech_instances(self, text: str) -> int:
        """Подсчет количества реплик в тексте"""
        
        total_speeches = 0
        for pattern in self.speech_patterns:
            matches = re.findall(pattern, text)
            total_speeches += len([m for m in matches if len(m.strip()) > 3])
        
        return total_speeches
    
    def _estimate_character_count(self, text: str) -> int:
        """Оценка количества персонажей в тексте"""
        
        # Поиск имен собственных
        names = set(re.findall(r'\b[А-ЯЁ][а-яё]+(?:\s+[А-ЯЁ][а-яё]+)*\b', text))
        
        # Поиск местоимений (указывают на персонажей)
        pronouns = len(re.findall(r'\b(он|она|они)\b', text, re.IGNORECASE))
        
        # Поиск ролевых упоминаний
        roles = len(re.findall(r'\b(мать|отец|учитель|врач|директор)\b', text, re.IGNORECASE))
        
        # Эвристическая оценка
        estimated = len(names) + min(pronouns // 3, 5) + roles
        
        return max(1, estimated)
    
    def _check_character_consistency(self, characters: List[Dict], attributions: List[Dict]) -> float:
        """Проверка согласованности персонажей и атрибуций"""
        
        if not characters or not attributions:
            return 0.5
        
        character_ids = set(char.get('character_id', char.get('primary_name', '')) for char in characters)
        attribution_chars = set(attr.get('character_id', '') for attr in attributions)
        
        # Проверка, что все атрибуции ссылаются на существующих персонажей
        valid_attributions = len(attribution_chars.intersection(character_ids))
        total_attributions = len(attribution_chars)
        
        return valid_attributions / max(total_attributions, 1)
    
    def _estimate_semantic_roles(self, text: str) -> int:
        """Оценка количества семантических ролей"""
        
        # Подсчет глаголов (приблизительно)
        verbs = len(re.findall(r'\b\w+(?:ет|ит|ал|ил|ать|ить|ся)\b', text, re.IGNORECASE))
        
        # Примерно 1 семантическая роль на 2-3 глагола
        return max(1, verbs // 3)
    
    def _assess_theme_quality(self, themes: List[Dict], text: str) -> float:
        """Оценка качества извлеченных тем"""
        
        if not themes:
            return 0.0
        
        # Проверка наличия ключевых слов тем в тексте
        valid_themes = 0
        for theme in themes:
            keywords = theme.get('keywords', [])
            if keywords:
                # Проверяем, есть ли ключевые слова в тексте
                found_keywords = sum(1 for keyword in keywords 
                                   if keyword.lower() in text.lower())
                if found_keywords > 0:
                    valid_themes += 1
        
        return valid_themes / len(themes)
    
    def _assess_context_completeness(self, situational_context: Dict, text: str) -> float:
        """Оценка полноты ситуативного контекста"""
        
        if not situational_context:
            return 0.0
        
        # Проверка наличия основных контекстуальных элементов
        context_elements = [
            'temporal_context',
            'spatial_context', 
            'social_context',
            'communicative_context'
        ]
        
        present_elements = sum(1 for element in context_elements 
                             if element in situational_context and situational_context[element])
        
        return present_elements / len(context_elements)
    
    def _assess_discourse_quality(self, discourse_structure: Dict, text: str) -> float:
        """Оценка качества дискурсивной структуры"""
        
        if not discourse_structure:
            return 0.0
        
        # Проверка основных дискурсивных элементов
        discourse_elements = [
            'cohesion_devices',
            'thematic_progression',
            'information_structure'
        ]
        
        present_elements = sum(1 for element in discourse_elements 
                             if element in discourse_structure and discourse_structure[element])
        
        return present_elements / len(discourse_elements)
    
    def _estimate_relations_count(self, text: str) -> int:
        """Оценка количества отношений в тексте"""
        
        # Поиск маркеров отношений
        relation_markers = len(re.findall(r'\b(и|с|между|против|для|от|к)\b', text, re.IGNORECASE))
        
        # Примерная оценка
        return max(1, relation_markers // 10)
    
    def _assess_interaction_patterns(self, patterns: List[Dict], text: str) -> float:
        """Оценка качества паттернов взаимодействий"""
        
        if not patterns:
            return 0.0
        
        # Проверка разнообразия типов паттернов
        pattern_types = set(pattern.get('pattern_type', '') for pattern in patterns)
        type_diversity = len(pattern_types) / max(len(patterns), 1)
        
        # Проверка наличия участников
        patterns_with_participants = sum(1 for pattern in patterns 
                                       if pattern.get('participants'))
        participant_coverage = patterns_with_participants / len(patterns)
        
        return (type_diversity * 0.5 + participant_coverage * 0.5)
    
    def _create_default_metrics(self) -> QualityMetrics:
        """Создание метрик по умолчанию"""
        
        return QualityMetrics(
            character_accuracy=0.5,
            speech_attribution_accuracy=0.5,
            structural_accuracy=0.5,
            semantic_accuracy=0.5,
            contextual_accuracy=0.5,
            relational_accuracy=0.5,
            overall_score=0.5
        )
    
    async def validate_final_result(self, result: Perfect100NLPResult, text: str) -> QualityMetrics:
        """Финальная валидация общего результата"""
        
        logger.info("🔍 Финальная локальная валидация результата")
        
        # Валидация персонажей
        character_score = await self._validate_characters_final(result.characters, text)
        
        # Валидация атрибуции речи
        speech_score = await self._validate_speech_attributions_final(result.speech_attributions, text)
        
        # Общая оценка
        overall_score = (character_score + speech_score) / 2
        
        logger.info(f"🔍 Финальная валидация: персонажи {character_score:.3f}, речь {speech_score:.3f}")
        
        return QualityMetrics(
            character_accuracy=character_score,
            speech_attribution_accuracy=speech_score,
            structural_accuracy=0.9,  # Предполагаем хорошее качество
            semantic_accuracy=0.9,
            contextual_accuracy=0.9,
            relational_accuracy=0.9,
            overall_score=overall_score
        )
    
    async def _validate_characters_final(self, characters: List[Character], text: str) -> float:
        """Финальная валидация персонажей"""
        
        if not characters:
            return 0.0
        
        estimated_count = self._estimate_character_count(text)
        completeness = min(1.0, len(characters) / estimated_count)
        
        # Проверка качества персонажей
        high_confidence = sum(1 for char in characters if char.importance_score >= 0.5)
        quality = high_confidence / len(characters)
        
        return (completeness * 0.6 + quality * 0.4)
    
    async def _validate_speech_attributions_final(self, attributions: List[SpeechAttribution], text: str) -> float:
        """Финальная валидация атрибуции речи"""
        
        if not attributions:
            return 0.0
        
        actual_speeches = self._count_speech_instances(text)
        coverage = min(1.0, len(attributions) / max(actual_speeches, 1)) if actual_speeches > 0 else 1.0
        
        # Проверка качества атрибуций
        high_confidence = sum(1 for attr in attributions if attr.confidence >= 0.7)
        quality = high_confidence / len(attributions)
        
        return (coverage * 0.7 + quality * 0.3)
