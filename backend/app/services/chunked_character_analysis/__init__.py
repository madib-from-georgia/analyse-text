"""
Модуль chunked_character_analysis - оптимизированный анализ персонажей с разбиением текста на чанки

Решает проблему превышения лимитов YandexGPT (8,000 токенов) путем:
1. Разбиения текста на чанки оптимального размера
2. Объединенного анализа всех аспектов в одном запросе к LLM
3. Объединения результатов со всех чанков

Основные компоненты:
- ChunkedCharacterExtractor: главный координатор
- TextChunker: разбиение текста на чанки  
- UnifiedAnalyzer: объединенный анализ поведения, эмоций, речи, взаимодействий
- ResultsMerger: объединение результатов с чанков
"""

from .main_extractor import ChunkedCharacterExtractor
from .models import ChunkedAnalysisResult, TextChunk, UnifiedAnalysisResult
from .chunker import TextChunker, estimate_chunks_count
from .unified_analyzer import UnifiedAnalyzer
from .results_merger import ResultsMerger
from .model_config import get_dynamic_chunking_config, ChunkingStrategy, ModelProvider
from .utils import extract_raw_responses_from_session, extract_all_sessions_raw_responses

__all__ = [
    'ChunkedCharacterExtractor',
    'ChunkedAnalysisResult', 
    'TextChunk',
    'UnifiedAnalysisResult',
    'TextChunker',
    'UnifiedAnalyzer', 
    'ResultsMerger',
    'estimate_chunks_count',
    'get_dynamic_chunking_config',
    'ChunkingStrategy',
    'ModelProvider',
    'extract_raw_responses_from_session',
    'extract_all_sessions_raw_responses'
]