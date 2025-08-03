"""
Тесты интеграции NLP v3 Pipeline
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock

from app.services.nlp.core.pipeline import NLPv3Pipeline
from app.services.nlp.core.models import NLPv3Result, Character, SpeechAttribution
from app.services.nlp.core.logger import SimpleNLPLogger
from app.services.nlp.core.file_manager import FileManager


class TestNLPv3PipelineIntegration:
    """Тесты интеграции NLP v3 Pipeline"""
    
    @pytest.fixture
    def mock_ai_router(self):
        """Мок AI маршрутизатора"""
        router = Mock()
        router.route_request = AsyncMock(return_value={
            "analysis": "Тестовый анализ",
            "confidence": 0.9
        })
        return router
    
    @pytest.fixture
    def mock_logger(self):
        """Мок логгера"""
        logger = Mock(spec=SimpleNLPLogger)
        logger.info = Mock()
        logger.error = Mock()
        return logger
    
    @pytest.fixture
    def mock_file_manager(self):
        """Мок файл менеджера"""
        manager = Mock(spec=FileManager)
        manager.save_result = AsyncMock()
        return manager
    
    @pytest.fixture
    def pipeline(self, mock_ai_router, mock_logger, mock_file_manager):
        """Фикстура pipeline"""
        return NLPv3Pipeline(
            ai_router=mock_ai_router,
            logger=mock_logger,
            file_manager=mock_file_manager
        )
    
    def test_pipeline_creation(self, pipeline):
        """Тест создания pipeline"""
        assert pipeline is not None
        assert pipeline.speech_analyzer is not None
        assert pipeline.behavior_analyzer is not None
        assert pipeline.emotion_analyzer is not None
        assert pipeline.structure_analyzer is not None
    
    def test_get_capabilities(self, pipeline):
        """Тест получения возможностей pipeline"""
        capabilities = pipeline.get_capabilities()
        
        assert "pipeline_version" in capabilities
        assert capabilities["pipeline_version"] == "3.0"
        assert "analyzers" in capabilities
        assert "speech" in capabilities["analyzers"]
        assert "behavior" in capabilities["analyzers"]
        assert "emotion" in capabilities["analyzers"]
        assert "structure" in capabilities["analyzers"]
        assert "supported_formats" in capabilities
        assert "output_format" in capabilities
        assert capabilities["output_format"] == "NLPv3Result"
    
    def test_get_analyzer_status(self, pipeline):
        """Тест получения статуса анализаторов"""
        status = pipeline.get_analyzer_status()
        
        assert "speech_analyzer" in status
        assert "behavior_analyzer" in status
        assert "emotion_analyzer" in status
        assert "structure_analyzer" in status
        assert all(status.values())  # Все анализаторы должны быть активны
    
    def test_get_pipeline_info(self, pipeline):
        """Тест получения информации о pipeline"""
        info = pipeline.get_pipeline_info()
        
        assert "version" in info
        assert info["version"] == "3.0"
        assert "analyzers_count" in info
        assert info["analyzers_count"] == 4
        assert "analyzer_status" in info
        assert "capabilities" in info
        assert "created_at" in info
    
    @pytest.mark.asyncio
    async def test_process_simple_text(self, pipeline):
        """Тест полного процесса анализа с простым текстом"""
        # Тестовый текст из "Дяди Вани"
        test_text = "ВОЙНИЦКИЙ. Мать, что мне делать? Не говори, что я должен работать!"
        
        # Мокаем результаты анализаторов
        mock_character = Mock()
        mock_character.id = "char_1"
        mock_character.name = "ВОЙНИЦКИЙ"
        mock_character.description = "Главный персонаж"
        mock_character.source = "play_parser"
        
        mock_speech_attribution = Mock()
        mock_speech_attribution.character_id = "char_1"
        mock_speech_attribution.text = "Мать, что мне делать? Не говори, что я должен работать!"
        mock_speech_attribution.confidence = 0.95
        mock_speech_attribution.context = "Диалог с матерью"
        mock_speech_attribution.character_name = "ВОЙНИЦКИЙ"
        mock_speech_attribution.position = 0
        mock_speech_attribution.metadata = {"type": "dialogue"}
        
        mock_speech_result = Mock()
        mock_speech_result.characters = [mock_character]
        mock_speech_result.speech_attributions = [mock_speech_attribution]
        
        mock_behavior_analysis = Mock()
        mock_behavior_analysis.character_id = "char_1"
        mock_behavior_analysis.behaviors = ["questioning", "emotional"]
        mock_behavior_analysis.context = "Обращение к матери"
        mock_behavior_analysis.confidence = 0.8
        
        mock_behavior_result = Mock()
        mock_behavior_result.behavior_analyses = [mock_behavior_analysis]
        
        mock_emotion_analysis = Mock()
        mock_emotion_analysis.character_id = "char_1"
        mock_emotion_analysis.emotions = ["frustration", "confusion"]
        mock_emotion_analysis.intensity = 0.7
        mock_emotion_analysis.context = "Эмоциональное обращение"
        mock_emotion_analysis.confidence = 0.85
        
        mock_emotion_result = Mock()
        mock_emotion_result.emotion_analyses = [mock_emotion_analysis]
        
        mock_structural_analysis = Mock()
        mock_structural_analysis.acts = [{"number": 1, "title": "Акт I"}]
        mock_structural_analysis.scenes = [{"number": 1, "title": "Сцена 1"}]
        mock_structural_analysis.themes = ["family_conflict", "existential_crisis"]
        mock_structural_analysis.confidence = 0.9
        
        mock_structure_result = Mock()
        mock_structure_result.structural_analysis = mock_structural_analysis
        
        # Мокаем методы анализаторов
        pipeline.speech_analyzer.analyze = AsyncMock(return_value=mock_speech_result)
        pipeline.behavior_analyzer.analyze = AsyncMock(return_value=mock_behavior_result)
        pipeline.emotion_analyzer.analyze = AsyncMock(return_value=mock_emotion_result)
        pipeline.structure_analyzer.analyze = AsyncMock(return_value=mock_structure_result)
        
        # Выполняем анализ
        result = await pipeline.process(test_text)
        
        # Проверяем результат
        assert isinstance(result, NLPv3Result)
        assert result.session_id is not None
        assert len(result.characters) == 1
        assert result.characters[0].name == "ВОЙНИЦКИЙ"
        assert len(result.speech_attributions) == 1
        assert result.speech_attributions[0].character_id == "char_1"
        assert len(result.behavior_analyses) == 1
        assert result.behavior_analyses[0].character_id == "char_1"
        assert len(result.emotion_analyses) == 1
        assert result.emotion_analyses[0].character_id == "char_1"
        assert result.structural_analysis is not None
        assert result.processing_time > 0
        assert result.created_at is not None
        
        # Проверяем, что все анализаторы были вызваны
        pipeline.speech_analyzer.analyze.assert_called_once_with(test_text)
        pipeline.behavior_analyzer.analyze.assert_called_once_with(test_text)
        pipeline.emotion_analyzer.analyze.assert_called_once_with(test_text)
        pipeline.structure_analyzer.analyze.assert_called_once_with(test_text)
    
    @pytest.mark.asyncio
    async def test_process_with_custom_session_id(self, pipeline):
        """Тест процесса с пользовательским session_id"""
        test_text = "Тестовый текст"
        custom_session_id = "test_session_123"
        
        # Мокаем простые результаты
        for analyzer in [pipeline.speech_analyzer, pipeline.behavior_analyzer, 
                        pipeline.emotion_analyzer, pipeline.structure_analyzer]:
            analyzer.analyze = AsyncMock(return_value=Mock(
                characters=[], speech_attributions=[], behavior_analyses=[],
                emotion_analyses=[], structural_analysis=None
            ))
        
        result = await pipeline.process(test_text, session_id=custom_session_id)
        
        assert result.session_id == custom_session_id
    
    @pytest.mark.asyncio
    async def test_process_with_analyzer_error(self, pipeline):
        """Тест обработки ошибки в одном из анализаторов"""
        test_text = "Тестовый текст"
        
        # Мокаем ошибку в одном анализаторе
        pipeline.speech_analyzer.analyze = AsyncMock(side_effect=Exception("Ошибка анализа речи"))
        pipeline.behavior_analyzer.analyze = AsyncMock(return_value=Mock(behavior_analyses=[]))
        pipeline.emotion_analyzer.analyze = AsyncMock(return_value=Mock(emotion_analyses=[]))
        pipeline.structure_analyzer.analyze = AsyncMock(return_value=Mock(structural_analysis=None))
        
        # Процесс должен завершиться без исключения, возвращая частичный результат
        result = await pipeline.process(test_text)
        
        assert isinstance(result, NLPv3Result)
        assert result.session_id is not None
        assert result.processing_time > 0
    
    def test_pipeline_statistics(self, pipeline):
        """Тест получения статистики результата"""
        # Создаем тестовый результат
        result = NLPv3Result(session_id="test")
        result.characters = [Character(id="1", name="Test")]
        result.speech_attributions = [SpeechAttribution(character_id="1", text="Test")]
        result.processing_time = 1.5
        
        stats = result.get_statistics()
        
        assert stats["total_characters"] == 1
        assert stats["total_speech_attributions"] == 1
        assert stats["total_behavior_analyses"] == 0
        assert stats["total_emotion_analyses"] == 0
        assert stats["has_structural_analysis"] is False
        assert stats["processing_time"] == 1.5


if __name__ == "__main__":
    # Запуск тестов
    pytest.main([__file__, "-v"])
