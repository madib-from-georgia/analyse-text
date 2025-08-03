"""
Модели данных для chunked_character_analysis
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum

# Импортируем существующие модели для совместимости
from ..enhanced_character_analysis.models import (
    EnhancedCharacter, 
    BehaviorAnalysis, 
    EmotionAnalysis, 
    SpeechAttribution, 
    CharacterInteraction,
    Gender,
    RoleInText
)

@dataclass
class TextChunk:
    """Фрагмент текста для анализа"""
    chunk_id: str
    text: str
    start_position: int
    end_position: int
    overlap_start: int = 0  # Размер перекрытия с предыдущим чанком
    overlap_end: int = 0    # Размер перекрытия со следующим чанком
    
    def __len__(self) -> int:
        return len(self.text)
    
    def get_clean_text(self) -> str:
        """Получить текст без перекрытий"""
        start = self.overlap_start
        end = len(self.text) - self.overlap_end if self.overlap_end > 0 else len(self.text)
        return self.text[start:end]

@dataclass 
class UnifiedAnalysisResult:
    """Результат объединенного анализа одного чанка"""
    chunk_id: str
    success: bool
    processing_time: float
    
    # Результаты анализов
    behaviors: List[BehaviorAnalysis] = field(default_factory=list)
    emotions: List[EmotionAnalysis] = field(default_factory=list)
    speech_attributions: List[SpeechAttribution] = field(default_factory=list)
    interactions: List[CharacterInteraction] = field(default_factory=list)
    
    # Метаданные
    raw_llm_response: str = ""
    error_message: Optional[str] = None
    characters_found_in_chunk: List[str] = field(default_factory=list)
    
    def get_total_findings(self) -> int:
        """Общее количество найденных элементов"""
        return (len(self.behaviors) + len(self.emotions) + 
                len(self.speech_attributions) + len(self.interactions))
    
    def get_statistics(self) -> Dict[str, Any]:
        """Статистика по чанку"""
        return {
            'chunk_id': self.chunk_id,
            'success': self.success,
            'processing_time': self.processing_time,
            'total_findings': self.get_total_findings(),
            'behaviors_count': len(self.behaviors),
            'emotions_count': len(self.emotions),
            'speech_count': len(self.speech_attributions),
            'interactions_count': len(self.interactions),
            'characters_in_chunk': len(self.characters_found_in_chunk),
            'error_message': self.error_message
        }

@dataclass
class ChunkedAnalysisResult:
    """Итоговый результат анализа с разбиением на чанки"""
    characters: List[EnhancedCharacter]
    success: bool
    processing_time: float
    
    # Статистика по чанкам
    total_chunks: int
    successful_chunks: int
    failed_chunks: int
    chunk_results: List[UnifiedAnalysisResult] = field(default_factory=list)
    
    # Агрегированная статистика
    total_behaviors: int = 0
    total_emotions: int = 0
    total_speech_attributions: int = 0
    total_interactions: int = 0
    
    # Метаданные
    text_length: int = 0
    chunk_size_used: int = 0
    overlap_size_used: int = 0
    error_message: Optional[str] = None
    
    def get_success_rate(self) -> float:
        """Процент успешно обработанных чанков"""
        if self.total_chunks == 0:
            return 0.0
        return (self.successful_chunks / self.total_chunks) * 100
    
    def get_character_by_id(self, character_id: str) -> Optional[EnhancedCharacter]:
        """Получить персонажа по ID"""
        for char in self.characters:
            if char.character_id == character_id:
                return char
        return None
    
    def get_chunk_statistics(self) -> List[Dict[str, Any]]:
        """Статистика по каждому чанку"""
        return [chunk.get_statistics() for chunk in self.chunk_results]
    
    def get_overall_statistics(self) -> Dict[str, Any]:
        """Общая статистика анализа"""
        return {
            'success': self.success,
            'characters_count': len(self.characters),
            'processing_time': self.processing_time,
            'text_length': self.text_length,
            'chunk_size_used': self.chunk_size_used,
            'total_chunks': self.total_chunks,
            'successful_chunks': self.successful_chunks,
            'failed_chunks': self.failed_chunks,
            'success_rate': self.get_success_rate(),
            'total_behaviors': self.total_behaviors,
            'total_emotions': self.total_emotions,
            'total_speech_attributions': self.total_speech_attributions,
            'total_interactions': self.total_interactions,
            'total_findings': (self.total_behaviors + self.total_emotions + 
                             self.total_speech_attributions + self.total_interactions),
            'average_processing_time_per_chunk': (
                self.processing_time / self.total_chunks if self.total_chunks > 0 else 0
            )
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертация в словарь для JSON сериализации"""
        return {
            'characters': [char.to_dict() for char in self.characters],
            'statistics': self.get_overall_statistics(),
            'chunk_statistics': self.get_chunk_statistics(),
            'error_message': self.error_message
        }

# Утилиты для создания ID
def create_chunk_id(index: int) -> str:
    """Создание ID чанка"""
    return f"chunk_{index:03d}"

def create_analysis_id(chunk_id: str, analysis_type: str, index: int) -> str:
    """Создание ID для элемента анализа"""
    return f"{chunk_id}_{analysis_type}_{index:03d}"