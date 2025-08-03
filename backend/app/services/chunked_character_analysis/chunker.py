"""
TextChunker - умное разбиение текста на чанки для оптимизации запросов к LLM
"""

import re
import logging
from typing import List, Tuple
from .models import TextChunk, create_chunk_id
from .utils import log_info, log_debug

logger = logging.getLogger(__name__)

class TextChunker:
    """Разбиение текста на чанки с сохранением контекста"""
    
    def __init__(self, 
                 max_chunk_size: int = 6000,
                 overlap_size: int = 200,
                 min_chunk_size: int = 1000):
        """
        Инициализация чанкера
        
        Args:
            max_chunk_size: Максимальный размер чанка в символах
            overlap_size: Размер перекрытия между чанками для сохранения контекста
            min_chunk_size: Минимальный размер чанка (для избежания слишком мелких фрагментов)
        """
        self.max_chunk_size = max_chunk_size
        self.overlap_size = overlap_size
        self.min_chunk_size = min_chunk_size
        
        # Регулярные выражения для поиска границ
        self.paragraph_pattern = re.compile(r'\n\s*\n')  # Абзацы
        self.sentence_pattern = re.compile(r'[.!?]\s+')  # Предложения
        self.dialogue_pattern = re.compile(r'[.!?]["»]\s*\n')  # Конец диалога
        
        log_info(f"🔪 TextChunker инициализирован:")
        log_info(f"  📏 Макс. размер чанка: {max_chunk_size:,} символов")
        log_info(f"  🔗 Размер перекрытия: {overlap_size} символов")
        log_info(f"  📐 Мин. размер чанка: {min_chunk_size:,} символов")
    
    def split_text(self, text: str) -> List[TextChunk]:
        """
        Основной метод разбиения текста на чанки
        
        Args:
            text: Исходный текст для разбиения
            
        Returns:
            Список объектов TextChunk
        """
        if not text.strip():
            log_debug("⚠️ Пустой текст для разбиения")
            return []
        
        text_length = len(text)
        log_info(f"🔪 Начинаем разбиение текста на чанки")
        log_info(f"  📄 Длина текста: {text_length:,} символов")
        
        if text_length <= self.max_chunk_size:
            log_info(f"📝 Текст помещается в один чанк")
            return [TextChunk(
                chunk_id=create_chunk_id(1),
                text=text,
                start_position=0,
                end_position=text_length
            )]
        
        chunks = self._create_chunks_with_overlap(text)
        
        log_info(f"✅ Разбиение завершено:")
        log_info(f"  🔢 Создано чанков: {len(chunks)}")
        log_info(f"  📏 Средний размер: {sum(len(chunk) for chunk in chunks) // len(chunks):,} символов")
        
        return chunks
    
    def _create_chunks_with_overlap(self, text: str) -> List[TextChunk]:
        """Создание чанков с перекрытием"""
        chunks = []
        current_position = 0
        chunk_index = 1
        
        while current_position < len(text):
            # Определяем конец текущего чанка
            chunk_end = min(current_position + self.max_chunk_size, len(text))
            
            # Ищем подходящую границу для разрыва
            if chunk_end < len(text):
                chunk_end = self._find_best_break_point(text, current_position, chunk_end)
            
            # Извлекаем текст чанка
            chunk_text = text[current_position:chunk_end]
            
            # Вычисляем перекрытия
            overlap_start = self.overlap_size if current_position > 0 else 0
            overlap_end = self.overlap_size if chunk_end < len(text) else 0
            
            # Добавляем перекрытие в начало (из предыдущего чанка)
            if overlap_start > 0:
                overlap_text_start = text[max(0, current_position - overlap_start):current_position]
                chunk_text = overlap_text_start + chunk_text
            
            # Добавляем перекрытие в конец (для следующего чанка)
            if overlap_end > 0:
                overlap_text_end = text[chunk_end:min(len(text), chunk_end + overlap_end)]
                chunk_text = chunk_text + overlap_text_end
            
            chunk = TextChunk(
                chunk_id=create_chunk_id(chunk_index),
                text=chunk_text,
                start_position=current_position,
                end_position=chunk_end,
                overlap_start=overlap_start,
                overlap_end=overlap_end
            )
            
            chunks.append(chunk)
            log_debug(f"🔢 Создан {chunk.chunk_id}: {len(chunk):,} символов "
                     f"(позиции {current_position}-{chunk_end})")
            
            # Переходим к следующему чанку
            current_position = chunk_end
            chunk_index += 1
        
        return chunks
    
    def _find_best_break_point(self, text: str, start: int, max_end: int) -> int:
        """
        Поиск оптимальной точки разрыва чанка
        
        Приоритет разрыва:
        1. Конец абзаца (два переноса строки)
        2. Конец диалога
        3. Конец предложения
        4. Пробел
        5. Принудительный разрыв по max_end
        """
        # Ищем в окне от 70% до 100% максимального размера
        search_start = start + int((max_end - start) * 0.7)
        search_text = text[search_start:max_end]
        
        log_debug(f"🔍 Ищем точку разрыва в диапазоне {search_start}-{max_end}")
        
        # 1. Ищем конец абзаца
        paragraph_matches = list(self.paragraph_pattern.finditer(search_text))
        if paragraph_matches:
            best_match = paragraph_matches[-1]  # Берем последний найденный
            break_point = search_start + best_match.end()
            log_debug(f"📄 Найдена граница абзаца на позиции {break_point}")
            return break_point
        
        # 2. Ищем конец диалога
        dialogue_matches = list(self.dialogue_pattern.finditer(search_text))
        if dialogue_matches:
            best_match = dialogue_matches[-1]
            break_point = search_start + best_match.end()
            log_debug(f"💬 Найдена граница диалога на позиции {break_point}")
            return break_point
        
        # 3. Ищем конец предложения
        sentence_matches = list(self.sentence_pattern.finditer(search_text))
        if sentence_matches:
            best_match = sentence_matches[-1]
            break_point = search_start + best_match.end()
            log_debug(f"📝 Найдена граница предложения на позиции {break_point}")
            return break_point
        
        # 4. Ищем пробел
        space_pos = search_text.rfind(' ')
        if space_pos != -1:
            break_point = search_start + space_pos + 1
            log_debug(f"␣ Найден пробел на позиции {break_point}")
            return break_point
        
        # 5. Принудительный разрыв
        log_debug(f"⚠️ Принудительный разрыв на позиции {max_end}")
        return max_end
    
    def get_chunking_stats(self, chunks: List[TextChunk]) -> dict:
        """Получение статистики разбиения"""
        if not chunks:
            return {}
        
        sizes = [len(chunk) for chunk in chunks]
        clean_sizes = [len(chunk.get_clean_text()) for chunk in chunks]
        
        return {
            'total_chunks': len(chunks),
            'total_size': sum(sizes),
            'total_clean_size': sum(clean_sizes),
            'avg_chunk_size': sum(sizes) // len(sizes),
            'avg_clean_size': sum(clean_sizes) // len(clean_sizes),
            'min_chunk_size': min(sizes),
            'max_chunk_size': max(sizes),
            'overlap_ratio': ((sum(sizes) - sum(clean_sizes)) / sum(sizes) * 100) if sum(sizes) > 0 else 0,
            'chunk_efficiency': (sum(clean_sizes) / sum(sizes) * 100) if sum(sizes) > 0 else 0
        }
    
    def validate_chunks(self, chunks: List[TextChunk], original_text: str) -> bool:
        """Валидация корректности разбиения"""
        if not chunks:
            return False
        
        # Проверяем, что все чанки не превышают максимальный размер
        oversized_chunks = [chunk for chunk in chunks if len(chunk) > self.max_chunk_size + self.overlap_size * 2]
        if oversized_chunks:
            log_debug(f"❌ Найдены чанки превышающие размер: {len(oversized_chunks)}")
            return False
        
        # Проверяем, что чанки покрывают весь текст
        total_clean_length = sum(len(chunk.get_clean_text()) for chunk in chunks)
        if abs(total_clean_length - len(original_text)) > self.overlap_size:
            log_debug(f"❌ Неполное покрытие текста: {total_clean_length} vs {len(original_text)}")
            return False
        
        log_debug(f"✅ Валидация чанков пройдена")
        return True

def estimate_chunks_count(text_length: int, chunk_size: int = 6000) -> int:
    """Оценка количества чанков для текста заданной длины"""
    if text_length <= chunk_size:
        return 1
    return (text_length + chunk_size - 1) // chunk_size  # Округление вверх
