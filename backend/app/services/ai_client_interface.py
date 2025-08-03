"""
Абстрактный интерфейс для AI клиентов
"""

from abc import ABC, abstractmethod
from typing import Dict, Any

class AIClientInterface(ABC):
    """Абстрактный интерфейс для AI клиентов"""
    
    @abstractmethod
    async def analyze_character(self, character_name: str, character_context: str, analysis_type: str) -> Dict[str, Any]:
        """
        Анализ персонажа
        
        Args:
            character_name: Имя персонажа
            character_context: Контекст для анализа
            analysis_type: Тип анализа
            
        Returns:
            Словарь с результатами анализа
        """
        pass
    
    @abstractmethod
    async def test_connection(self) -> Dict[str, Any]:
        """
        Тестирование подключения к API
        
        Returns:
            Словарь с результатами тестирования
        """
        pass
