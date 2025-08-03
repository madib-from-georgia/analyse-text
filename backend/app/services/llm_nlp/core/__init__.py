"""
Ядро LLM-основанного NLP модуля
"""

from .processor import Perfect100NLPProcessor
from .models import (
    Perfect100NLPResult,
    Character,
    SpeechAttribution,
    QualityMetrics,
    ProcessingStats,
    ValidationResult,
    TextComplexity,
    LayerType,
    SpeechType
)
from .exceptions import (
    LLMNLPError,
    ValidationError,
    ProcessingError,
    OptimizationError
)

__all__ = [
    "Perfect100NLPProcessor",
    "Perfect100NLPResult",
    "Character", 
    "SpeechAttribution",
    "QualityMetrics",
    "ProcessingStats",
    "ValidationResult",
    "TextComplexity",
    "LayerType",
    "SpeechType",
    "LLMNLPError",
    "ValidationError",
    "ProcessingError",
    "OptimizationError"
]
