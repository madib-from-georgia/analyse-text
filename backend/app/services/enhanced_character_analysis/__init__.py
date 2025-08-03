"""
Расширенная система анализа персонажей
Модульная архитектура для комплексного анализа персонажей в художественных текстах
"""

from .models import (
    EnhancedCharacter,
    SpeechAttribution,
    BehaviorAnalysis,
    EmotionAnalysis,
    CharacterInteraction,
    EnhancedAnalysisResult,
    AnalysisType,
    Gender,
    RoleInText
)

from .enhanced_extractor import EnhancedCharacterExtractor

__version__ = "1.0.0"

__all__ = [
    # Основные классы
    'EnhancedCharacterExtractor',
    
    # Модели данных
    'EnhancedCharacter',
    'SpeechAttribution',
    'BehaviorAnalysis',
    'EmotionAnalysis',
    'CharacterInteraction',
    'EnhancedAnalysisResult',
    
    # Енумы
    'AnalysisType',
    'Gender',
    'RoleInText'
]
