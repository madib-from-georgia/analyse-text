"""
Тесты интеграции SpeechAnalyzer с NLP v3 Simple Adapter
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock

from .nlp_v3_simple_adapter import NLPv3SimpleAdapter, get_nlp_v3_simple_adapter


class TestNLPv3Integration:
    """Тесты интеграции SpeechAnalyzer с адаптером"""
    
    def setup_method(self):
        """Настройка перед каждым тестом"""
        self.adapter = NLPv3SimpleAdapter(enable_logging=False)
        
        # Тестовый текст пьесы
        self.play_text = """
ИВАН ПЕТРОВИЧ: Доброе утро, Мария Ивановна!

МАРИЯ ИВАНОВНА: И вам доброе утро, Иван Петрович. Как дела?

ИВАН ПЕТРОВИЧ: Спасибо, все хорошо. А у вас как?

МАРИЯ ИВАНОВНА: Тоже неплохо, благодарю.
        """.strip()
        
        # Тестовый текст прозы
        self.prose_text = """
        Иван шел по улице и думал о работе. Вдруг он встретил Марию.
        "Привет, Мария!" - сказал он.
        "Привет, Иван!" - ответила она.
        """.strip()
    
    @pytest.mark.asyncio
    async def test_adapter_initialization(self):
        """Тест инициализации адаптера с SpeechAnalyzer"""
        assert hasattr(self.adapter, 'speech_analyzer')
        assert self.adapter.speech_analyzer is not None
        assert hasattr(self.adapter, 'character_extractor')
        assert self.adapter.character_extractor is not None
    
    @pytest.mark.asyncio
    async def test_process_play_with_speech_analysis(self):
        """Тест обработки пьесы с анализом речи"""
        result = await self.adapter.process_text(self.play_text)
        
        # Проверяем, что персонажи извлечены
        assert len(result.characters) > 0
        character_names = [c.name for c in result.characters]
        assert "ИВАН ПЕТРОВИЧ" in character_names
        assert "МАРИЯ ИВАНОВНА" in character_names
        
        # Проверяем, что речь атрибутирована
        assert len(result.speech_attribution) > 0
        
        # Проверяем атрибуции речи
        speech_chars = [attr.character_name for attr in result.speech_attribution]
        assert "ИВАН ПЕТРОВИЧ" in speech_chars
        assert "МАРИЯ ИВАНОВНА" in speech_chars
        
        # Проверяем тексты речи
        speech_texts = [attr.text for attr in result.speech_attribution]
        assert any("Доброе утро" in text for text in speech_texts)
        assert any("дела" in text for text in speech_texts)
        
        # Проверяем метрики качества
        assert result.quality_metrics.character_extraction_accuracy > 0
        assert result.quality_metrics.speech_attribution_accuracy >= 0
        assert result.quality_metrics.processing_time >= 0
    
    @pytest.mark.asyncio
    async def test_process_prose_fallback(self):
        """Тест обработки прозы (fallback)"""
        result = await self.adapter.process_text(self.prose_text)
        
        # Для прозы должен возвращаться пустой результат
        assert len(result.characters) == 0
        assert len(result.speech_attribution) == 0
        assert result.quality_metrics.character_extraction_accuracy == 0.0
        assert result.quality_metrics.speech_attribution_accuracy == 0.0
    
    @pytest.mark.asyncio
    async def test_speech_attribution_confidence(self):
        """Тест уровня уверенности в атрибуции речи"""
        result = await self.adapter.process_text(self.play_text)
        
        # Проверяем, что все атрибуции имеют уверенность
        for attr in result.speech_attribution:
            assert 0.0 <= attr.confidence <= 1.0
            assert attr.character_name is not None
            assert attr.text is not None
            assert attr.position >= 0
    
    @pytest.mark.asyncio
    async def test_speech_types_classification(self):
        """Тест классификации типов речи"""
        result = await self.adapter.process_text(self.play_text)
        
        # Проверяем, что типы речи определены
        speech_types = [attr.speech_type for attr in result.speech_attribution]
        
        # В пьесе должны быть диалоги
        from .nlp_v3_simple_adapter import SpeechType
        assert SpeechType.DIALOGUE in speech_types
    
    @pytest.mark.asyncio
    async def test_capabilities_include_speech_attribution(self):
        """Тест, что capabilities включают speech attribution"""
        capabilities = self.adapter.get_capabilities()
        
        assert "nlp_v3" in capabilities
        assert "features" in capabilities["nlp_v3"]
        
        features = capabilities["nlp_v3"]["features"]
        assert "rule_based_speech_attribution" in features
        assert "speech_attribution" in capabilities["nlp_v3"]
    
    @pytest.mark.asyncio
    async def test_error_handling(self):
        """Тест обработки ошибок"""
        # Тест с пустым текстом
        result = await self.adapter.process_text("")
        assert result is not None
        assert len(result.characters) == 0
        assert len(result.speech_attribution) == 0
        
        # Тест с None
        result = await self.adapter.process_text(None)
        assert result is not None
    
    @pytest.mark.asyncio
    async def test_logging_integration(self):
        """Тест интеграции с логированием"""
        adapter_with_logging = NLPv3SimpleAdapter(enable_logging=True)
        
        result = await adapter_with_logging.process_text(self.play_text)
        
        # Проверяем, что результат получен
        assert result is not None
        assert len(result.characters) > 0
        assert len(result.speech_attribution) > 0
    
    def test_global_adapter_instance(self):
        """Тест глобального экземпляра адаптера"""
        adapter1 = get_nlp_v3_simple_adapter()
        adapter2 = get_nlp_v3_simple_adapter()
        
        # Должен возвращаться один и тот же экземпляр
        assert adapter1 is adapter2
        assert hasattr(adapter1, 'speech_analyzer')
    
    @pytest.mark.asyncio
    async def test_speech_attribution_deduplication(self):
        """Тест дедупликации атрибуций речи"""
        # Текст с потенциальными дубликатами
        duplicate_text = """
ИВАН: Привет!
ИВАН: Привет, как дела?
МАРИЯ: Хорошо, спасибо.
        """.strip()
        
        result = await self.adapter.process_text(duplicate_text)
        
        # Проверяем, что дубликаты отфильтрованы
        speech_texts = [attr.text for attr in result.speech_attribution]
        unique_texts = set(speech_texts)
        
        # Количество уникальных текстов должно соответствовать количеству атрибуций
        assert len(speech_texts) == len(unique_texts)
    
    @pytest.mark.asyncio
    async def test_speech_marker_filtering(self):
        """Тест фильтрации речевых маркеров"""
        text_with_markers = """
ИВАН: Доброе утро!
сказал Иван громко.
МАРИЯ: И вам доброе утро!
ответила Мария тихо.
        """.strip()
        
        result = await self.adapter.process_text(text_with_markers)
        
        # Проверяем, что речевые маркеры не попали в атрибуции
        speech_texts = [attr.text.lower() for attr in result.speech_attribution]
        
        # Не должно быть текстов с маркерами
        assert not any("сказал" in text for text in speech_texts)
        assert not any("ответила" in text for text in speech_texts)
        
        # Должны быть только реальные реплики
        assert any("доброе утро" in text for text in speech_texts)


if __name__ == "__main__":
    # Запуск тестов
    pytest.main([__file__, "-v"])
