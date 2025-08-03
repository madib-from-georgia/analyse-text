"""
Модели данных для NLP v3
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime


@dataclass
class Character:
    """
    Модель персонажа
    
    Attributes:
        id: Уникальный идентификатор персонажа
        name: Имя персонажа
        description: Описание персонажа (возраст, профессия и т.д.)
        source: Источник извлечения ("character_list", "llm", "inference")
    """
    id: str
    name: str
    description: Optional[str] = None
    source: str = "unknown"
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертация в словарь для JSON сериализации"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "source": self.source
        }


@dataclass
class SpeechAttribution:
    """
    Атрибуция речи персонажу
    
    Attributes:
        character_id: ID персонажа
        text: Текст речи
        confidence: Уверенность в атрибуции (0.0-1.0)
        context: Контекст, в котором была произнесена речь
        character_name: Имя персонажа (для удобства)
        position: Позиция в тексте
        metadata: Дополнительные метаданные
    """
    character_id: str
    text: str
    confidence: float = 1.0
    context: Optional[str] = None
    character_name: Optional[str] = None
    position: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертация в словарь для JSON сериализации"""
        return {
            "character_id": self.character_id,
            "text": self.text,
            "confidence": self.confidence,
            "context": self.context,
            "character_name": self.character_name,
            "position": self.position,
            "metadata": self.metadata
        }


@dataclass
class BehaviorAnalysis:
    """
    Анализ поведения персонажа
    
    Attributes:
        character_id: ID персонажа
        behaviors: Список выявленных поведенческих паттернов
        context: Контекст, в котором проявилось поведение
        confidence: Уверенность в анализе (0.0-1.0)
    """
    character_id: str
    behaviors: List[str]
    context: str
    confidence: float = 1.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертация в словарь для JSON сериализации"""
        return {
            "character_id": self.character_id,
            "behaviors": self.behaviors,
            "context": self.context,
            "confidence": self.confidence
        }


@dataclass
class EmotionAnalysis:
    """
    Анализ эмоций персонажа
    
    Attributes:
        character_id: ID персонажа
        emotions: Список выявленных эмоций
        intensity: Интенсивность эмоций (0.0-1.0)
        context: Контекст, в котором проявились эмоции
        confidence: Уверенность в анализе (0.0-1.0)
    """
    character_id: str
    emotions: List[str]
    intensity: float
    context: str
    confidence: float = 1.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертация в словарь для JSON сериализации"""
        return {
            "character_id": self.character_id,
            "emotions": self.emotions,
            "intensity": self.intensity,
            "context": self.context,
            "confidence": self.confidence
        }


@dataclass
class StructuralAnalysis:
    """
    Структурный анализ текста
    
    Attributes:
        acts: Список актов/действий
        scenes: Список сцен
        themes: Основные темы произведения
        confidence: Уверенность в анализе (0.0-1.0)
    """
    acts: List[Dict[str, Any]] = field(default_factory=list)
    scenes: List[Dict[str, Any]] = field(default_factory=list)
    themes: List[str] = field(default_factory=list)
    confidence: float = 1.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертация в словарь для JSON сериализации"""
        return {
            "acts": self.acts,
            "scenes": self.scenes,
            "themes": self.themes,
            "confidence": self.confidence
        }


@dataclass
class NLPv3Result:
    """
    Итоговый результат NLP v3
    
    Attributes:
        session_id: ID сессии обработки
        characters: Список найденных персонажей
        speech_attributions: Список атрибуций речи
        behavior_analyses: Список анализов поведения
        emotion_analyses: Список анализов эмоций
        structural_analysis: Структурный анализ текста
        processing_time: Время обработки в секундах
        created_at: Время создания результата
    """
    session_id: str
    characters: List[Character] = field(default_factory=list)
    speech_attributions: List[SpeechAttribution] = field(default_factory=list)
    behavior_analyses: List[BehaviorAnalysis] = field(default_factory=list)
    emotion_analyses: List[EmotionAnalysis] = field(default_factory=list)
    structural_analysis: Optional[StructuralAnalysis] = None
    processing_time: float = 0.0
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертация в словарь для JSON сериализации"""
        return {
            "session_id": self.session_id,
            "characters": [c.to_dict() for c in self.characters],
            "speech_attributions": [s.to_dict() for s in self.speech_attributions],
            "behavior_analyses": [b.to_dict() for b in self.behavior_analyses],
            "emotion_analyses": [e.to_dict() for e in self.emotion_analyses],
            "structural_analysis": self.structural_analysis.to_dict() if self.structural_analysis else None,
            "processing_time": self.processing_time,
            "created_at": self.created_at.isoformat()
        }
    
    def get_character_by_id(self, character_id: str) -> Optional[Character]:
        """
        Получение персонажа по ID
        
        Args:
            character_id: ID персонажа
            
        Returns:
            Персонаж или None, если не найден
        """
        for character in self.characters:
            if character.id == character_id:
                return character
        return None
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Получение статистики результата
        
        Returns:
            Словарь со статистикой
        """
        return {
            "total_characters": len(self.characters),
            "total_speech_attributions": len(self.speech_attributions),
            "total_behavior_analyses": len(self.behavior_analyses),
            "total_emotion_analyses": len(self.emotion_analyses),
            "has_structural_analysis": self.structural_analysis is not None,
            "processing_time": self.processing_time
        }
