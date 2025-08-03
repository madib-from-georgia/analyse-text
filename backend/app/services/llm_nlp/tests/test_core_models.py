"""
Тесты для основных моделей данных
"""

import pytest
from datetime import datetime
from ..core.models import (
    Character, SpeechAttribution, QualityMetrics, 
    Perfect100NLPResult, TextComplexity, OptimizedPipeline
)


class TestCharacter:
    """Тесты для модели Character"""
    
    def test_character_creation(self):
        """Тест создания персонажа"""
        character = Character(
            name="Иван Петров",
            gender="male",
            role="protagonist",
            confidence=0.95
        )
        
        assert character.name == "Иван Петров"
        assert character.gender == "male"
        assert character.role == "protagonist"
        assert character.confidence == 0.95
        assert character.aliases == []
        assert character.description == ""
    
    def test_character_with_aliases(self):
        """Тест персонажа с псевдонимами"""
        character = Character(
            name="Анна Смирнова",
            gender="female",
            aliases=["Аня", "Анечка"],
            confidence=0.98
        )
        
        assert "Аня" in character.aliases
        assert "Анечка" in character.aliases
        assert len(character.aliases) == 2


class TestSpeechAttribution:
    """Тесты для модели SpeechAttribution"""
    
    def test_speech_attribution_creation(self):
        """Тест создания атрибуции речи"""
        character = Character(name="Тестовый персонаж", confidence=1.0)
        
        attribution = SpeechAttribution(
            character=character,
            text="Привет, как дела?",
            start_position=10,
            end_position=30,
            confidence=1.0,
            attribution_method="llm_analysis"
        )
        
        assert attribution.character.name == "Тестовый персонаж"
        assert attribution.text == "Привет, как дела?"
        assert attribution.start_position == 10
        assert attribution.end_position == 30
        assert attribution.confidence == 1.0
        assert attribution.attribution_method == "llm_analysis"
    
    def test_speech_attribution_validation(self):
        """Тест валидации атрибуции речи"""
        character = Character(name="Тест", confidence=1.0)
        
        # Тест с некорректными позициями
        with pytest.raises(ValueError):
            SpeechAttribution(
                character=character,
                text="Тест",
                start_position=30,  # Больше end_position
                end_position=10,
                confidence=1.0
            )


class TestQualityMetrics:
    """Тесты для модели QualityMetrics"""
    
    def test_quality_metrics_creation(self):
        """Тест создания метрик качества"""
        metrics = QualityMetrics(
            character_accuracy=1.0,
            speech_attribution_accuracy=1.0,
            structural_accuracy=0.95,
            semantic_accuracy=0.96,
            contextual_accuracy=0.94,
            relational_accuracy=0.97,
            overall_score=0.97
        )
        
        assert metrics.character_accuracy == 1.0
        assert metrics.speech_attribution_accuracy == 1.0
        assert metrics.overall_score == 0.97
    
    def test_quality_metrics_validation(self):
        """Тест валидации метрик качества"""
        # Тест с некорректными значениями
        with pytest.raises(ValueError):
            QualityMetrics(
                character_accuracy=1.5,  # Больше 1.0
                speech_attribution_accuracy=1.0
            )
        
        with pytest.raises(ValueError):
            QualityMetrics(
                character_accuracy=-0.1,  # Меньше 0.0
                speech_attribution_accuracy=1.0
            )


class TestPerfect100NLPResult:
    """Тесты для модели Perfect100NLPResult"""
    
    def test_perfect_result_creation(self):
        """Тест создания идеального результата"""
        character = Character(name="Тест", confidence=1.0)
        attribution = SpeechAttribution(
            character=character,
            text="Тестовая речь",
            start_position=0,
            end_position=12,
            confidence=1.0
        )
        
        metrics = QualityMetrics(
            character_accuracy=1.0,
            speech_attribution_accuracy=1.0,
            structural_accuracy=0.95,
            semantic_accuracy=0.96,
            contextual_accuracy=0.94,
            relational_accuracy=0.97,
            overall_score=0.97
        )
        
        result = Perfect100NLPResult(
            characters=[character],
            speech_attributions=[attribution],
            quality_metrics=metrics,
            processing_time=1.5,
            llm_requests_used=15
        )
        
        assert len(result.characters) == 1
        assert len(result.speech_attributions) == 1
        assert result.processing_time == 1.5
        assert result.llm_requests_used == 15
        assert isinstance(result.timestamp, datetime)
    
    def test_perfect_result_validation(self):
        """Тест валидации идеального результата"""
        metrics = QualityMetrics(
            character_accuracy=0.8,  # Меньше 100%
            speech_attribution_accuracy=1.0
        )
        
        # Должно пройти валидацию, так как проверка происходит в процессоре
        result = Perfect100NLPResult(
            characters=[],
            speech_attributions=[],
            quality_metrics=metrics,
            processing_time=1.0,
            llm_requests_used=10
        )
        
        assert result.quality_metrics.character_accuracy == 0.8


class TestTextComplexity:
    """Тесты для модели TextComplexity"""
    
    def test_text_complexity_simple(self):
        """Тест простого текста"""
        complexity = TextComplexity(
            word_count=500,
            estimated_characters=3,
            dialogue_density=0.1,
            structural_complexity=0.05,
            is_simple=True,
            is_medium=False,
            is_complex=False
        )
        
        assert complexity.is_simple
        assert not complexity.is_medium
        assert not complexity.is_complex
        assert complexity.word_count == 500
    
    def test_text_complexity_complex(self):
        """Тест сложного текста"""
        complexity = TextComplexity(
            word_count=8000,
            estimated_characters=25,
            dialogue_density=0.4,
            structural_complexity=0.3,
            is_simple=False,
            is_medium=False,
            is_complex=True
        )
        
        assert complexity.is_complex
        assert not complexity.is_simple
        assert not complexity.is_medium


class TestOptimizedPipeline:
    """Тесты для модели OptimizedPipeline"""
    
    def test_optimized_pipeline_creation(self):
        """Тест создания оптимизированного пайплайна"""
        pipeline = OptimizedPipeline(
            structural_requests=2,
            semantic_requests=2,
            character_requests=5,
            contextual_requests=2,
            relational_requests=2,
            integration_requests=2
        )
        
        assert pipeline.structural_requests == 2
        assert pipeline.character_requests == 5
        assert pipeline.total_requests == 15
    
    def test_pipeline_total_calculation(self):
        """Тест расчета общего количества запросов"""
        pipeline = OptimizedPipeline(
            structural_requests=3,
            semantic_requests=3,
            character_requests=6,
            contextual_requests=3,
            relational_requests=3,
            integration_requests=3
        )
        
        expected_total = 3 + 3 + 6 + 3 + 3 + 3
        assert pipeline.total_requests == expected_total


if __name__ == "__main__":
    pytest.main([__file__])
