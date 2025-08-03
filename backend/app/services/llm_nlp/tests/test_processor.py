"""
Тесты для основного процессора Perfect100NLPProcessor
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from ..core.processor import Perfect100NLPProcessor
from ..core.models import QualityMetrics, Perfect100NLPResult, Character
from ..core.exceptions import QualityThresholdError, ValidationError


class TestPerfect100NLPProcessor:
    """Тесты для основного процессора"""
    
    @pytest.fixture
    def processor(self):
        """Фикстура процессора"""
        return Perfect100NLPProcessor()
    
    @pytest.fixture
    def mock_llm_service(self):
        """Мок LLM сервиса"""
        mock = AsyncMock()
        mock.generate_completion.return_value = "Тестовый ответ LLM"
        return mock
    
    def test_processor_initialization(self, processor):
        """Тест инициализации процессора"""
        assert processor is not None
        assert hasattr(processor, 'quality_thresholds')
        assert processor.quality_thresholds['character'] == 1.0
        assert processor.quality_thresholds['speech_attribution'] == 1.0
    
    @pytest.mark.asyncio
    async def test_process_text_simple(self, processor, mock_llm_service):
        """Тест обработки простого текста"""
        
        # Мокаем зависимости
        with patch.object(processor, 'llm_service', mock_llm_service):
            with patch.object(processor, '_validate_final_result') as mock_validate:
                mock_validate.return_value = True
                
                # Мокаем результат обработки слоев
                mock_result = Perfect100NLPResult(
                    characters=[Character(name="Тест", confidence=1.0)],
                    speech_attributions=[],
                    quality_metrics=QualityMetrics(
                        character_accuracy=1.0,
                        speech_attribution_accuracy=1.0,
                        structural_accuracy=0.95,
                        semantic_accuracy=0.96,
                        contextual_accuracy=0.94,
                        relational_accuracy=0.97,
                        overall_score=0.97
                    ),
                    processing_time=1.0,
                    llm_requests_used=15
                )
                
                with patch.object(processor, '_process_all_layers', return_value=mock_result):
                    result = await processor.process_text("Тестовый текст для обработки")
                    
                    assert result is not None
                    assert isinstance(result, Perfect100NLPResult)
                    assert len(result.characters) == 1
                    assert result.characters[0].name == "Тест"
    
    @pytest.mark.asyncio
    async def test_process_text_quality_failure(self, processor, mock_llm_service):
        """Тест обработки с неудачей по качеству"""
        
        with patch.object(processor, 'llm_service', mock_llm_service):
            # Мокаем результат с низким качеством
            mock_result = Perfect100NLPResult(
                characters=[],
                speech_attributions=[],
                quality_metrics=QualityMetrics(
                    character_accuracy=0.8,  # Меньше 100%
                    speech_attribution_accuracy=0.9,  # Меньше 100%
                    structural_accuracy=0.95,
                    semantic_accuracy=0.96,
                    contextual_accuracy=0.94,
                    relational_accuracy=0.97,
                    overall_score=0.87
                ),
                processing_time=1.0,
                llm_requests_used=15
            )
            
            with patch.object(processor, '_process_all_layers', return_value=mock_result):
                with pytest.raises(QualityThresholdError):
                    await processor.process_text("Тестовый текст")
    
    def test_validate_input_text_empty(self, processor):
        """Тест валидации пустого текста"""
        
        with pytest.raises(ValidationError, match="Текст не может быть пустым"):
            processor._validate_input_text("")
        
        with pytest.raises(ValidationError, match="Текст не может быть пустым"):
            processor._validate_input_text("   ")
    
    def test_validate_input_text_too_short(self, processor):
        """Тест валидации слишком короткого текста"""
        
        with pytest.raises(ValidationError, match="Текст слишком короткий"):
            processor._validate_input_text("Короткий")
    
    def test_validate_input_text_too_long(self, processor):
        """Тест валидации слишком длинного текста"""
        
        long_text = "Очень длинный текст " * 10000  # Более 100000 символов
        
        with pytest.raises(ValidationError, match="Текст слишком длинный"):
            processor._validate_input_text(long_text)
    
    def test_validate_input_text_valid(self, processor):
        """Тест валидации корректного текста"""
        
        valid_text = "Это корректный текст для обработки NLP модулем."
        
        # Не должно вызывать исключений
        processor._validate_input_text(valid_text)
    
    def test_validate_final_result_success(self, processor):
        """Тест успешной валидации финального результата"""
        
        result = Perfect100NLPResult(
            characters=[Character(name="Тест", confidence=1.0)],
            speech_attributions=[],
            quality_metrics=QualityMetrics(
                character_accuracy=1.0,
                speech_attribution_accuracy=1.0,
                structural_accuracy=0.95,
                semantic_accuracy=0.96,
                contextual_accuracy=0.94,
                relational_accuracy=0.97,
                overall_score=0.97
            ),
            processing_time=1.0,
            llm_requests_used=15
        )
        
        # Должно вернуть True
        assert processor._validate_final_result(result) == True
    
    def test_validate_final_result_character_failure(self, processor):
        """Тест неудачной валидации по персонажам"""
        
        result = Perfect100NLPResult(
            characters=[],
            speech_attributions=[],
            quality_metrics=QualityMetrics(
                character_accuracy=0.8,  # Меньше 100%
                speech_attribution_accuracy=1.0,
                structural_accuracy=0.95,
                semantic_accuracy=0.96,
                contextual_accuracy=0.94,
                relational_accuracy=0.97,
                overall_score=0.87
            ),
            processing_time=1.0,
            llm_requests_used=15
        )
        
        with pytest.raises(QualityThresholdError):
            processor._validate_final_result(result)
    
    def test_validate_final_result_speech_failure(self, processor):
        """Тест неудачной валидации по атрибуции речи"""
        
        result = Perfect100NLPResult(
            characters=[Character(name="Тест", confidence=1.0)],
            speech_attributions=[],
            quality_metrics=QualityMetrics(
                character_accuracy=1.0,
                speech_attribution_accuracy=0.9,  # Меньше 100%
                structural_accuracy=0.95,
                semantic_accuracy=0.96,
                contextual_accuracy=0.94,
                relational_accuracy=0.97,
                overall_score=0.94
            ),
            processing_time=1.0,
            llm_requests_used=15
        )
        
        with pytest.raises(QualityThresholdError):
            processor._validate_final_result(result)
    
    @pytest.mark.asyncio
    async def test_generate_request_id(self, processor):
        """Тест генерации ID запроса"""
        
        text = "Тестовый текст"
        request_id = processor._generate_request_id(text)
        
        assert request_id is not None
        assert isinstance(request_id, str)
        assert len(request_id) > 0
        
        # Проверяем, что для одного текста генерируется одинаковый ID
        request_id2 = processor._generate_request_id(text)
        assert request_id == request_id2
        
        # Проверяем, что для разных текстов генерируются разные ID
        request_id3 = processor._generate_request_id("Другой текст")
        assert request_id != request_id3
    
    def test_calculate_expected_requests(self, processor):
        """Тест расчета ожидаемого количества запросов"""
        
        # Простой текст
        simple_text = "Короткий текст с одним персонажем."
        expected_simple = processor._calculate_expected_requests(simple_text)
        assert 13 <= expected_simple <= 15
        
        # Сложный текст
        complex_text = "Очень длинный и сложный текст " * 200
        expected_complex = processor._calculate_expected_requests(complex_text)
        assert 18 <= expected_complex <= 22
    
    @pytest.mark.asyncio
    async def test_error_handling(self, processor, mock_llm_service):
        """Тест обработки ошибок"""
        
        # Мокаем ошибку в LLM сервисе
        mock_llm_service.generate_completion.side_effect = Exception("LLM Error")
        
        with patch.object(processor, 'llm_service', mock_llm_service):
            with pytest.raises(Exception):
                await processor.process_text("Тестовый текст")
    
    def test_quality_thresholds_configuration(self, processor):
        """Тест конфигурации порогов качества"""
        
        # Проверяем критически важные пороги
        assert processor.quality_thresholds['character'] == 1.0
        assert processor.quality_thresholds['speech_attribution'] == 1.0
        
        # Проверяем другие пороги
        assert processor.quality_thresholds['structural'] >= 0.95
        assert processor.quality_thresholds['semantic'] >= 0.95
        assert processor.quality_thresholds['contextual'] >= 0.95
        assert processor.quality_thresholds['relational'] >= 0.95
        assert processor.quality_thresholds['overall'] >= 0.98


if __name__ == "__main__":
    pytest.main([__file__])
