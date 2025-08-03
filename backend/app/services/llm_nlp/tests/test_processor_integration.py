"""
Тесты для проверки интеграции процессора с системой мониторинга
"""

import unittest
import asyncio
import os
import tempfile
from datetime import datetime
from unittest.mock import Mock, patch

# Добавляем путь к проекту
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from backend.app.services.llm_nlp.core.processor import Perfect100NLPProcessor
from backend.app.services.llm_nlp.monitoring import get_metrics_collector


class TestProcessorIntegration(unittest.TestCase):
    """Тесты для проверки интеграции процессора с системой мониторинга"""
    
    def setUp(self):
        """Настройка перед каждым тестом"""
        # Создаем мок для ai_router
        self.mock_ai_router = Mock()
        
        # Настраиваем возвращаемое значение для route_request
        self.mock_ai_router.route_request = Mock(
            return_value={
                "success": True,
                "data": {
                    "model": "gpt-3.5-turbo",
                    "provider": "openai",
                    "result": "test result"
                }
            }
        )
        
        # Создаем процессор с моком
        self.processor = Perfect100NLPProcessor(self.mock_ai_router)
        
        # Очищаем метрики перед каждым тестом
        get_metrics_collector().reset_metrics()
    
    def test_export_llm_statistics_after_processing(self):
        """Тест экспорта статистики LLM после обработки текста"""
        # Создаем временный файл для отчета
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            temp_filename = f.name
        
        try:
            # Проверяем, что метод экспорта существует
            self.assertTrue(hasattr(get_metrics_collector(), 'export_llm_statistics_to_file'))
            
            # Добавляем тестовые метрики
            get_metrics_collector().track_llm_request_start("test_req_1", "gpt-3.5-turbo", "openai", "test")
            get_metrics_collector().track_llm_request_end("test_req_1", True)
            
            # Экспортируем статистику
            get_metrics_collector().export_llm_statistics_to_file(temp_filename)
            
            # Проверяем, что файл создан
            self.assertTrue(os.path.exists(temp_filename))
            
            # Проверяем содержимое файла
            with open(temp_filename, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Проверяем наличие ключевых элементов в отчете
            self.assertIn("ОТЧЕТ ПО СТАТИСТИКЕ LLM ЗАПРОСОВ", content)
            self.assertIn("ОБЩАЯ СТАТИСТИКА", content)
            self.assertIn("СТАТИСТИКА ПО ПРОВАЙДЕРАМ", content)
            self.assertIn("СТАТИСТИКА ПО МОДЕЛЯМ", content)
            self.assertIn("ДЕТАЛЬНАЯ ИНФОРМАЦИЯ ПО ЗАПРОСАМ", content)
            
        finally:
            # Удаляем временный файл
            if os.path.exists(temp_filename):
                os.unlink(temp_filename)


if __name__ == '__main__':
    unittest.main()
