"""
Модели данных для расширенного анализа персонажей
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum

class AnalysisType(str, Enum):
    """Типы анализа персонажей"""
    CHARACTER_EXTRACTION = "character_extraction"
    SPEECH_ATTRIBUTION = "speech_attribution"
    BEHAVIOR_ANALYSIS = "behavior_analysis"
    EMOTION_ANALYSIS = "emotion_analysis"
    INTERACTION_ANALYSIS = "interaction_analysis"

class Gender(str, Enum):
    """Пол персонажа"""
    MALE = "male"
    FEMALE = "female"
    UNKNOWN = "unknown"

class RoleInText(str, Enum):
    """Роль персонажа в тексте"""
    MAIN = "main"
    SECONDARY = "secondary"
    EPISODIC = "episodic"
    COLLECTIVE = "collective"

@dataclass
class SpeechAttribution:
    """Атрибуция речи персонажу"""
    speech_id: str
    text: str
    character_id: str
    start_position: int
    end_position: int
    confidence: float  # 0.0 - 1.0
    attribution_method: str  # direct_marker, contextual, grammatical, semantic
    speech_markers: List[str] = field(default_factory=list)
    reasoning: str = ""

@dataclass
class BehaviorAnalysis:
    """Анализ поведения персонажа"""
    behavior_id: str
    character_id: str
    action_type: str  # physical_action, mental_state, decision, reaction
    description: str
    context: str
    position: int
    intensity: float = 0.5  # 0.0 - 1.0

@dataclass
class EmotionAnalysis:
    """Анализ эмоций персонажа"""
    emotion_id: str
    character_id: str
    emotion_type: str  # joy, anger, fear, sadness, surprise, disgust, etc.
    intensity: float  # 0.0 - 1.0
    trigger: str
    description: str
    position: int
    duration: str = "momentary"  # momentary, short, extended

@dataclass
class CharacterInteraction:
    """Взаимодействие между персонажами"""
    interaction_id: str
    character1_id: str
    character2_id: str
    interaction_type: str  # dialogue, conflict, cooperation, romantic, familial
    description: str
    context: str
    position: int
    intensity: float = 0.5  # 0.0 - 1.0

@dataclass
class EnhancedCharacter:
    """Расширенная модель персонажа"""
    # Базовая информация (совместимость с SimpleCharacter)
    name: str
    aliases: List[str]
    description: str
    importance: float  # 0.0 - 1.0
    first_mention_position: int
    total_mentions: int
    
    # Расширенная информация
    character_id: str
    gender: Gender = Gender.UNKNOWN
    role_in_text: RoleInText = RoleInText.EPISODIC
    social_status: str = ""
    
    # Результаты анализов (заполняются по мере выполнения)
    speech_attributions: List[SpeechAttribution] = field(default_factory=list)
    behaviors: List[BehaviorAnalysis] = field(default_factory=list)
    emotions: List[EmotionAnalysis] = field(default_factory=list)
    interactions: List[CharacterInteraction] = field(default_factory=list)
    
    def add_speech_attribution(self, attribution: SpeechAttribution):
        """Добавить атрибуцию речи"""
        self.speech_attributions.append(attribution)
    
    def add_behavior(self, behavior: BehaviorAnalysis):
        """Добавить поведенческий анализ"""
        self.behaviors.append(behavior)
    
    def add_emotion(self, emotion: EmotionAnalysis):
        """Добавить эмоциональный анализ"""
        self.emotions.append(emotion)
    
    def add_interaction(self, interaction: CharacterInteraction):
        """Добавить взаимодействие"""
        self.interactions.append(interaction)
    
    def get_speech_count(self) -> int:
        """Количество реплик персонажа"""
        return len(self.speech_attributions)
    
    def get_behavior_count(self) -> int:
        """Количество поведенческих проявлений"""
        return len(self.behaviors)
    
    def get_emotion_count(self) -> int:
        """Количество эмоциональных проявлений"""
        return len(self.emotions)
    
    def get_interaction_count(self) -> int:
        """Количество взаимодействий"""
        return len(self.interactions)
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертация в словарь для JSON сериализации"""
        return {
            'name': self.name,
            'aliases': self.aliases,
            'description': self.description,
            'importance': self.importance,
            'first_mention_position': self.first_mention_position,
            'total_mentions': self.total_mentions,
            'character_id': self.character_id,
            'gender': self.gender.value,
            'role_in_text': self.role_in_text.value,
            'social_status': self.social_status,
            'speech_count': self.get_speech_count(),
            'behavior_count': self.get_behavior_count(),
            'emotion_count': self.get_emotion_count(),
            'interaction_count': self.get_interaction_count()
        }

