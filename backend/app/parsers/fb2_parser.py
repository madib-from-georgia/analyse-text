"""
Парсер FB2 файлов
Обработка файлов в формате FictionBook 2.0
"""

import xml.etree.ElementTree as ET
import logging
import re
from typing import Optional, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)

class FB2Parser:
    """Парсер для FB2 файлов"""
    
    def __init__(self):
        # Пространства имен FB2
        self.namespaces = {
            'fb': 'http://www.gribuser.ru/xml/fictionbook/2.0',
            'xlink': 'http://www.w3.org/1999/xlink'
        }
    
    def clean_text(self, text: str) -> str:
        """Очистка и нормализация текста"""
        if not text:
            return ""
        
        # Удаляем лишние пробелы и переносы строк
        text = text.strip()
        
        # Нормализуем переносы строк
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # Удаляем множественные пробелы
        text = re.sub(r' +', ' ', text)
        
        # Удаляем множественные переносы строк (оставляем максимум 2)
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Удаляем пробелы в начале и конце строк
        lines = text.split('\n')
        lines = [line.strip() for line in lines]
        text = '\n'.join(lines)
        
        return text
    
    def extract_text_from_element(self, element) -> str:
        """Извлечение текста из XML элемента"""
        if element is None:
            return ""
        
        # Получаем весь текст из элемента и его дочерних элементов
        text_parts = []
        
        # Добавляем текст самого элемента
        if element.text:
            text_parts.append(element.text.strip())
        
        # Рекурсивно обрабатываем дочерние элементы
        for child in element:
            child_text = self.extract_text_from_element(child)
            if child_text:
                text_parts.append(child_text)
            
            # Добавляем tail текст (текст после закрывающего тега)
            if child.tail:
                text_parts.append(child.tail.strip())
        
        return ' '.join(filter(None, text_parts))
    
    def extract_metadata(self, root, file_path: str, content: str) -> Dict[str, Any]:
        """Извлечение метаданных из FB2 файла"""
        file_path_obj = Path(file_path)
        
        metadata = {
            'filename': file_path_obj.name,
            'file_size': file_path_obj.stat().st_size if file_path_obj.exists() else 0,
            'character_count': len(content),
            'word_count': len(content.split()),
            'line_count': len(content.split('\n')),
            'encoding': 'utf-8',  # FB2 всегда в UTF-8
            'format': 'fb2'
        }
        
        try:
            # Ищем информацию о книге в description
            description = root.find('.//fb:description', self.namespaces)
            if description is not None:
                
                # Заголовок книги
                title_info = description.find('.//fb:title-info', self.namespaces)
                if title_info is not None:
                    book_title = title_info.find('fb:book-title', self.namespaces)
                    if book_title is not None and book_title.text:
                        metadata['title'] = book_title.text.strip()
                    
                    # Автор
                    author_elem = title_info.find('fb:author', self.namespaces)
                    if author_elem is not None:
                        author_parts = []
                        
                        first_name = author_elem.find('fb:first-name', self.namespaces)
                        if first_name is not None and first_name.text:
                            author_parts.append(first_name.text.strip())
                        
                        middle_name = author_elem.find('fb:middle-name', self.namespaces)
                        if middle_name is not None and middle_name.text:
                            author_parts.append(middle_name.text.strip())
                        
                        last_name = author_elem.find('fb:last-name', self.namespaces)
                        if last_name is not None and last_name.text:
                            author_parts.append(last_name.text.strip())
                        
                        if author_parts:
                            metadata['author'] = ' '.join(author_parts)
                    
                    # Жанр
                    genre = title_info.find('fb:genre', self.namespaces)
                    if genre is not None and genre.text:
                        metadata['genre'] = genre.text.strip()
                    
                    # Аннотация
                    annotation = title_info.find('fb:annotation', self.namespaces)
                    if annotation is not None:
                        annotation_text = self.extract_text_from_element(annotation)
                        if annotation_text:
                            metadata['annotation'] = annotation_text[:500]  # Ограничиваем длину
                
                # Информация о публикации
                publish_info = description.find('.//fb:publish-info', self.namespaces)
                if publish_info is not None:
                    publisher = publish_info.find('fb:publisher', self.namespaces)
                    if publisher is not None and publisher.text:
                        metadata['publisher'] = publisher.text.strip()
                    
                    year = publish_info.find('fb:year', self.namespaces)
                    if year is not None and year.text:
                        metadata['year'] = year.text.strip()
        
        except Exception as e:
            logger.warning(f"Ошибка извлечения метаданных: {e}")
        
        return metadata
    
    def parse_file(self, file_path: str) -> Dict[str, Any]:
        """Основной метод парсинга FB2 файла"""
        try:
            logger.info(f"Начало парсинга FB2 файла: {file_path}")
            
            # Парсим XML
            try:
                tree = ET.parse(file_path)
                root = tree.getroot()
            except ET.ParseError as e:
                logger.error(f"Ошибка парсинга XML: {e}")
                return {
                    'content': '',
                    'metadata': {},
                    'success': False,
                    'error': f'Ошибка парсинга XML: {str(e)}'
                }
            
            # Извлекаем основной текст из body
            content_parts = []
            
            # Ищем все body элементы
            bodies = root.findall('.//fb:body', self.namespaces)
            
            for body in bodies:
                # Пропускаем body с атрибутом name="notes" (примечания)
                if body.get('name') == 'notes':
                    continue
                
                # Извлекаем текст из всех секций
                sections = body.findall('.//fb:section', self.namespaces)
                
                for section in sections:
                    # Заголовок секции
                    title = section.find('fb:title', self.namespaces)
                    if title is not None:
                        title_text = self.extract_text_from_element(title)
                        if title_text:
                            content_parts.append(f"\n{title_text}\n")
                    
                    # Параграфы секции
                    paragraphs = section.findall('fb:p', self.namespaces)
                    for p in paragraphs:
                        p_text = self.extract_text_from_element(p)
                        if p_text:
                            content_parts.append(p_text)
                    
                    # Подсекции
                    subsections = section.findall('fb:section', self.namespaces)
                    for subsection in subsections:
                        subsection_text = self.extract_text_from_element(subsection)
                        if subsection_text:
                            content_parts.append(subsection_text)
            
            # Если body не найдены, пробуем извлечь весь текст
            if not content_parts:
                logger.warning("Body элементы не найдены, извлекаем весь текст")
                content_parts.append(self.extract_text_from_element(root))
            
            # Объединяем весь контент
            raw_content = '\n\n'.join(filter(None, content_parts))
            
            # Очищаем текст
            cleaned_content = self.clean_text(raw_content)
            
            if not cleaned_content:
                logger.warning("Не удалось извлечь текст из FB2 файла")
                return {
                    'content': '',
                    'metadata': {},
                    'success': False,
                    'error': 'Не удалось извлечь текст из FB2 файла'
                }
            
            # Извлекаем метаданные
            metadata = self.extract_metadata(root, file_path, cleaned_content)
            
            result = {
                'content': cleaned_content,
                'metadata': metadata,
                'success': True,
                'error': None
            }
            
            logger.info(f"FB2 файл успешно обработан: {metadata['character_count']} символов, {metadata['word_count']} слов")
            return result
            
        except Exception as e:
            logger.error(f"Ошибка парсинга FB2 файла {file_path}: {e}")
            return {
                'content': '',
                'metadata': {},
                'success': False,
                'error': str(e)
            }
    
    def validate_file(self, file_path: str) -> bool:
        """Валидация FB2 файла"""
        try:
            file_path_obj = Path(file_path)
            
            # Проверяем существование файла
            if not file_path_obj.exists():
                logger.error(f"Файл не существует: {file_path}")
                return False
            
            # Проверяем размер файла (максимум 50MB для FB2)
            file_size = file_path_obj.stat().st_size
            max_size = 50 * 1024 * 1024  # 50MB
            if file_size > max_size:
                logger.error(f"Файл слишком большой: {file_size} байт (максимум {max_size})")
                return False
            
            # Проверяем расширение
            if file_path_obj.suffix.lower() != '.fb2':
                logger.warning(f"Неожиданное расширение файла: {file_path_obj.suffix}")
            
            # Проверяем, что это валидный XML
            try:
                tree = ET.parse(file_path)
                root = tree.getroot()
                
                # Проверяем, что это FB2 файл
                if root.tag != '{http://www.gribuser.ru/xml/fictionbook/2.0}FictionBook':
                    logger.error("Файл не является валидным FB2")
                    return False
                
            except ET.ParseError as e:
                logger.error(f"Файл не является валидным XML: {e}")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Ошибка валидации FB2 файла {file_path}: {e}")
            return False

# Глобальный экземпляр парсера
fb2_parser = FB2Parser()

def parse_fb2_file(file_path: str) -> Dict[str, Any]:
    """Функция-обертка для парсинга FB2 файла"""
    return fb2_parser.parse_file(file_path)

def validate_fb2_file(file_path: str) -> bool:
    """Функция-обертка для валидации FB2 файла"""
    return fb2_parser.validate_file(file_path)
