"""
Фабрика AI клиентов
"""

from typing import Dict, Type
from .ai_client_interface import AIClientInterface
from .yandex_gpt import YandexGPTClient
from .claude import ClaudeClient

class AIClientFactory:
    """Фабрика AI клиентов"""
    
    _clients: Dict[str, Type[AIClientInterface]] = {
        "yandex_gpt": YandexGPTClient,
        "claude": ClaudeClient,
    }
    
    @classmethod
    def create_client(cls, provider: str) -> AIClientInterface:
        """
        Создание клиента для указанного провайдера
        
        Args:
            provider: Название провайдера (yandex_gpt, claude)
            
        Returns:
            Экземпляр клиента, реализующего AIClientInterface
            
        Raises:
            ValueError: Если провайдер не поддерживается
        """
        if provider not in cls._clients:
            raise ValueError(f"Неизвестный AI провайдер: {provider}")
        
        client_class = cls._clients[provider]
        return client_class()
    
    @classmethod
    def register_client(cls, provider: str, client_class: Type[AIClientInterface]):
        """
        Регистрация нового клиента
        
        Args:
            provider: Название провайдера
            client_class: Класс клиента, реализующий AIClientInterface
        """
        cls._clients[provider] = client_class
    
    @classmethod
    def get_available_providers(cls) -> list:
        """
        Получение списка доступных провайдеров
        
        Returns:
            Список названий доступных провайдеров
        """
        return list(cls._clients.keys())
