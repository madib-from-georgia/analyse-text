"""
Ядро NLP v3 - базовые компоненты
"""

from .logger import SimpleNLPLogger
from .file_manager import FileManager
from .models import (
    Character,
    SpeechAttribution,
    BehaviorAnalysis,
    EmotionAnalysis,
    StructuralAnalysis,
    NLPv3Result
)

__all__ = [
    'SimpleNLPLogger',
    'FileManager',
    'Character',
    'SpeechAttribution',
    'BehaviorAnalysis',
    'EmotionAnalysis',
    'StructuralAnalysis',
    'NLPv3Result'
]
