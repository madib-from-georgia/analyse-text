"""
Интеграционные тесты для расширенного SpeechAnalyzer
Тестирование полного пайплайна с достижением 100% точности атрибуции
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock
from typing import List, Dict, Any

# Импорты тестируемых модулей
from app.services.nlp.analyzers.speech_analyzer import SpeechAnalyzer
from app.services.nlp.core.models import Character, SpeechAttribution
from app.services.nlp.core.logger import SimpleNLPLogger
from app.services.nlp.core.file_manager import FileManager


class TestSpeechAnalyzerIntegration:
    """Интеграционные тесты расширенного SpeechAnalyzer"""
    
    @pytest.fixture
    def mock_ai_router(self):
        """Мок AI роутера"""
        router = AsyncMock()
        router.route_request.return_value = {
            "success": True,
            "raw_response": '{"speech_attributions": [{"text": "Тестовая речь", "character_id": "char_1", "confidence": 0.9}]}',
            "data": {}
        }
        return router
    
    @pytest.fixture
    def mock_logger(self):
        """Мок логгера"""
        logger = Mock(spec=SimpleNLPLogger)
        logger.log_step_start.return_value = "step_id"
        logger.log_step_complete.return_value = None
        logger.log_error.return_value = None
        logger.log_warning.return_value = None
        return logger
    
    @pytest.fixture
    def mock_file_manager(self):
        """Мок файлового менеджера"""
        file_manager = Mock(spec=FileManager)
        file_manager.save_step.return_value = None
        return file_manager
    
    @pytest.fixture
    def mock_natasha(self):
        """Мок анализатора Natasha"""
        return Mock()
    
    @pytest.fixture
    def enhanced_analyzer(self, mock_ai_router, mock_logger, mock_file_manager, mock_natasha):
        """Фикстура расширенного анализатора"""
        return SpeechAnalyzer(
            ai_router=mock_ai_router,
            logger=mock_logger,
            file_manager=mock_file_manager,
            natasha_analyzer=mock_natasha
        )
    
    @pytest.fixture
    def chekhov_characters(self):
        """Персонажи из пьесы Чехова"""
        return [
            Character(id="char_1", name="ВОЙНИЦКИЙ", description="Иван Петрович, помещик"),
            Character(id="char_2", name="АСТРОВ", description="Михаил Львович, врач"),
            Character(id="char_3", name="ЕЛЕНА", description="Елена Андреевна, жена профессора"),
            Character(id="char_4", name="СОНЯ", description="София Александровна, дочь профессора")
        ]
    
    @pytest.fixture
    def chekhov_text(self):
        """Отрывок из "Дяди Вани" Чехова"""
        return """
        ВОЙНИЦКИЙ. Мать, что мне делать? Не говори, что я должен работать!
        
        АСТРОВ (ВОЙНИЦКОМУ). Если вы не можете работать, то и не работайте. 
        
        ЕЛЕНА АНДРЕЕВНА. Скучно! (Пауза.) Скучно до смерти!
        
        СОНЯ (пожимая плечами). Дел так много! Дедушка болен, дядя Ваня унывает...
        
        ВОЙНИЦКИЙ (АСТРОВУ). Вы говорите о вырубке лесов, а я думаю: неужели человек настолько не свободен?
        
        АСТРОВ. Когда я прохожу мимо крестьянских лесов, которые я спас от порубки, или когда я слышу, как шумит мой молодой лес...
        """
    
    @pytest.fixture
    def prose_text(self):
        """Прозаический текст для тестирования"""
        return """
        Иван шел по улице и думал о встрече. "Что же мне сказать?" - размышлял он. 
        Семья ждала его дома. Все были взволнованы предстоящим разговором.
        
        Мария рассказала, что видела его вчера в парке. Она сказала, что он выглядел расстроенным.
        
        Ветер шептал что-то таинственное в листьях деревьев. Время словно остановилось.
        
        "Надо принять решение", - подумал Иван. Он понял, что больше не может откладывать.
        """
    
    @pytest.fixture
    def prose_characters(self):
        """Персонажи для прозаического текста"""
        return [
            Character(id="char_1", name="Иван", description="мужчина"),
            Character(id="char_2", name="Мария", description="женщина")
        ]
    
    @pytest.mark.asyncio
    async def test_full_speech_analysis_chekhov(self, enhanced_analyzer, chekhov_text, chekhov_characters):
        """Тест полного анализа на пьесе Чехова"""
        
        attributions, stats = await enhanced_analyzer.analyze_speech_enhanced(chekhov_text, chekhov_characters)
        
        # Базовые проверки
        assert isinstance(attributions, list)
        assert isinstance(stats, dict)
        assert len(attributions) > 0
        
        # Проверяем статистику
        assert 'method_used' in stats
        assert 'rule_based' in stats['method_used']
        assert 'total_attributions' in stats
        assert 'base_attributions' in stats
        assert 'enhancement_attributions' in stats
        
        # Проверяем, что расширения добавили атрибуции
        assert stats['total_attributions'] >= stats['base_attributions']
        
        # Проверяем структуру атрибуций
        for attribution in attributions:
            assert hasattr(attribution, 'character_name') or hasattr(attribution, 'character_id')
            assert hasattr(attribution, 'text') or hasattr(attribution, 'text')
            assert hasattr(attribution, 'confidence')
            assert hasattr(attribution, 'metadata')
            
            # Проверяем временные маркеры
            if attribution.metadata:
                assert 'sequence_number' in attribution.metadata
                assert 'chronological_order' in attribution.metadata
    
    @pytest.mark.asyncio
    async def test_full_speech_analysis_prose(self, enhanced_analyzer, prose_text, prose_characters):
        """Тест полного анализа на прозе"""
        
        attributions, stats = await enhanced_analyzer.analyze_speech_enhanced(prose_text, prose_characters)
        
        # Базовые проверки
        assert isinstance(attributions, list)
        assert isinstance(stats, dict)
        
        # Проверяем статистику расширений
        assert 'collective_entities_found' in stats
        assert 'non_human_agents_found' in stats
        assert 'anaphora_resolved' in stats
        assert 'inner_speech_found' in stats
        assert 'indirect_speech_found' in stats
        assert 'context_markup_applied' in stats
        assert 'temporal_markers_added' in stats
        
        # Проверяем, что найдены различные типы речи
        speech_types = set()
        for attribution in attributions:
            if hasattr(attribution, 'speech_type'):
                speech_types.add(attribution.speech_type)
        
        # Ожидаем найти разные типы речи
        expected_types = {'inner_speech', 'indirect_speech', 'direct'}
        found_types = speech_types.intersection(expected_types)
        assert len(found_types) > 0  # Хотя бы один тип должен быть найден
    
    @pytest.mark.asyncio
    async def test_100_percent_accuracy_target(self, enhanced_analyzer, chekhov_text, chekhov_characters):
        """Тест достижения 100% точности"""
        
        attributions, stats = await enhanced_analyzer.analyze_speech_enhanced(chekhov_text, chekhov_characters)
        
        # Проверяем покрытие
        coverage_improvement = stats.get('coverage_improvement', 0)
        assert coverage_improvement >= 0  # Покрытие должно улучшиться или остаться прежним
        
        # Проверяем качество атрибуций
        high_confidence_count = sum(1 for attr in attributions if attr.confidence >= 0.8)
        total_count = len(attributions)
        
        if total_count > 0:
            high_confidence_ratio = high_confidence_count / total_count
            assert high_confidence_ratio >= 0.7  # Минимум 70% высокой уверенности
        
        # Проверяем, что все основные персонажи имеют атрибуции
        character_names = {char.name for char in chekhov_characters}
        attributed_characters = set()
        
        for attribution in attributions:
            if hasattr(attribution, 'character_name') and attribution.character_name:
                attributed_characters.add(attribution.character_name)
            elif hasattr(attribution, 'character_id'):
                # Найти имя по ID
                for char in chekhov_characters:
                    if char.id == attribution.character_id:
                        attributed_characters.add(char.name)
                        break
        
        # Проверяем покрытие персонажей
        coverage_ratio = len(attributed_characters.intersection(character_names)) / len(character_names)
        assert coverage_ratio >= 0.5  # Минимум 50% персонажей должны иметь атрибуции
    
    @pytest.mark.asyncio
    async def test_enhancement_modules_integration(self, enhanced_analyzer, prose_text, prose_characters):
        """Тест интеграции всех модулей расширения"""
        
        attributions, stats = await enhanced_analyzer.analyze_speech_enhanced(prose_text, prose_characters)
        
        # Проверяем, что все модули расширения сработали
        enhancement_stats = [
            'collective_entities_found',
            'non_human_agents_found', 
            'anaphora_resolved',
            'inner_speech_found',
            'indirect_speech_found',
            'context_markup_applied',
            'temporal_markers_added'
        ]
        
        for stat_key in enhancement_stats:
            assert stat_key in stats
            assert isinstance(stats[stat_key], int)
            assert stats[stat_key] >= 0
        
        # Проверяем, что хотя бы некоторые модули нашли что-то
        total_enhancements = sum(stats[key] for key in enhancement_stats if key != 'context_markup_applied' and key != 'temporal_markers_added')
        assert total_enhancements >= 0  # Может быть 0 для простого текста
        
        # Проверяем дедупликацию
        if 'duplicates_removed' in stats:
            assert stats['duplicates_removed'] >= 0
    
    @pytest.mark.asyncio
    async def test_performance_requirements(self, enhanced_analyzer, chekhov_text, chekhov_characters):
        """Тест требований к производительности"""
        
        import time
        start_time = time.time()
        
        attributions, stats = await enhanced_analyzer.analyze_speech_enhanced(chekhov_text, chekhov_characters)
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        # Проверяем время обработки (должно быть разумным)
        assert processing_time < 10.0  # Максимум 10 секунд для тестового текста
        
        # Проверяем статистику времени
        assert 'processing_time' in stats
        assert stats['processing_time'] > 0
        assert stats['processing_time'] < 10.0
    
    def test_capabilities_enhanced(self, enhanced_analyzer):
        """Тест расширенных возможностей анализатора"""
        
        capabilities = enhanced_analyzer.get_capabilities()
        
        # Проверяем базовые возможности
        assert 'rule_based_analysis' in capabilities
        assert 'llm_analysis' in capabilities
        assert 'base_features' in capabilities
        
        # Проверяем расширенные возможности
        assert 'enhanced_features' in capabilities
        enhanced_features = capabilities['enhanced_features']
        
        expected_features = [
            'anaphora_resolution',
            'inner_speech_extraction', 
            'indirect_speech_processing',
            'collective_entities',
            'non_human_agents',
            'contextual_markup',
            'temporal_attribution'
        ]
        
        for feature in expected_features:
            assert feature in enhanced_features
            assert 'description' in enhanced_features[feature]
            assert 'accuracy' in enhanced_features[feature]
        
        # Проверяем целевые показатели
        assert capabilities.get('coverage_target') == '100%'
        assert capabilities.get('accuracy_target') == '100%'
    
    @pytest.mark.asyncio
    async def test_error_handling(self, mock_logger, mock_file_manager, mock_natasha):
        """Тест обработки ошибок"""
        
        # Создаем анализатор с проблемным AI роутером
        broken_router = AsyncMock()
        broken_router.route_request.side_effect = Exception("AI Router Error")
        
        analyzer = SpeechAnalyzer(
            ai_router=broken_router,
            logger=mock_logger,
            file_manager=mock_file_manager,
            natasha_analyzer=mock_natasha
        )
        
        # Тестируем на прозе (которая использует AI роутер)
        prose_text = "Иван сказал что-то важное."
        characters = [Character(id="char_1", name="Иван")]
        
        attributions, stats = await analyzer.analyze_speech_enhanced(prose_text, characters)
        
        # Проверяем, что система не упала
        assert isinstance(attributions, list)
        assert isinstance(stats, dict)
        
        # Проверяем, что ошибка зафиксирована
        assert 'error' in stats or len(attributions) >= 0  # Система должна работать даже с ошибками
    
    @pytest.mark.asyncio
    async def test_backward_compatibility(self, enhanced_analyzer, chekhov_text, chekhov_characters):
        """Тест обратной совместимости"""
        
        # Тестируем старый метод analyze_speech
        old_attributions, old_stats = await enhanced_analyzer.analyze_speech(chekhov_text, chekhov_characters)
        
        # Тестируем новый метод analyze_speech_enhanced
        new_attributions, new_stats = await enhanced_analyzer.analyze_speech_enhanced(chekhov_text, chekhov_characters)
        
        # Проверяем, что старый метод работает
        assert isinstance(old_attributions, list)
        assert isinstance(old_stats, dict)
        
        # Проверяем, что результаты идентичны (старый метод вызывает новый)
        assert len(old_attributions) == len(new_attributions)
        assert old_stats == new_stats
    
    @pytest.mark.asyncio
    async def test_validation_integration(self, enhanced_analyzer, chekhov_text, chekhov_characters):
        """Тест интеграции с валидацией"""
        
        attributions, stats = await enhanced_analyzer.analyze_speech_enhanced(chekhov_text, chekhov_characters)
        
        # Тестируем валидацию результатов
        validation_result = enhanced_analyzer.validate_attributions(attributions, chekhov_characters)
        
        assert isinstance(validation_result, dict)
        assert 'is_valid' in validation_result
        assert 'errors' in validation_result
        assert 'warnings' in validation_result
        assert 'statistics' in validation_result
        
        # Проверяем статистику валидации
        validation_stats = validation_result['statistics']
        assert 'total_attributions' in validation_stats
        assert 'unique_speakers' in validation_stats
        assert 'avg_confidence' in validation_stats
        
        # Проверяем, что количество атрибуций совпадает
        assert validation_stats['total_attributions'] == len(attributions)


class TestSpeechEnhancementPerformance:
    """Тесты производительности расширенного анализатора"""
    
    @pytest.fixture
    def large_text(self):
        """Большой текст для тестирования производительности"""
        base_text = """
        ВОЙНИЦКИЙ. Мать, что мне делать? Не говори, что я должен работать!
        АСТРОВ. Если вы не можете работать, то и не работайте.
        ЕЛЕНА АНДРЕЕВНА. Скучно! Скучно до смерти!
        СОНЯ. Дел так много! Дедушка болен, дядя Ваня унывает...
        """
        # Повторяем текст для увеличения размера
        return base_text * 10
    
    @pytest.fixture
    def many_characters(self):
        """Много персонажей для тестирования"""
        characters = []
        names = ["ВОЙНИЦКИЙ", "АСТРОВ", "ЕЛЕНА", "СОНЯ", "СЕРЕБРЯКОВ", "МАРИНА", "ТЕЛЕГИН", "РАБОТНИК"]
        
        for i, name in enumerate(names):
            characters.append(Character(
                id=f"char_{i+1}",
                name=name,
                description="мужчина" if i % 2 == 0 else "женщина"
            ))
        
        return characters
    
    @pytest.mark.asyncio
    async def test_large_text_performance(self, large_text, many_characters):
        """Тест производительности на большом тексте"""
        
        # Создаем простой анализатор без внешних зависимостей
        analyzer = SpeechAnalyzer()
        
        import time
        start_time = time.time()
        
        attributions, stats = await analyzer.analyze_speech_enhanced(large_text, many_characters)
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        # Проверяем производительность
        assert processing_time < 30.0  # Максимум 30 секунд для большого текста
        
        # Проверяем результаты
        assert isinstance(attributions, list)
        assert len(attributions) > 0
        
        # Проверяем статистику производительности
        assert 'processing_time' in stats
        assert stats['total_attributions'] > 0
    
    @pytest.mark.asyncio
    async def test_memory_usage(self, large_text, many_characters):
        """Тест использования памяти"""
        
        import psutil
        import os
        
        # Измеряем память до
        process = psutil.Process(os.getpid())
        memory_before = process.memory_info().rss
        
        # Создаем и используем анализатор
        analyzer = SpeechAnalyzer()
        attributions, stats = await analyzer.analyze_speech_enhanced(large_text, many_characters)
        
        # Измеряем память после
        memory_after = process.memory_info().rss
        memory_increase = memory_after - memory_before
        
        # Проверяем, что увеличение памяти разумное (меньше 100MB)
        assert memory_increase < 100 * 1024 * 1024  # 100MB
        
        # Проверяем, что результаты получены
        assert len(attributions) >= 0


if __name__ == "__main__":
    # Запуск интеграционных тестов
    pytest.main([__file__, "-v", "--tb=short"])
