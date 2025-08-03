"""
Главный класс для комплексного анализа персонажей
"""

import asyncio
import logging
import time
from typing import List, Optional, Dict, Any
from .models import EnhancedAnalysisResult, AnalysisType, EnhancedCharacter
from .extractors import (
    CharacterExtractor,
    SpeechAttributor,
    BehaviorAnalyzer, 
    EmotionAnalyzer,
    InteractionAnalyzer
)

from ..llm_nlp.monitoring.log_formatter import (
    start_analysis_block,
    end_analysis_block,
    log_step,
    log_error,
    log_warning,
    log_success,
    log_info
)
logger = logging.getLogger(__name__)

class EnhancedCharacterExtractor:
    """Главный класс для комплексного анализа персонажей"""
    
    def __init__(self, ai_router):
        self.ai_router = ai_router
        
        # Инициализируем все анализаторы
        self.character_extractor = CharacterExtractor(ai_router)
        self.speech_attributor = SpeechAttributor(ai_router)
        self.behavior_analyzer = BehaviorAnalyzer(ai_router)
        self.emotion_analyzer = EmotionAnalyzer(ai_router)
        self.interaction_analyzer = InteractionAnalyzer(ai_router)
        
        log_info(logger, "🎭 EnhancedCharacterExtractor инициализирован")
    
    async def full_analysis(self, text: str, 
                          analysis_types: Optional[List[str]] = None) -> EnhancedAnalysisResult:
        """Полный анализ персонажей с выбранными типами анализа"""
        
        start_time = time.time()
        
        if analysis_types is None:
            analysis_types = [
                AnalysisType.CHARACTER_EXTRACTION,
                AnalysisType.SPEECH_ATTRIBUTION,
                AnalysisType.BEHAVIOR_ANALYSIS,
                AnalysisType.EMOTION_ANALYSIS,
                AnalysisType.INTERACTION_ANALYSIS
            ]
        
        start_analysis_block(logger, "Полный анализ персонажей")
        log_info(logger, f"🚀 Типы анализа: {analysis_types}")
        
        try:
            # Этап 1: Извлечение персонажей (обязательно)
            characters = await self.character_extractor.extract_characters(text)
            
            if not characters:
                log_warning(logger, "⚠️ Персонажи не найдены, анализ прерван")
                return EnhancedAnalysisResult(
                    characters=[],
                    processing_time=time.time() - start_time,
                    success=False,
                    analysis_types_completed=[],
                    error_message="Персонажи не найдены"
                )
            
            completed_types = [AnalysisType.CHARACTER_EXTRACTION]
            
            # Этап 2: Параллельное выполнение остальных анализов
            tasks = []
            
            if AnalysisType.SPEECH_ATTRIBUTION in analysis_types:
                tasks.append(self._run_speech_attribution(text, characters))
            
            if AnalysisType.BEHAVIOR_ANALYSIS in analysis_types:
                tasks.append(self._run_behavior_analysis(text, characters))
            
            if AnalysisType.EMOTION_ANALYSIS in analysis_types:
                tasks.append(self._run_emotion_analysis(text, characters))
            
            if AnalysisType.INTERACTION_ANALYSIS in analysis_types:
                tasks.append(self._run_interaction_analysis(text, characters))
            
            # Выполняем задачи параллельно
            if tasks:
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Обрабатываем результаты
                for i, result in enumerate(results):
                    if isinstance(result, Exception):
                        log_error(logger, f"❌ Ошибка в задаче {i}: {result}")
                    else:
                        analysis_type, data = result
                        completed_types.append(analysis_type)
                        self._assign_analysis_to_characters(characters, analysis_type, data)
            
            # Подсчитываем статистику
            total_speech = sum(len(char.speech_attributions) for char in characters)
            total_behaviors = sum(len(char.behaviors) for char in characters)
            total_emotions = sum(len(char.emotions) for char in characters)
            total_interactions = sum(len(char.interactions) for char in characters)
            
            processing_time = time.time() - start_time
            
            log_success(logger, f"✅ Анализ завершен за {processing_time:.2f}с")
            log_info(logger, f"📊 Найдено: {len(characters)} персонажей, {total_speech} реплик, "
                       f"{total_behaviors} поведений, {total_emotions} эмоций, {total_interactions} взаимодействий")
            end_analysis_block(logger, "Полный анализ персонажей")
            
            return EnhancedAnalysisResult(
                characters=characters,
                processing_time=processing_time,
                success=True,
                analysis_types_completed=completed_types,
                total_speech_attributions=total_speech,
                total_behaviors=total_behaviors,
                total_emotions=total_emotions,
                total_interactions=total_interactions
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            log_error(logger, f"❌ Критическая ошибка анализа: {e}")
            
            return EnhancedAnalysisResult(
                characters=[],
                processing_time=processing_time,
                success=False,
                analysis_types_completed=[],
                error_message=str(e)
            )
    
    # Методы для быстрого анализа
    async def extract_characters_only(self, text: str) -> EnhancedAnalysisResult:
        """Только извлечение персонажей"""
        return await self.full_analysis(text, [AnalysisType.CHARACTER_EXTRACTION])
    
    async def extract_with_speech(self, text: str) -> EnhancedAnalysisResult:
        """Персонажи + атрибуция речи"""
        return await self.full_analysis(text, [
            AnalysisType.CHARACTER_EXTRACTION,
            AnalysisType.SPEECH_ATTRIBUTION
        ])
    
    async def extract_with_behavior(self, text: str) -> EnhancedAnalysisResult:
        """Персонажи + поведенческий анализ"""
        return await self.full_analysis(text, [
            AnalysisType.CHARACTER_EXTRACTION,
            AnalysisType.BEHAVIOR_ANALYSIS
        ])
    
    async def extract_with_emotions(self, text: str) -> EnhancedAnalysisResult:
        """Персонажи + эмоциональный анализ"""
        return await self.full_analysis(text, [
            AnalysisType.CHARACTER_EXTRACTION,
            AnalysisType.EMOTION_ANALYSIS
        ])
    
    async def extract_with_interactions(self, text: str) -> EnhancedAnalysisResult:
        """Персонажи + анализ взаимодействий"""
        return await self.full_analysis(text, [
            AnalysisType.CHARACTER_EXTRACTION,
            AnalysisType.INTERACTION_ANALYSIS
        ])
    
    # Вспомогательные методы для выполнения анализов
    async def _run_speech_attribution(self, text: str, characters: List[EnhancedCharacter]) -> tuple:
        """Выполнение атрибуции речи"""
        try:
            attributions = await self.speech_attributor.attribute_speech(text, characters)
            return (AnalysisType.SPEECH_ATTRIBUTION, attributions)
        except Exception as e:
            log_error(logger, f"❌ Ошибка атрибуции речи: {e}")
            return (AnalysisType.SPEECH_ATTRIBUTION, [])
    
    async def _run_behavior_analysis(self, text: str, characters: List[EnhancedCharacter]) -> tuple:
        """Выполнение анализа поведения"""
        try:
            behaviors = await self.behavior_analyzer.analyze_behaviors(text, characters)
            return (AnalysisType.BEHAVIOR_ANALYSIS, behaviors)
        except Exception as e:
            log_error(logger, f"❌ Ошибка анализа поведения: {e}")
            return (AnalysisType.BEHAVIOR_ANALYSIS, [])
    
    async def _run_emotion_analysis(self, text: str, characters: List[EnhancedCharacter]) -> tuple:
        """Выполнение анализа эмоций"""
        try:
            emotions = await self.emotion_analyzer.analyze_emotions(text, characters)
            return (AnalysisType.EMOTION_ANALYSIS, emotions)
        except Exception as e:
            log_error(logger, f"❌ Ошибка анализа эмоций: {e}")
            return (AnalysisType.EMOTION_ANALYSIS, [])
    
    async def _run_interaction_analysis(self, text: str, characters: List[EnhancedCharacter]) -> tuple:
        """Выполнение анализа взаимодействий"""
        try:
            interactions = await self.interaction_analyzer.analyze_interactions(text, characters)
            return (AnalysisType.INTERACTION_ANALYSIS, interactions)
        except Exception as e:
            log_error(logger, f"❌ Ошибка анализа взаимодействий: {e}")
            return (AnalysisType.INTERACTION_ANALYSIS, [])
    
    def _assign_analysis_to_characters(self, characters: List[EnhancedCharacter], 
                                     analysis_type: str, data: List[Any]):
        """Присвоение результатов анализа персонажам"""
        
        if analysis_type == AnalysisType.SPEECH_ATTRIBUTION:
            # Группируем атрибуции по персонажам
            char_speeches = {}
            for attribution in data:
                char_id = attribution.character_id
                if char_id not in char_speeches:
                    char_speeches[char_id] = []
                char_speeches[char_id].append(attribution)
            
            # Присваиваем персонажам
            for char in characters:
                if char.character_id in char_speeches:
                    char.speech_attributions.extend(char_speeches[char.character_id])
        
        elif analysis_type == AnalysisType.BEHAVIOR_ANALYSIS:
            # Группируем поведения по персонажам
            char_behaviors = {}
            for behavior in data:
                char_id = behavior.character_id
                if char_id not in char_behaviors:
                    char_behaviors[char_id] = []
                char_behaviors[char_id].append(behavior)
            
            # Присваиваем персонажам
            for char in characters:
                if char.character_id in char_behaviors:
                    char.behaviors.extend(char_behaviors[char.character_id])
        
        elif analysis_type == AnalysisType.EMOTION_ANALYSIS:
            # Группируем эмоции по персонажам
            char_emotions = {}
            for emotion in data:
                char_id = emotion.character_id
                if char_id not in char_emotions:
                    char_emotions[char_id] = []
                char_emotions[char_id].append(emotion)
            
            # Присваиваем персонажам
            for char in characters:
                if char.character_id in char_emotions:
                    char.emotions.extend(char_emotions[char.character_id])
        
        elif analysis_type == AnalysisType.INTERACTION_ANALYSIS:
            # Группируем взаимодействия по персонажам
            char_interactions = {}
            for interaction in data:
                # Добавляем взаимодействие обоим персонажам
                for char_id in [interaction.character1_id, interaction.character2_id]:
                    if char_id not in char_interactions:
                        char_interactions[char_id] = []
                    char_interactions[char_id].append(interaction)
            
            # Присваиваем персонажам
            for char in characters:
                if char.character_id in char_interactions:
                    char.interactions.extend(char_interactions[char.character_id])
