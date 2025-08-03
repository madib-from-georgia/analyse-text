"""
Парсер TXT файлов
Обработка текстовых файлов различных кодировок
"""

import chardet
import logging
from typing import Optional, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)

class TxtParser:
    """Парсер для TXT файлов"""
    
    def __init__(self):
        self.supported_encodings = [
            'utf-8',
            'windows-1251',
            'cp1251',
            'koi8-r',
            'iso-8859-1',
            'ascii'
        ]
    
    def detect_encoding(self, file_path: str) -> str:
        """Определение кодировки файла"""
        try:
            with open(file_path, 'rb') as file:
                raw_data = file.read()
                result = chardet.detect(raw_data)
                encoding = result['encoding']
                confidence = result['confidence']
                
                logger.info(f"Определена кодировка: {encoding} (уверенность: {confidence:.2%})")
                
                # Если уверенность низкая, пробуем стандартные кодировки
                if confidence < 0.7:
                    logger.warning(f"Низкая уверенность в кодировке {encoding}, пробуем стандартные")
                    return self._try_standard_encodings(file_path)
                
                return encoding or 'utf-8'
                
        except Exception as e:
            logger.error(f"Ошибка определения кодировки: {e}")
            return 'utf-8'
    
    def _try_standard_encodings(self, file_path: str) -> str:
        """Попытка чтения файла с различными кодировками"""
        for encoding in self.supported_encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as file:
                    # Пробуем прочитать первые 1000 символов
                    file.read(1000)
                    logger.info(f"Успешно прочитан файл с кодировкой: {encoding}")
                    return encoding
            except UnicodeDecodeError:
                continue
            except Exception as e:
                logger.warning(f"Ошибка при чтении с кодировкой {encoding}: {e}")
                continue
        
        logger.warning("Не удалось определить кодировку, используем utf-8 с игнорированием ошибок")
        return 'utf-8'
    
    def clean_text(self, text: str) -> str:
        """Очистка и нормализация текста"""
        # Удаляем лишние пробелы и переносы строк
        text = text.strip()
        
        # Нормализуем переносы строк
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # Удаляем множественные пробелы
        import re
        text = re.sub(r' +', ' ', text)
        
        # Удаляем множественные переносы строк (оставляем максимум 2)
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Удаляем пробелы в начале и конце строк
        lines = text.split('\n')
        lines = [line.strip() for line in lines]
        text = '\n'.join(lines)
        
        return text
    
    def extract_metadata(self, file_path: str, content: str) -> Dict[str, Any]:
        """Извлечение метаданных из файла"""
        file_path_obj = Path(file_path)
        
        metadata = {
            'filename': file_path_obj.name,
            'file_size': file_path_obj.stat().st_size if file_path_obj.exists() else 0,
            'character_count': len(content),
            'word_count': len(content.split()),
            'line_count': len(content.split('\n')),
            'encoding': self.detect_encoding(file_path),
            'format': 'txt'
        }
        
        # Пытаемся извлечь дополнительную информацию из содержимого
        lines = content.split('\n')
        
        # Ищем заголовок (первая непустая строка)
        title = None
        for line in lines[:10]:  # Ищем в первых 10 строках
            line = line.strip()
            if line and len(line) < 100:  # Заголовок обычно короткий
                title = line
                break
        
        if title:
            metadata['title'] = title
        
        # Ищем автора (паттерны типа "Автор: Имя" или просто имя в начале)
        author = None
        for line in lines[:20]:  # Ищем в первых 20 строках
            line = line.strip()
            if any(keyword in line.lower() for keyword in ['автор:', 'author:', 'написал', 'сочинение']):
                # Извлекаем имя после ключевого слова
                import re
                match = re.search(r'(?:автор:|author:)\s*([А-ЯЁа-яёA-Za-z\s]+)', line, re.IGNORECASE)
                if match:
                    author = match.group(1).strip()
                    break
        
        if author:
            metadata['author'] = author
        
        return metadata
    
    def parse_file(self, file_path: str) -> Dict[str, Any]:
        """Основной метод парсинга TXT файла"""
        try:
            logger.info(f"Начало парсинга файла: {file_path}")
            
            # Определяем кодировку
            encoding = self.detect_encoding(file_path)
            
            # Читаем файл
            try:
                with open(file_path, 'r', encoding=encoding) as file:
                    content = file.read()
            except UnicodeDecodeError:
                logger.warning(f"Ошибка чтения с кодировкой {encoding}, пробуем с игнорированием ошибок")
                with open(file_path, 'r', encoding=encoding, errors='ignore') as file:
                    content = file.read()
            
            # Очищаем текст
            cleaned_content = self.clean_text(content)
            
            # Извлекаем метаданные
            metadata = self.extract_metadata(file_path, cleaned_content)
            
            result = {
                'content': cleaned_content,
                'metadata': metadata,
                'success': True,
                'error': None
            }
            
            logger.info(f"Файл успешно обработан: {metadata['character_count']} символов, {metadata['word_count']} слов")
            return result
            
        except Exception as e:
            logger.error(f"Ошибка парсинга файла {file_path}: {e}")
            return {
                'content': '',
                'metadata': {},
                'success': False,
                'error': str(e)
            }
    
    def validate_file(self, file_path: str) -> bool:
        """Валидация TXT файла"""
        try:
            file_path_obj = Path(file_path)
            
            # Проверяем существование файла
            if not file_path_obj.exists():
                logger.error(f"Файл не существует: {file_path}")
                return False
            
            # Проверяем размер файла (максимум 10MB)
            file_size = file_path_obj.stat().st_size
            max_size = 10 * 1024 * 1024  # 10MB
            if file_size > max_size:
                logger.error(f"Файл слишком большой: {file_size} байт (максимум {max_size})")
                return False
            
            # Проверяем расширение
            if file_path_obj.suffix.lower() != '.txt':
                logger.warning(f"Неожиданное расширение файла: {file_path_obj.suffix}")
            
            # Пробуем прочитать первые несколько байт
            with open(file_path, 'rb') as file:
                first_bytes = file.read(100)
                if not first_bytes:
                    logger.error("Файл пустой")
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Ошибка валидации файла {file_path}: {e}")
            return False

# Глобальный экземпляр парсера
txt_parser = TxtParser()

def parse_txt_file(file_path: str) -> Dict[str, Any]:
    """Функция-обертка для парсинга TXT файла"""
    return txt_parser.parse_file(file_path)

def validate_txt_file(file_path: str) -> bool:
    """Функция-обертка для валидации TXT файла"""
    return txt_parser.validate_file(file_path)
