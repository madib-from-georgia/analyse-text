"""
Модуль для улучшенного форматирования логов с блочной структурой
"""

import logging
import sys
from typing import Optional, Dict, Any
from datetime import datetime
import json
import os

class BlockLogFormatter(logging.Formatter):
    """Кастомный форматтер логов с блочной структурой"""
    
    # Цвета для терминала
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
        'RESET': '\033[0m'        # Reset
    }
    
    # Стили для разных типов блоков
    BLOCK_STYLES = {
        'header': {'char': '=', 'length': 80, 'color': '\033[1;34m'},      # Bold Blue
        'subheader': {'char': '-', 'length': 60, 'color': '\033[1;36m'},   # Bold Cyan
        'section': {'char': '─', 'length': 70, 'color': '\033[1;37m'},     # Bold White
        'process': {'char': '·', 'length': 50, 'color': '\033[1;32m'},     # Bold Green
    }
    
    def __init__(self, use_colors: bool = True):
        super().__init__()
        self.use_colors = use_colors
        self.active_blocks = []  # Стек активных блоков
    
    def format(self, record: logging.LogRecord) -> str:
        """Форматирование лог записи"""
        # Получаем базовое форматирование
        log_message = super().format(record)
        
        # Добавляем цвета если включены
        if self.use_colors and record.levelname in self.COLORS:
            color = self.COLORS[record.levelname]
            reset = self.COLORS['RESET']
            log_message = f"{color}{log_message}{reset}"
        
        # Добавляем отступы для активных блоков
        indent = "  " * len(self.active_blocks)
        if indent:
            log_message = f"{indent}{log_message}"
        
        return log_message
    
    def start_block(self, title: str, block_type: str = 'section') -> str:
        """Начало блока логов"""
        style = self.BLOCK_STYLES.get(block_type, self.BLOCK_STYLES['section'])
        color = style['color'] if self.use_colors else ''
        reset = self.COLORS['RESET'] if self.use_colors else ''
        
        # Создаем заголовок блока
        timestamp = datetime.now().strftime("%H:%M:%S")
        block_header = f"[{timestamp}] {title}"
        
        # Центрируем заголовок в блоке
        available_width = style['length'] - 4  # Учитываем скобки и пробелы
        if len(block_header) > available_width:
            block_header = block_header[:available_width-3] + "..."
        
        padding = (available_width - len(block_header)) // 2
        formatted_header = f"[ {block_header} ]"
        
        # Создаем визуальный разделитель
        separator = f"{color}{style['char'] * style['length']}{reset}"
        centered_header = f"{color}{style['char'] * padding}{reset}{formatted_header}{color}{style['char'] * (style['length'] - padding - len(formatted_header))}{reset}"
        
        # Добавляем блок в стек
        self.active_blocks.append({
            'title': title,
            'type': block_type,
            'start_time': datetime.now()
        })
        
        return f"{separator}\n{centered_header}\n{separator}"
    
    def end_block(self) -> str:
        """Завершение блока логов"""
        if not self.active_blocks:
            return ""
        
        # Удаляем блок из стека
        finished_block = self.active_blocks.pop()
        
        # Вычисляем время выполнения блока
        duration = datetime.now() - finished_block['start_time']
        duration_str = f"({duration.total_seconds():.2f}s)"
        
        style = self.BLOCK_STYLES.get(finished_block['type'], self.BLOCK_STYLES['section'])
        color = style['color'] if self.use_colors else ''
        reset = self.COLORS['RESET'] if self.use_colors else ''
        
        # Создаем закрывающий разделитель с информацией о времени
        end_text = f"Завершено: {finished_block['title']} {duration_str}"
        available_width = style['length'] - 2  # Учитываем пробелы
        if len(end_text) > available_width:
            end_text = end_text[:available_width-3] + "..."
        
        padding = (available_width - len(end_text)) // 2
        formatted_footer = f" {end_text} "
        
        separator = f"{color}{style['char'] * padding}{reset}{formatted_footer}{color}{style['char'] * (style['length'] - padding - len(formatted_footer))}{reset}"
        closing_separator = f"{color}{'_' * style['length']}{reset}"
        
        return f"{separator}\n{closing_separator}"

def setup_enhanced_logging(level: int = logging.INFO, use_colors: bool = True) -> logging.Logger:
    """Настройка улучшенного логирования для приложения"""
    
    # Создаем форматтер
    formatter = BlockLogFormatter(use_colors=use_colors)
    
    # Настраиваем root логгер
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    
    # Очищаем существующие handlers
    root_logger.handlers.clear()
    
    # Создаем handler для stdout
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    root_logger.addHandler(handler)
    
    return root_logger

