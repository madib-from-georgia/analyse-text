"""
ChunkedCharacterExtractor - главный координатор всего процесса анализа с разбиением на чанки
"""

import asyncio
import logging
import time
from typing import List, Optional
from ..enhanced_character_analysis.extractors.character_extractor import CharacterExtractor
from ..enhanced_character_analysis.models import EnhancedCharacter
from .models import ChunkedAnalysisResult, TextChunk
from .chunker import TextChunker
from .unified_analyzer import UnifiedAnalyzer
from .results_merger import ResultsMerger
from .utils import chunked_logger, log_info, log_error
from .model_config import get_dynamic_chunking_config

logger = logging.getLogger(__name__)

class ChunkedCharacterExtractor:
    """
    Главный координатор для анализа персонажей с разбиением текста на чанки
    
    Алгоритм работы:
    1. Извлечение персонажей из полного текста (используя существующий CharacterExtractor)
    2. Разбиение текста на чанки оптимального размера
    3. Параллельный объединенный анализ каждого чанка
    4. Объединение и дедупликация результатов
    """
    
    def __init__(self, ai_router,
                 enable_deduplication: bool = True,
                 max_parallel_chunks: int = 5,
                 # Deprecated параметры для обратной совместимости
                 chunk_size: Optional[int] = None,
                 overlap_size: Optional[int] = None):
        """
        Инициализация координатора
        
        Args:
            ai_router: Роутер для запросов к AI
            enable_deduplication: Включить дедупликацию результатов
            max_parallel_chunks: Максимальное количество чанков для параллельной обработки
            chunk_size: [DEPRECATED] Размер чанка определяется автоматически по модели
            overlap_size: [DEPRECATED] Размер перекрытия определяется автоматически
        """
        self.ai_router = ai_router
        self.max_parallel_chunks = max_parallel_chunks
        self.enable_deduplication = enable_deduplication
        
        # Компоненты инициализируются динамически в analyze_text
        self.character_extractor = CharacterExtractor(ai_router)
        self.unified_analyzer = UnifiedAnalyzer(ai_router)
        self.results_merger = ResultsMerger(enable_deduplication)
        
        # Предупреждения о deprecated параметрах
        if chunk_size is not None:
            log_info("⚠️ Параметр chunk_size deprecated - размер определяется автоматически по модели")
        if overlap_size is not None:
            log_info("⚠️ Параметр overlap_size deprecated - размер определяется автоматически")
        
        log_info("🚀 ChunkedCharacterExtractor инициализирован")
        log_info(f"  🎯 Динамическое определение размера чанков по модели")
        log_info(f"  ⚡ Макс. параллельных чанков: {max_parallel_chunks}")
        log_info(f"  🧹 Дедупликация: {'ВКЛ' if enable_deduplication else 'ВЫКЛ'}")
    
    async def analyze_text(self, text: str) -> ChunkedAnalysisResult:
        """
        Основной метод для полного анализа текста
        
        Args:
            text: Исходный текст для анализа
            
        Returns:
            ChunkedAnalysisResult с результатами анализа
        """
        overall_start_time = time.time()
        text_length = len(text)
        
        # Определяем оптимальную конфигурацию разбиения
        chunking_config = get_dynamic_chunking_config(self.ai_router, text_length)
        
        chunk_size = chunking_config['chunk_size']
        overlap_size = chunking_config['overlap_size']
        use_chunking = chunking_config['use_chunking']
        
        log_info(f"🎯 Конфигурация анализа:")
        log_info(f"  🤖 Модель: {chunking_config['model_provider']}")
        log_info(f"  📏 Размер чанка: {chunk_size:,} символов")
        log_info(f"  🔗 Размер перекрытия: {overlap_size} символов")
        log_info(f"  🔪 Использовать чанкинг: {'ДА' if use_chunking else 'НЕТ'}")
        
        # Инициализируем text_chunker с оптимальными параметрами
        self.text_chunker = TextChunker(
            max_chunk_size=chunk_size,
            overlap_size=overlap_size
        )
        
        chunked_logger.log_start_analysis(text_length, chunking_config['estimated_chunks'], chunk_size)
        
        try:
            # Этап 1: Извлечение персонажей из полного текста
            log_info("🎭 ЭТАП 1: Извлечение персонажей")
            characters = await self._extract_characters(text)
            
            if not characters:
                error_msg = "Не удалось извлечь персонажей из текста"
                log_error(f"❌ {error_msg}")
                return self._create_failed_result(text_length, error_msg, overall_start_time)
            
            log_info(f"✅ Найдено персонажей: {len(characters)}")
            
            # Этап 2: Разбиение текста на чанки
            log_info("🔪 ЭТАП 2: Разбиение текста на чанки")
            chunks = self._split_text_to_chunks(text)
            
            if not chunks:
                error_msg = "Не удалось разбить текст на чанки"
                log_error(f"❌ {error_msg}")
                return self._create_failed_result(text_length, error_msg, overall_start_time)
            
            # Обновляем количество чанков в логгере
            chunked_logger.log_start_analysis(text_length, len(chunks), chunk_size)
            
            # Этап 3: Параллельный анализ чанков
            log_info("🎯 ЭТАП 3: Объединенный анализ чанков")
            chunk_results = await self._analyze_chunks_parallel(chunks, characters)
            
            # Этап 4: Объединение результатов
            log_info("🔗 ЭТАП 4: Объединение результатов")
            final_result = self._merge_results(characters, chunk_results, text_length, chunk_size, overlap_size)
            
            # Финальное логирование
            total_time = time.time() - overall_start_time
            final_result.processing_time = total_time
            
            total_findings = {
                'behaviors': final_result.total_behaviors,
                'emotions': final_result.total_emotions,
                'speech': final_result.total_speech_attributions,
                'interactions': final_result.total_interactions
            }
            
            chunked_logger.log_final_results(
                total_time, 
                final_result.total_chunks, 
                final_result.successful_chunks,
                total_findings
            )
            
            # Сохраняем статистику сессии
            chunked_logger.save_statistics(final_result.get_overall_statistics())
            
            return final_result
            
        except Exception as e:
            error_msg = f"Критическая ошибка анализа: {str(e)}"
            log_error(f"❌ {error_msg}")
            
            total_time = time.time() - overall_start_time
            return self._create_failed_result(text_length, error_msg, overall_start_time, total_time)
    
    async def _extract_characters(self, text: str) -> List[EnhancedCharacter]:
        """Извлечение персонажей из полного текста"""
        try:
            characters = await self.character_extractor.extract_characters(text)
            return characters
        except Exception as e:
            log_error(f"❌ Ошибка извлечения персонажей: {e}")
            return []
    
    def _split_text_to_chunks(self, text: str) -> List[TextChunk]:
        """Разбиение текста на чанки"""
        try:
            chunks = self.text_chunker.split_text(text)
            
            # Валидация чанков
            if not self.text_chunker.validate_chunks(chunks, text):
                log_error("❌ Валидация чанков не пройдена")
                return []
            
            return chunks
        except Exception as e:
            log_error(f"❌ Ошибка разбиения текста: {e}")
            return []
    
    async def _analyze_chunks_parallel(self, chunks: List[TextChunk], 
                                     characters: List[EnhancedCharacter]) -> List:
        """Параллельный анализ чанков с ограничением количества"""
        
        all_results = []
        
        # Разбиваем чанки на батчи для контроля параллелизма
        for i in range(0, len(chunks), self.max_parallel_chunks):
            batch = chunks[i:i + self.max_parallel_chunks]
            
            log_info(f"⚡ Обрабатываем батч {i//self.max_parallel_chunks + 1}: "
                    f"чанки {i+1}-{min(i+len(batch), len(chunks))}")
            
            # Создаем задачи для текущего батча
            tasks = []
            for chunk in batch:
                task = self.unified_analyzer.analyze_chunk(chunk.text, chunk.chunk_id, characters)
                tasks.append(task)
            
            # Выполняем батч параллельно
            try:
                batch_results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Обрабатываем результаты батча
                for j, result in enumerate(batch_results):
                    if isinstance(result, Exception):
                        log_error(f"❌ Ошибка в чанке {batch[j].chunk_id}: {result}")
                        # Создаем пустой результат с ошибкой
                        error_result = self.unified_analyzer._create_error_result(
                            batch[j].chunk_id, str(result)
                        )
                        all_results.append(error_result)
                    else:
                        all_results.append(result)
                        
            except Exception as e:
                log_error(f"❌ Критическая ошибка в батче: {e}")
                # Создаем пустые результаты для всех чанков в батче
                for chunk in batch:
                    error_result = self.unified_analyzer._create_error_result(
                        chunk.chunk_id, f"Ошибка батча: {str(e)}"
                    )
                    all_results.append(error_result)
        
        return all_results
    
    def _merge_results(self, characters: List[EnhancedCharacter], 
                      chunk_results: List, text_length: int, 
                      chunk_size: int, overlap_size: int) -> ChunkedAnalysisResult:
        """Объединение результатов со всех чанков"""
        try:
            result = self.results_merger.merge_chunk_results(
                characters, 
                chunk_results,
                text_length,
                chunk_size,
                overlap_size
            )
            return result
        except Exception as e:
            log_error(f"❌ Ошибка объединения результатов: {e}")
            return self._create_failed_result(
                text_length, 
                f"Ошибка объединения: {str(e)}",
                0  # start_time уже не актуален
            )
    
    def _create_failed_result(self, text_length: int, error_message: str, 
                            start_time: float, processing_time: Optional[float] = None) -> ChunkedAnalysisResult:
        """Создание результата при ошибке"""
        if processing_time is None:
            processing_time = time.time() - start_time
        
        return ChunkedAnalysisResult(
            characters=[],
            success=False,
            processing_time=processing_time,
            total_chunks=0,
            successful_chunks=0,
            failed_chunks=0,
            text_length=text_length,
            chunk_size_used=0,  # Будет установлено в analyze_text
            overlap_size_used=0,
            error_message=error_message
        )
    
    # Convenience методы для быстрого использования
    async def extract_characters_only(self, text: str) -> List[EnhancedCharacter]:
        """Только извлечение персонажей (без дополнительных анализов)"""
        return await self._extract_characters(text)
    
    def estimate_processing_time(self, text_length: int) -> dict:
        """Оценка времени обработки для текста заданной длины"""
        # Получаем конфигурацию для данного текста
        chunking_config = get_dynamic_chunking_config(self.ai_router, text_length)
        
        estimated_chunks = chunking_config['estimated_chunks']
        
        # Примерные времена (в секундах)
        character_extraction_time = 15  # Базовое время извлечения персонажей
        time_per_chunk = 8  # Среднее время обработки одного чанка
        parallel_factor = min(self.max_parallel_chunks, estimated_chunks) / estimated_chunks if estimated_chunks > 0 else 1
        
        chunk_processing_time = (estimated_chunks * time_per_chunk) * parallel_factor
        total_estimated_time = character_extraction_time + chunk_processing_time
        
        return {
            'model_provider': chunking_config['model_provider'],
            'use_chunking': chunking_config['use_chunking'],
            'chunk_size': chunking_config['chunk_size'],
            'estimated_chunks': estimated_chunks,
            'character_extraction_time': character_extraction_time,
            'chunk_processing_time': chunk_processing_time,
            'total_estimated_time': total_estimated_time,
            'parallel_factor': parallel_factor
        }