@dataclass
class EnhancedAnalysisResult:
    """Результат расширенного анализа персонажей"""
    characters: List[EnhancedCharacter]
    processing_time: float
    success: bool
    analysis_types_completed: List[str]
    total_speech_attributions: int = 0
    total_behaviors: int = 0
    total_emotions: int = 0
    total_interactions: int = 0
    error_message: Optional[str] = None
    
    def get_character_by_id(self, character_id: str) -> Optional[EnhancedCharacter]:
        """Получить персонажа по ID"""
        for char in self.characters:
            if char.character_id == character_id:
                return char
        return None
    
    def get_characters_by_role(self, role: RoleInText) -> List[EnhancedCharacter]:
        """Получить персонажей по роли"""
        return [char for char in self.characters if char.role_in_text == role]
    
    def get_main_characters(self) -> List[EnhancedCharacter]:
        """Получить главных персонажей"""
        return self.get_characters_by_role(RoleInText.MAIN)
    
    def get_secondary_characters(self) -> List[EnhancedCharacter]:
        """Получить второстепенных персонажей"""
        return self.get_characters_by_role(RoleInText.SECONDARY)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Получить статистику анализа"""
        return {
            'total_characters': len(self.characters),
            'main_characters': len(self.get_main_characters()),
            'secondary_characters': len(self.get_secondary_characters()),
            'episodic_characters': len(self.get_characters_by_role(RoleInText.EPISODIC)),
            'total_speech_attributions': self.total_speech_attributions,
            'total_behaviors': self.total_behaviors,
            'total_emotions': self.total_emotions,
            'total_interactions': self.total_interactions,
            'processing_time': self.processing_time,
            'analysis_types_completed': self.analysis_types_completed,
            'success': self.success
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертация в словарь для JSON сериализации"""
        return {
            'characters': [char.to_dict() for char in self.characters],
            'statistics': self.get_statistics(),
            'error_message': self.error_message
        }

# Утилиты для работы с моделями
def create_character_id(name: str, index: int = 1) -> str:
    """Создание уникального ID персонажа"""
    clean_name = name.replace(' ', '_').replace('-', '_').lower()
    # Убираем специальные символы
    import re
    clean_name = re.sub(r'[^\w_]', '', clean_name)
    return f"char_{index}_{clean_name}"

def parse_gender(gender_str: str) -> Gender:
    """Парсинг пола из строки"""
    gender_str = gender_str.lower().strip()
    if gender_str in ['male', 'мужской', 'м', 'man']:
        return Gender.MALE
    elif gender_str in ['female', 'женский', 'ж', 'woman']:
        return Gender.FEMALE
    else:
        return Gender.UNKNOWN

def parse_role(role_str: str) -> RoleInText:
    """Парсинг роли из строки"""
    role_str = role_str.lower().strip()
    if role_str in ['main', 'главный', 'основной']:
        return RoleInText.MAIN
    elif role_str in ['secondary', 'второстепенный', 'вторичный']:
        return RoleInText.SECONDARY
    elif role_str in ['collective', 'коллективный', 'групповой']:
        return RoleInText.COLLECTIVE
    else:
        return RoleInText.EPISODIC