def log_block_start(logger: logging.Logger, title: str, block_type: str = 'section'):
    """Начало блока логов"""
    # Для лучшей читаемости
    logger.info("")
    logger.info("")
    if logger.handlers and hasattr(logger.handlers[0].formatter, 'start_block'):
        block_header = logger.handlers[0].formatter.start_block(title, block_type)
        logger.info(block_header)
    else:
        logger.info(f"=== {title} ===")

def log_block_end(logger: logging.Logger):
    """Завершение блока логов"""
    if logger.handlers and hasattr(logger.handlers[0].formatter, 'end_block'):
        block_footer = logger.handlers[0].formatter.end_block()
        if block_footer:
            logger.info(block_footer)
    else:
        logger.info("_" * 80)
    logger.info("")

# Глобальные функции для удобного использования
def start_processing_block(logger: logging.Logger, process_name: str):
    """Начало блока обработки"""
    log_block_start(logger, f"🚀 НАЧИНАЕМ: {process_name}", 'header')

def end_processing_block(logger: logging.Logger, process_name: str):
    """Завершение блока обработки"""
    # log_block_end(logger)

def start_analysis_block(logger: logging.Logger, analysis_name: str):
    """Начало блока анализа"""
    log_block_start(logger, f"🔍 АНАЛИЗ: {analysis_name}", 'section')

def end_analysis_block(logger: logging.Logger, analysis_name: str):
    """Завершение блока анализа"""
    # log_block_end(logger)

def start_phase_block(logger: logging.Logger, phase_name: str):
    """Начало блока фазы обработки"""
    log_block_start(logger, f"⚡ ФАЗА: {phase_name}", 'subheader')

def end_phase_block(logger: logging.Logger, phase_name: str):
    """Завершение блока фазы обработки"""
    # log_block_end(logger)

def log_step(logger: logging.Logger, message: str):
    """Логирование шага обработки"""
    logger.info(f"    {message}")

def log_error(logger: logging.Logger, message: str):
    """Логирование ошибки"""
    logger.error(f"    {message}")

def log_warning(logger: logging.Logger, message: str):
    """Логирование предупреждения"""
    logger.warning(f"    {message}")

def log_success(logger: logging.Logger, message: str):
    """Логирование успешного завершения"""
    logger.info(f"    {message}")

def log_info(logger: logging.Logger, message: str):
    """Логирование информационного сообщения"""
    logger.info(f"    {message}")

def save_llm_interaction(prompt: str, response: Dict[str, Any], analysis_type: str, character_name: str):
    """Сохранение промпта и ответа LLM в отдельные файлы"""
    try:
        # Создаем уникальное имя файла с временной меткой
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        safe_character_name = "".join(c for c in character_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_analysis_type = "".join(c for c in analysis_type if c.isalnum() or c in ('-', '_'))
        
        # Получаем абсолютный путь к корню проекта через текущую рабочую директорию
        # Предполагаем, что скрипт запускается из корня проекта
        project_root = os.getcwd()
        # Путь к папке reports/temp
        temp_dir = os.path.join(project_root, "reports", "temp")
        
        # Создаем логгер для этой функции
        logger = logging.getLogger(__name__)
        logger.info(f"Путь к корню проекта: {project_root}")
        logger.info(f"Путь к папке temp: {temp_dir}")
        
        # Проверяем и создаем папку reports/temp если она не существует
        if not os.path.exists(temp_dir):
            logger.info(f"Создаем папку: {temp_dir}")
            os.makedirs(temp_dir)
        else:
            logger.info(f"Папка уже существует: {temp_dir}")
        
        # Имя файла для промпта
        prompt_filename = f"{temp_dir}/prompt_{timestamp}_{safe_character_name}_{safe_analysis_type}.txt"
        # Имя файла для ответа
        response_filename = f"{temp_dir}/response_{timestamp}_{safe_character_name}_{safe_analysis_type}.json"
        
        # Сохраняем промпт в текстовый файл
        with open(prompt_filename, 'w', encoding='utf-8') as f:
            f.write(prompt)
        
        # Сохраняем ответ в JSON файл
        with open(response_filename, 'w', encoding='utf-8') as f:
            json.dump(response, f, ensure_ascii=False, indent=2)
            
        # Создаем логгер для этой функции
        logger.info(f"Сохранены файлы для персонажа '{character_name}', тип анализа: '{analysis_type}'")
        logger.info(f"  Промпт: {prompt_filename}")
        logger.info(f"  Ответ: {response_filename}")
            
    except Exception as e:
        # Создаем логгер для этой функции
        logger = logging.getLogger(__name__)
        logger.error(f"Ошибка при сохранении взаимодействия с LLM: {e}")
        import traceback
        logger.error(f"Трассировка стека: {traceback.format_exc()}")
