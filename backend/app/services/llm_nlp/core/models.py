"""
Модели данных для LLM-основанного NLP модуля
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Set
from enum import Enum
import datetime


class LayerType(Enum):
    """Типы слоев обработки"""
    STRUCTURAL = "structural"
    SEMANTIC = "semantic"
    CHARACTER = "character"
    CONTEXTUAL = "contextual"
    RELATIONAL = "relational"


class SpeechType(Enum):
    """Типы речи персонажей"""
    DIALOGUE = "dialogue"
    MONOLOGUE = "monologue"
    INTERNAL_SPEECH = "internal_speech"
    INDIRECT_SPEECH = "indirect_speech"


@dataclass
class Character:
    """Персонаж произведения с расширенными характеристиками"""
    character_id: str
    primary_name: str
    alternative_names: List[str] = field(default_factory=list)
    pronouns: List[str] = field(default_factory=list)
    gender: str = "unknown"  # male/female/unknown/collective
    social_status: str = ""
    role_in_text: str = "minor"  # main/secondary/minor/collective
    mentions: List[Dict[str, Any]] = field(default_factory=list)
    total_mentions: int = 0
    importance_score: float = 0.0
    character_traits: List[str] = field(default_factory=list)
    relationships: List[str] = field(default_factory=list)


@dataclass
class SpeechAttribution:
    """Атрибуция речи персонажу с детальной информацией"""
    speech_id: str
    text: str
    character_id: str
    character_name: str
    position: Dict[str, int]
    speech_type: SpeechType
    confidence: float
    attribution_reasoning: str
    grammatical_markers: List[str] = field(default_factory=list)
    context_clues: List[str] = field(default_factory=list)
    dialogue_context: Dict[str, Any] = field(default_factory=dict)
    temporal_position: str = ""


@dataclass
class EmotionalMarkup:
    """Эмоциональная разметка текста"""
    text: str
    position: int
    emotion: str
    intensity: float
    character_name: Optional[str] = None
    confidence: float = 0.0


@dataclass
class ContextMarkup:
    """Контекстуальная разметка"""
    text: str
    position: int
    context_type: str
    description: str


@dataclass
class QualityMetrics:
    """Метрики качества обработки для 100% точности"""
    speech_attribution_accuracy: float = 0.0
    character_extraction_accuracy: float = 0.0
    character_accuracy: float = 0.0  # Алиас для совместимости
    dialogue_coverage: float = 0.0
    structural_completeness: float = 0.0
    structural_accuracy: float = 0.0  # Алиас для совместимости
    semantic_completeness: float = 0.0
    semantic_accuracy: float = 0.0  # Алиас для совместимости
    contextual_completeness: float = 0.0
    contextual_accuracy: float = 0.0  # Алиас для совместимости
    relational_completeness: float = 0.0
    relational_accuracy: float = 0.0  # Алиас для совместимости
    overall_completeness: float = 0.0
    overall_score: float = 0.0  # Алиас для overall_completeness


@dataclass
class ProcessingStats:
    """Статистика обработки и оптимизации"""
    total_requests: int = 0
    processing_time: float = 0.0
    optimization_score: float = 0.0
    layer_requests: Dict[str, int] = field(default_factory=dict)
    retry_count: int = 0
    cache_hits: int = 0


@dataclass
class Perfect100NLPResult:
    """
    Результат NLP обработки с гарантией 100% точности
    всех функций из docs/modules/nlp-processing/README.md
    """
    # Результаты по слоям
    structural_result: Dict[str, Any] = field(default_factory=dict)
    semantic_result: Dict[str, Any] = field(default_factory=dict)
    character_result: Dict[str, Any] = field(default_factory=dict)
    contextual_result: Dict[str, Any] = field(default_factory=dict)
    relational_result: Dict[str, Any] = field(default_factory=dict)
    
    # Основные данные
    characters: List[Character] = field(default_factory=list)
    speech_attribution: List[SpeechAttribution] = field(default_factory=list)
    emotional_markup: List[EmotionalMarkup] = field(default_factory=list)
    context_markup: List[ContextMarkup] = field(default_factory=list)
    
    # Метрики качества
    quality_metrics: QualityMetrics = field(default_factory=QualityMetrics)
    processing_stats: ProcessingStats = field(default_factory=ProcessingStats)
    
    # Метаданные
    timestamp: datetime.datetime = field(default_factory=datetime.datetime.now)
    text_length: int = 0
    meets_100_percent_requirement: bool = False


@dataclass
class ValidationResult:
    """Результат валидации слоя или общего анализа"""
    passed: bool
    score: float
    details: Dict[str, Any] = field(default_factory=dict)
    needs_retry: bool = False
    retry_suggestions: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)


@dataclass
class TextComplexity:
    """Анализ сложности текста для оптимизации"""
    word_count: int
    estimated_characters: int
    dialogue_density: float
    structural_complexity: float
    is_simple: bool
    is_medium: bool
    is_complex: bool


@dataclass
class LayerResult:
    """Результат обработки одного слоя"""
    layer_type: LayerType
    data: Dict[str, Any]
    quality_score: float
    processing_time: float
    requests_used: int
    validation_passed: bool
    errors: List[str] = field(default_factory=list)


@dataclass
class OptimizedPipeline:
    """Оптимизированный пайплайн обработки"""
    structural_requests: int
    semantic_requests: int
    character_requests: int
    contextual_requests: int
    relational_requests: int
    integration_requests: int
    
    @property
    def total_requests(self) -> int:
        return (self.structural_requests + self.semantic_requests + 
                self.character_requests + self.contextual_requests + 
                self.relational_requests + self.integration_requests)


@dataclass
class RetryConfig:
    """Конфигурация повторных попыток"""
    max_retries: int = 3
    base_delay: float = 1.0
    exponential_backoff: bool = True
    jitter: bool = True


@dataclass
class CacheEntry:
    """Запись кэша для оптимизации"""
    key: str
    data: Any
    timestamp: datetime.datetime
    layer_type: LayerType
    ttl_seconds: int = 3600  # 1 час по умолчанию


@dataclass
class MonitoringMetrics:
    """Метрики для мониторинга в продакшене"""
    timestamp: datetime.datetime
    implementation: str  # 'legacy' or 'llm'
    accuracy: float
    processing_time: float
    llm_requests: int
    cost: float
    success: bool
    error_message: str = ""


# Схемы валидации для JSON результатов
STRUCTURAL_SCHEMA = {
    "type": "object",
    "required": ["genre_analysis", "narrative_structure", "navigation_map", "quality_assessment"],
    "properties": {
        "genre_analysis": {"type": "object"},
        "narrative_structure": {"type": "object"},
        "navigation_map": {"type": "object"},
        "quality_assessment": {"type": "object"}
    }
}

SEMANTIC_SCHEMA = {
    "type": "object", 
    "required": ["thematic_indexing", "stylistic_elements", "lexical_markup", "quality_assessment"],
    "properties": {
        "thematic_indexing": {"type": "object"},
        "stylistic_elements": {"type": "object"},
        "lexical_markup": {"type": "object"},
        "quality_assessment": {"type": "object"}
    }
}

CHARACTER_SCHEMA = {
    "type": "object",
    "required": ["characters", "speech_attribution", "behavior_analysis", "quality_assessment"],
    "properties": {
        "characters": {"type": "array"},
        "speech_attribution": {"type": "array"},
        "behavior_analysis": {"type": "object"},
        "quality_assessment": {"type": "object"}
    }
}

CONTEXTUAL_SCHEMA = {
    "type": "object",
    "required": ["temporal_cultural", "intertextual", "social", "quality_assessment"],
    "properties": {
        "temporal_cultural": {"type": "object"},
        "intertextual": {"type": "object"},
        "social": {"type": "object"},
        "quality_assessment": {"type": "object"}
    }
}

RELATIONAL_SCHEMA = {
    "type": "object",
    "required": ["interactions", "communication", "temporal_tracking", "quality_assessment"],
    "properties": {
        "interactions": {"type": "object"},
        "communication": {"type": "object"},
        "temporal_tracking": {"type": "object"},
        "quality_assessment": {"type": "object"}
    }
}
