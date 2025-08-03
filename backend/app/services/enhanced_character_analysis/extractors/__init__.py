"""
Модульные экстракторы для анализа персонажей
"""

from .character_extractor import CharacterExtractor
from .speech_attributor import SpeechAttributor
from .behavior_analyzer import BehaviorAnalyzer
from .emotion_analyzer import EmotionAnalyzer
from .interaction_analyzer import InteractionAnalyzer

__all__ = [
    'CharacterExtractor',
    'SpeechAttributor', 
    'BehaviorAnalyzer',
    'EmotionAnalyzer',
    'InteractionAnalyzer'
]
