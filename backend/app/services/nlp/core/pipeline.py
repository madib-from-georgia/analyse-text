"""
NLP v3 Pipeline - основной pipeline для обработки текста
"""

import time
import uuid
from typing import Dict, Any, Optional
from datetime import datetime

from .models import NLPv3Result, Character, SpeechAttribution, BehaviorAnalysis, EmotionAnalysis, StructuralAnalysis
from .logger import SimpleNLPLogger
from .file_manager import FileManager
from ..analyzers import SpeechAnalyzer, BehaviorAnalyzer, EmotionAnalyzer, StructureAnalyzer
from ..extractors import CharacterExtractor


class NLPv3Pipeline:
    """
    Основной pipeline для NLP v3 обработки текста
    
    Интегрирует все анализаторы в единый процесс обработки:
    - SpeechAnalyzer: атрибуция речи персонажам
    - BehaviorAnalyzer: анализ поведения персонажей
    - EmotionAnalyzer: анализ эмоций персонажей
    - StructureAnalyzer: структурный анализ текста
    """
    
    def __init__(self, ai_router=None, logger: Optional[SimpleNLPLogger] = None, 
                 file_manager: Optional[FileManager] = None):
        """
        Инициализация pipeline
        
        Args:
            ai_router: Маршрутизатор AI запросов
            logger: Логгер для отслеживания процесса
            file_manager: Менеджер файлов для сохранения результатов
        """
        self.ai_router = ai_router
        self.logger = logger or SimpleNLPLogger()
        self.file_manager = file_manager or FileManager()
        
        # Инициализация экстрактора персонажей
        self.character_extractor = CharacterExtractor(
            ai_router=ai_router,
            logger=self.logger
        )
        
        # Инициализация всех анализаторов
        self.speech_analyzer = SpeechAnalyzer(
            ai_router=ai_router,
            logger=self.logger,
            file_manager=self.file_manager
        )
        
        self.behavior_analyzer = BehaviorAnalyzer(
            ai_router=ai_router,
            logger=self.logger,
            file_manager=self.file_manager
        )
        
        self.emotion_analyzer = EmotionAnalyzer(
            ai_router=ai_router,
            logger=self.logger,
            file_manager=self.file_manager
        )
        
        self.structure_analyzer = StructureAnalyzer(
            ai_router=ai_router,
            logger=self.logger,
            file_manager=self.file_manager
        )
        
        self.logger.info("NLPv3Pipeline инициализирован со всеми анализаторами")
    
    def get_capabilities(self) -> Dict[str, Any]:
        """
        Получение возможностей pipeline
        
        Returns:
            Словарь с описанием возможностей всех анализаторов
        """
        return {
            "pipeline_version": "3.0",
            "analyzers": {
                "speech": self.speech_analyzer.get_capabilities(),
                "behavior": self.behavior_analyzer.get_capabilities(),
                "emotion": self.emotion_analyzer.get_capabilities(),
                "structure": self.structure_analyzer.get_capabilities()
            },
            "supported_formats": ["txt", "play", "prose"],
            "output_format": "NLPv3Result"
        }
    
    async def process(self, text: str, session_id: Optional[str] = None) -> NLPv3Result:
        """
        Полная обработка текста всеми анализаторами
        
        Args:
            text: Текст для анализа
            session_id: ID сессии (генерируется автоматически, если не указан)
            
        Returns:
            NLPv3Result с результатами всех анализаторов
        """
        if not session_id:
            session_id = str(uuid.uuid4())
        
        start_time = time.time()
        self.logger.info(f"Начало обработки текста (session: {session_id})")
        
        # Создание результата
        result = NLPv3Result(session_id=session_id)
        
        try:
            # 0. Извлечение персонажей (базовый этап)
            self.logger.info("Извлечение персонажей...")
            characters, char_stats = await self.character_extractor.extract_characters(text)
            
            # Добавляем персонажей в результат
            result.characters = [
                Character(
                    id=char.id,
                    name=char.name,
                    description=char.description,
                    source=char.source
                ) for char in characters
            ]
            
            self.logger.info(f"Извлечено персонажей: {len(result.characters)}")
            
            # 1. Анализ речи (базовый анализ)
            self.logger.info("Запуск анализа речи...")
            speech_attributions, speech_stats = await self.speech_analyzer.analyze_speech(text, result.characters)
            
            # Создаем объект результата для совместимости
            class SpeechResult:
                def __init__(self, attributions, characters):
                    self.speech_attributions = attributions
                    self.characters = characters
            
            speech_result = SpeechResult(speech_attributions, result.characters)
            
            # Извлечение персонажей из результата анализа речи
            if hasattr(speech_result, 'characters') and speech_result.characters:
                result.characters = [
                    Character(
                        id=char.id,
                        name=char.name,
                        description=char.description,
                        source=char.source
                    ) for char in speech_result.characters
                ]
            
            # Извлечение атрибуций речи
            if hasattr(speech_result, 'speech_attributions') and speech_result.speech_attributions:
                result.speech_attributions = [
                    SpeechAttribution(
                        character_id=attr.character_id,
                        text=attr.text,
                        confidence=attr.confidence,
                        context=attr.context,
                        character_name=attr.character_name,
                        position=attr.position,
                        metadata=attr.metadata
                    ) for attr in speech_result.speech_attributions
                ]
            
            self.logger.info(f"Анализ речи завершен: {len(result.characters)} персонажей, {len(result.speech_attributions)} атрибуций")
            
            # 2. Анализ поведения
            self.logger.info("Запуск анализа поведения...")
            behavior_analyses, behavior_stats = await self.behavior_analyzer.analyze(text, result.characters)
            
            # Конвертируем в модели core
            result.behavior_analyses = [
                BehaviorAnalysis(
                    character_id=analysis.character_id,
                    behaviors=[analysis.action],  # Преобразуем action в список behaviors
                    context=analysis.context,
                    confidence=analysis.confidence
                ) for analysis in behavior_analyses
            ]
            
            self.logger.info(f"Анализ поведения завершен: {len(result.behavior_analyses)} анализов")
            
            # 3. Анализ эмоций
            self.logger.info("Запуск анализа эмоций...")
            emotion_analyses, emotion_stats = await self.emotion_analyzer.analyze(text, result.characters)
            
            # Конвертируем в модели core
            result.emotion_analyses = [
                EmotionAnalysis(
                    character_id=analysis.character_id,
                    emotions=analysis.emotions if hasattr(analysis, 'emotions') else [analysis.emotion],
                    intensity=analysis.intensity if hasattr(analysis, 'intensity') else 0.5,
                    context=analysis.context,
                    confidence=analysis.confidence
                ) for analysis in emotion_analyses
            ]
            
            self.logger.info(f"Анализ эмоций завершен: {len(result.emotion_analyses)} анализов")
            
            # 4. Структурный анализ
            self.logger.info("Запуск структурного анализа...")
            structure_analysis, structure_stats = await self.structure_analyzer.analyze(text, result.characters)
            
            # Структурный анализ возвращает один объект, а не список
            if structure_analysis:
                result.structural_analysis = StructuralAnalysis(
                    acts=structure_analysis.acts if hasattr(structure_analysis, 'acts') else [],
                    scenes=structure_analysis.scenes if hasattr(structure_analysis, 'scenes') else [],
                    themes=structure_analysis.themes if hasattr(structure_analysis, 'themes') else [],
                    confidence=structure_analysis.confidence if hasattr(structure_analysis, 'confidence') else 0.5
                )
            
            self.logger.info("Структурный анализ завершен")
            
            # Завершение обработки
            end_time = time.time()
            result.processing_time = end_time - start_time
            result.created_at = datetime.now()
            
            self.logger.info(f"Обработка завершена за {result.processing_time:.2f} секунд")
            self.logger.info(f"Итоговая статистика: {result.get_statistics()}")
            
            # Сохранение результата
            if self.file_manager:
                await self.file_manager.save_result(session_id, result.to_dict())
            
            return result
            
        except Exception as e:
            self.logger.error(f"Ошибка при обработке текста: {str(e)}")
            # Возвращаем частичный результат с информацией об ошибке
            result.processing_time = time.time() - start_time
            result.created_at = datetime.now()
            return result
    
    def get_analyzer_status(self) -> Dict[str, bool]:
        """
        Получение статуса всех анализаторов
        
        Returns:
            Словарь со статусом каждого анализатора
        """
        return {
            "speech_analyzer": self.speech_analyzer is not None,
            "behavior_analyzer": self.behavior_analyzer is not None,
            "emotion_analyzer": self.emotion_analyzer is not None,
            "structure_analyzer": self.structure_analyzer is not None
        }
    
    def get_pipeline_info(self) -> Dict[str, Any]:
        """
        Получение информации о pipeline
        
        Returns:
            Словарь с информацией о pipeline
        """
        return {
            "version": "3.0",
            "analyzers_count": 4,
            "analyzer_status": self.get_analyzer_status(),
            "capabilities": self.get_capabilities(),
            "created_at": datetime.now().isoformat()
        }
