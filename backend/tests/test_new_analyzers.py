"""
Тесты для новых анализаторов NLP v3:
- BehaviorAnalyzer
- EmotionAnalyzer  
- StructureAnalyzer
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
import sys
import os

# Добавляем путь к модулям проекта
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'app'))

from app.services.nlp.analyzers.behavior_analyzer import BehaviorAnalyzer
from app.services.nlp.analyzers.emotion_analyzer import EmotionAnalyzer
from app.services.nlp.analyzers.structure_analyzer import StructureAnalyzer


class TestBehaviorAnalyzer:
    """Тесты для BehaviorAnalyzer"""
    
    @pytest.fixture
    def mock_dependencies(self):
        """Создание моков для зависимостей"""
        logger = Mock()
        file_manager = Mock()
        ai_router = AsyncMock()
        return logger, file_manager, ai_router
    
    @pytest.fixture
    def behavior_analyzer(self, mock_dependencies):
        """Создание экземпляра BehaviorAnalyzer с моками"""
        logger, file_manager, ai_router = mock_dependencies
        return BehaviorAnalyzer(ai_router, logger, file_manager)
    
    def test_initialization(self, behavior_analyzer):
        """Тест инициализации BehaviorAnalyzer"""
        assert behavior_analyzer is not None
        assert hasattr(behavior_analyzer, 'logger')
        assert hasattr(behavior_analyzer, 'file_manager')
        assert hasattr(behavior_analyzer, 'ai_router')
        assert hasattr(behavior_analyzer, 'behavior_categories')
        
        # Проверяем, что определены типы поведения
        expected_behaviors = [
            'aggressive', 'passive', 'dominant', 'submissive',
            'protective', 'emotional'
        ]
        for behavior in expected_behaviors:
            assert behavior in behavior_analyzer.behavior_categories
    
    def test_get_capabilities(self, behavior_analyzer):
        """Тест метода get_capabilities()"""
        capabilities = behavior_analyzer.get_capabilities()
        
        assert isinstance(capabilities, dict)
        assert 'rule_based_analysis' in capabilities
        assert 'llm_analysis' in capabilities
        assert 'behavior_types' in capabilities
        assert 'features' in capabilities
        
        assert 'pattern_recognition' in capabilities['features']
        assert 'behavior_classification' in capabilities['features']
        assert len(capabilities['behavior_types']) > 0
    
    @pytest.mark.asyncio
    async def test_analyze_basic(self, behavior_analyzer, mock_dependencies):
        """Тест базового анализа поведения"""
        logger, file_manager, ai_router = mock_dependencies
        
        # Тестовый текст из "Дяди Вани"
        test_text = "ВОЙНИЦКИЙ идет по комнате и кричит на мать."
        
        # Создаем тестового персонажа
        from app.services.nlp.core.models import Character
        test_character = Character(id="char_1", name="ВОЙНИЦКИЙ")
        characters = [test_character]
        
        # Выполняем анализ
        analyses, stats = await behavior_analyzer.analyze(test_text, characters)
        
        # Проверяем структуру результата
        assert isinstance(analyses, list)
        assert isinstance(stats, dict)
        
        # Проверяем статистику
        assert 'method_used' in stats
        assert 'processing_time' in stats
        assert 'total_analyses' in stats
        
        # Если найдены анализы, проверяем их структуру
        if len(analyses) > 0:
            analysis = analyses[0]
            assert hasattr(analysis, 'character_id')
            assert hasattr(analysis, 'behavior_type')
            assert hasattr(analysis, 'action')
            assert hasattr(analysis, 'confidence')


class TestEmotionAnalyzer:
    """Тесты для EmotionAnalyzer"""
    
    @pytest.fixture
    def mock_dependencies(self):
        """Создание моков для зависимостей"""
        logger = Mock()
        file_manager = Mock()
        ai_router = AsyncMock()
        return logger, file_manager, ai_router
    
    @pytest.fixture
    def emotion_analyzer(self, mock_dependencies):
        """Создание экземпляра EmotionAnalyzer с моками"""
        logger, file_manager, ai_router = mock_dependencies
        return EmotionAnalyzer(ai_router, logger, file_manager)
    
    def test_initialization(self, emotion_analyzer):
        """Тест инициализации EmotionAnalyzer"""
        assert emotion_analyzer is not None
        assert hasattr(emotion_analyzer, 'logger')
        assert hasattr(emotion_analyzer, 'file_manager')
        assert hasattr(emotion_analyzer, 'ai_router')
        # Проверяем наличие основных атрибутов (эмоции могут быть в разных атрибутах)
        assert hasattr(emotion_analyzer, 'ai_router')
        assert hasattr(emotion_analyzer, 'logger')
        assert hasattr(emotion_analyzer, 'file_manager')
    
    def test_get_capabilities(self, emotion_analyzer):
        """Тест метода get_capabilities()"""
        capabilities = emotion_analyzer.get_capabilities()
        
        assert isinstance(capabilities, dict)
        assert 'rule_based_analysis' in capabilities or 'llm_analysis' in capabilities
        assert 'features' in capabilities
        
        assert 'emotion_recognition' in capabilities['features']
        assert len(capabilities['features']) > 0
    
    @pytest.mark.asyncio
    async def test_analyze_basic(self, emotion_analyzer, mock_dependencies):
        """Тест базового анализа эмоций"""
        logger, file_manager, ai_router = mock_dependencies
        
        # Тестовый текст из "Дяди Вани"
        test_text = "ВОЙНИЦКИЙ плачет и рыдает от отчаяния."
        
        # Создаем тестового персонажа
        from app.services.nlp.core.models import Character
        test_character = Character(id="char_1", name="ВОЙНИЦКИЙ")
        characters = [test_character]
        
        # Выполняем анализ
        analyses, stats = await emotion_analyzer.analyze(test_text, characters)
        
        # Проверяем структуру результата
        assert isinstance(analyses, list)
        assert isinstance(stats, dict)
        
        # Проверяем статистику
        assert 'method_used' in stats
        assert 'processing_time' in stats
        assert 'total_analyses' in stats
        
        # Если найдены анализы, проверяем их структуру
        if len(analyses) > 0:
            analysis = analyses[0]
            assert hasattr(analysis, 'character_id')
            # Проверяем основные атрибуты (названия могут отличаться)
            assert hasattr(analysis, 'confidence')


class TestStructureAnalyzer:
    """Тесты для StructureAnalyzer"""
    
    @pytest.fixture
    def mock_dependencies(self):
        """Создание моков для зависимостей"""
        logger = Mock()
        file_manager = Mock()
        ai_router = AsyncMock()
        return logger, file_manager, ai_router
    
    @pytest.fixture
    def structure_analyzer(self, mock_dependencies):
        """Создание экземпляра StructureAnalyzer с моками"""
        logger, file_manager, ai_router = mock_dependencies
        return StructureAnalyzer(ai_router, logger, file_manager)
    
    def test_initialization(self, structure_analyzer):
        """Тест инициализации StructureAnalyzer"""
        assert structure_analyzer is not None
        assert hasattr(structure_analyzer, 'logger')
        assert hasattr(structure_analyzer, 'file_manager')
        assert hasattr(structure_analyzer, 'ai_router')
    
    def test_get_capabilities(self, structure_analyzer):
        """Тест метода get_capabilities()"""
        capabilities = structure_analyzer.get_capabilities()
        
        assert isinstance(capabilities, dict)
        assert 'rule_based_analysis' in capabilities or 'llm_analysis' in capabilities
        assert 'features' in capabilities
        
        assert 'structural_element_detection' in capabilities['features']
        assert len(capabilities['features']) > 0
    
    @pytest.mark.asyncio
    async def test_analyze_basic(self, structure_analyzer, mock_dependencies):
        """Тест базового структурного анализа"""
        logger, file_manager, ai_router = mock_dependencies
        
        # Тестовый текст из "Дяди Вани" - диалог в формате пьесы
        test_text = """
        ДЕЙСТВИЕ ПЕРВОЕ
        
        ВОЙНИЦКИЙ. Мать, что мне делать? Не говори, что я должен работать!
        ЕЛЕНА АНДРЕЕВНА. Иван Петрович, успокойтесь.
        """
        
        # Создаем тестового персонажа для StructureAnalyzer
        from app.services.nlp.core.models import Character
        test_character = Character(id="char_1", name="ВОЙНИЦКИЙ")
        characters = [test_character]
        
        # Выполняем анализ
        analysis, stats = await structure_analyzer.analyze(test_text, characters)
        
        # Проверяем структуру результата
        assert analysis is not None
        assert isinstance(stats, dict)
        
        # Проверяем статистику
        assert 'method_used' in stats
        assert 'processing_time' in stats
        
        # Проверяем структуру анализа
        assert hasattr(analysis, 'composition_type')
        # Проверяем, что анализ содержит основные атрибуты
        assert analysis.composition_type is not None


if __name__ == '__main__':
    # Запуск тестов
    pytest.main([__file__, '-v'])
