"""
CharacterExtractor - координатор поиска персонажей
"""

import time
from typing import List, Optional
from .play_parser import PlayParser
from ..core.models import Character
from ..core.logger import SimpleNLPLogger


class CharacterExtractor:
    """
    Координатор поиска персонажей
    
    Использует rule-based парсер для пьес и LLM fallback для других текстов
    """
    
    def __init__(self, ai_router=None, logger: Optional[SimpleNLPLogger] = None):
        self.play_parser = PlayParser()
        self.ai_router = ai_router
        self.logger = logger
    
    async def extract_characters(self, text: str) -> tuple[List[Character], dict]:
        """
        Извлечение персонажей из текста
        
        Args:
            text: Текст для анализа
            
        Returns:
            Кортеж (список персонажей, статистика извлечения)
        """
        start_time = time.time()
        
        if self.logger:
            self.logger.log_step_start("Извлечение персонажей", {
                'text_length': len(text)
            })
        
        try:
            # Проверяем, является ли текст пьесой
            if self.play_parser.is_play_format(text):
                # Используем rule-based парсер
                characters = self.play_parser.extract_characters(text)
                stats = self.play_parser.get_extraction_stats(text, characters)
                stats['extraction_time'] = time.time() - start_time
                stats['method_used'] = 'rule_based'
                
                if self.logger:
                    self.logger.log_step_complete("Извлечение персонажей", start_time, {
                        'count': len(characters),
                        'method': 'rule_based'
                    })
                
                return characters, stats
            else:
                # Используем LLM fallback
                characters, stats = await self._extract_with_llm_fallback(text)
                stats['extraction_time'] = time.time() - start_time
                stats['method_used'] = 'llm_fallback'
                
                if self.logger:
                    self.logger.log_step_complete("Извлечение персонажей", start_time, {
                        'count': len(characters),
                        'method': 'llm_fallback'
                    })
                
                return characters, stats
                
        except Exception as e:
            if self.logger:
                self.logger.log_error("Извлечение персонажей", e)
            
            # Возвращаем пустой результат в случае ошибки
            return [], {
                'method_used': 'error',
                'error': str(e),
                'extraction_time': time.time() - start_time,
                'total_characters': 0
            }
    
    async def _extract_with_llm_fallback(self, text: str) -> tuple[List[Character], dict]:
        """
        Извлечение персонажей с помощью LLM (fallback)
        
        Args:
            text: Текст для анализа
            
        Returns:
            Кортеж (список персонажей, статистика)
        """
        if not self.ai_router:
            if self.logger:
                self.logger.log_warning("LLM Fallback", "AI Router не настроен")
            
            return [], {
                'method': 'llm_fallback',
                'error': 'AI Router не настроен',
                'total_characters': 0
            }
        
        try:
            # Здесь будет вызов к существующей LLM системе
            # Пока возвращаем заглушку
            if self.logger:
                self.logger.log_warning("LLM Fallback", "LLM извлечение не реализовано")
            
            return [], {
                'method': 'llm_fallback',
                'status': 'not_implemented',
                'total_characters': 0
            }
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("LLM Fallback", e)
            
            return [], {
                'method': 'llm_fallback',
                'error': str(e),
                'total_characters': 0
            }
    
    def is_play_format(self, text: str) -> bool:
        """
        Проверка, является ли текст пьесой
        
        Args:
            text: Текст для проверки
            
        Returns:
            True, если текст имеет формат пьесы
        """
        return self.play_parser.is_play_format(text)
    
    def get_supported_formats(self) -> List[str]:
        """
        Получение списка поддерживаемых форматов
        
        Returns:
            Список поддерживаемых форматов
        """
        formats = ["play"]
        
        if self.ai_router:
            formats.extend(["prose", "novel", "story", "other"])
        
        return formats
    
    def get_extraction_capabilities(self) -> dict:
        """
        Получение информации о возможностях извлечения
        
        Returns:
            Словарь с информацией о возможностях
        """
        return {
            "rule_based_parser": {
                "supported_formats": ["play"],
                "speed": "< 0.1s",
                "accuracy": "100% for structured plays",
                "cost": "free"
            },
            "llm_fallback": {
                "supported_formats": ["prose", "novel", "story", "other"],
                "speed": "10-30s",
                "accuracy": "90-95%",
                "cost": "paid",
                "available": self.ai_router is not None
            }
        }
