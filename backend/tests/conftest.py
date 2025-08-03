"""
Конфигурация pytest и общие фикстуры для тестов
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import asyncio


@pytest.fixture
def mock_ai_router():
    """Мок для AI роутера"""
    async def mock_route_ai_request(*args, **kwargs):
        return {
            "success": True,
            "data": {
                "height": "высокий",
                "build": "стройное",
                "hair": "седые",
                "eyes": "карие",
                "age": "около 50 лет",
                "distinctive_features": ["элегантная осанка"],
                "clothing_style": "классический",
                "confidence_score": 0.8,
                "dominant_emotions": ["радость", "дружелюбие"],
                "emotional_range": "широкий",
                "emotional_stability": "стабильная",
                "vocabulary_level": "высокий",
                "speech_patterns": ["вежливость", "эмоциональность"],
                "formality_level": "формальный",
                "ai_service": "mock",
                "model": "test-model"
            },
            "raw_response": "test response"
        }
    
    # Мокаем и функцию-обертку, и метод роутера
    with patch('app.services.ai_router.route_ai_request', side_effect=mock_route_ai_request) as mock1, \
         patch('app.services.ai_router.ai_router.route_request', side_effect=mock_route_ai_request) as mock2:
        yield mock1


@pytest.fixture
def mock_claude_client():
    """Мок для Claude клиента"""
    with patch('app.services.claude.ClaudeClient') as mock_class:
        mock_instance = AsyncMock()
        mock_instance.test_connection.return_value = {"success": True}
        mock_instance.analyze_character.return_value = {
            "success": True,
            "data": {
                "height": "высокий",
                "confidence_score": 0.8,
                "ai_service": "claude",
                "model": "claude-3-sonnet"
            }
        }
        mock_class.return_value = mock_instance
        yield mock_instance


@pytest.fixture
def mock_yandex_gpt_client():
    """Мок для Yandex GPT клиента"""
    with patch('app.services.yandex_gpt.YandexGPTClient') as mock_class:
        mock_instance = AsyncMock()
        mock_instance.test_connection.return_value = {"success": True}
        mock_instance.analyze_character.return_value = {
            "success": True,
            "data": {
                "height": "высокий",
                "confidence_score": 0.8,
                "ai_service": "yandex_gpt",
                "model": "yandexgpt"
            }
        }
        mock_class.return_value = mock_instance
        yield mock_instance


@pytest.fixture
def mock_nlp_processing():
    """Мок для NLP обработки с реалистичными данными"""
    from app.services.nlp_processing import NLPResult, Character, SpeechAttribution, SpeechType, QualityMetrics
    
    # Создаем реалистичные тестовые данные
    characters = [
        Character(
            name="Князь Василий",
            aliases=["Василий", "князь Василий", "Князь Василий"],
            mentions_count=8,
            first_mention=89,
            importance_score=0.8
        ),
        Character(
            name="Анна Павловна",
            aliases=["Анна", "Анна Павловна", "Павловна"],
            mentions_count=12,
            first_mention=167,
            importance_score=0.9
        ),
        Character(
            name="Пьер Безухов",
            aliases=["Пьер", "Безухов"],
            mentions_count=6,
            first_mention=250,
            importance_score=0.7
        )
    ]
    
    speech_attribution = [
        SpeechAttribution("Князь Василий", "Здравствуйте, дорогая!", 0, SpeechType.DIALOGUE, 0.9),
        SpeechAttribution("Анна Павловна", "Добро пожаловать!", 50, SpeechType.DIALOGUE, 0.85),
        SpeechAttribution("Пьер Безухов", "Какие все здесь странные...", 100, SpeechType.INTERNAL, 0.8),
    ]
    
    quality_metrics = QualityMetrics(
        character_extraction_accuracy=0.95,
        speech_attribution_accuracy=0.88,
        dialogue_coverage=0.75,
        processing_time=2.5
    )
    
    mock_result = NLPResult(
        characters=characters,
        speech_attribution=speech_attribution,
        emotional_markup=[],
        context_markup=[],
        quality_metrics=quality_metrics
    )
    
    with patch('app.modules.physical_portrait.process_text_for_analysis') as mock:
        mock.return_value = mock_result
        yield mock


@pytest.fixture
def mock_database():
    """Мок для базы данных"""
    mock_db = MagicMock()
    mock_query = MagicMock()
    mock_query.filter.return_value = mock_query
    mock_query.first.return_value = MagicMock(id="test-project-id")
    mock_db.query.return_value = mock_query
    return mock_db


@pytest.fixture(autouse=True)
def mock_env_variables():
    """Автоматически мокаем переменные окружения для всех тестов"""
    with patch.dict('os.environ', {
        'YANDEX_GPT_API_KEY': 'test-yandex-key',
        'YANDEX_GPT_FOLDER_ID': 'test-folder-id',
        'CLAUDE_API_KEY': 'test-claude-key',
        'DATABASE_URL': 'sqlite:///test.db'
    }):
        yield


# Настройка asyncio для тестов
@pytest.fixture(scope="session")
def event_loop():
    """Создает event loop для всей сессии тестов"""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# Мок для предотвращения реальных HTTP запросов
@pytest.fixture(autouse=True)
def mock_http_requests():
    """Автоматически мокаем HTTP запросы"""
    with patch('httpx.AsyncClient') as mock_client:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "result": {
                "alternatives": [{
                    "message": {
                        "text": '{"characters": [{"name": "Тестовый персонаж", "aliases": [], "role": "главный", "importance": "высокая"}]}'
                    }
                }]
            }
        }
        mock_client.return_value.__aenter__.return_value.post.return_value = mock_response
        yield mock_client
