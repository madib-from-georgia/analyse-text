"""
Тесты для сборщика метрик MetricsCollector
"""

import unittest
import asyncio
from datetime import datetime, timedelta
from backend.app.services.llm_nlp.monitoring.metrics_collector import MetricsCollector, LLMRequestMetrics, ProcessingMetrics
from backend.app.services.llm_nlp.core.models import QualityMetrics, Perfect100NLPResult, ProcessingStats


class TestMetricsCollector(unittest.TestCase):
    """Тесты для сборщика метрик"""
    
    def setUp(self):
        """Настройка перед каждым тестом"""
        self.collector = MetricsCollector()
    
    def test_initialization(self):
        """Тест инициализации сборщика метрик"""
        self.assertIsInstance(self.collector.metrics_history, list)
        self.assertIsInstance(self.collector.current_session_metrics, dict)
        self.assertIsInstance(self.collector.llm_request_history, list)
        self.assertIsInstance(self.collector.llm_model_stats, dict)
        self.assertIsInstance(self.collector.llm_provider_stats, dict)
        
        # Проверяем агрегированные метрики
        self.assertIn('total_requests', self.collector.aggregated_metrics)
        self.assertIn('successful_requests', self.collector.aggregated_metrics)
        self.assertIn('total_llm_requests', self.collector.aggregated_metrics)
        
        # Проверяем метрики слоев
        expected_layers = ['structural', 'semantic', 'character', 'contextual', 'relational']
        for layer in expected_layers:
            self.assertIn(layer, self.collector.layer_metrics)
        
        # Проверяем метрики качества
        self.assertIn('character_accuracy_avg', self.collector.quality_metrics)
        self.assertIn('overall_accuracy_avg', self.collector.quality_metrics)
    
    def test_start_request_tracking(self):
        """Тест начала отслеживания запроса"""
        request_id = "test_request_1"
        text_length = 100
        
        self.collector.start_request_tracking(request_id, text_length)
        
        # Проверяем, что запрос добавлен в текущие сессии
        self.assertIn(request_id, self.collector.current_session_metrics)
        session_metrics = self.collector.current_session_metrics[request_id]
        self.assertEqual(session_metrics['text_length'], text_length)
        self.assertIn('start_time', session_metrics)
        self.assertEqual(session_metrics['llm_requests'], 0)
        
        # Проверяем, что текущий запрос установлен
        self.assertEqual(self.collector.current_request_id, request_id)
        self.assertIsNotNone(self.collector.current_request_start_time)
    
    def test_track_layer_processing(self):
        """Тест отслеживания обработки слоя"""
        request_id = "test_request_1"
        text_length = 100
        
        # Начинаем отслеживание запроса
        self.collector.start_request_tracking(request_id, text_length)
        
        # Отслеживаем обработку слоя
        layer_name = "structural"
        processing_time = 0.5
        quality_score = 0.95
        
        self.collector.track_layer_processing(layer_name, processing_time, quality_score)
        
        # Проверяем, что метрики слоя обновлены
        session_metrics = self.collector.current_session_metrics[request_id]
        self.assertIn(layer_name, session_metrics['layer_times'])
        self.assertEqual(session_metrics['layer_times'][layer_name], processing_time)
        self.assertIn(layer_name, session_metrics['quality_scores'])
        self.assertEqual(session_metrics['quality_scores'][layer_name], quality_score)
        
        # Проверяем агрегированные метрики слоя
        layer_stats = self.collector.layer_metrics[layer_name]
        self.assertEqual(layer_stats['total_time'], processing_time)
        self.assertEqual(layer_stats['count'], 1)
        self.assertEqual(layer_stats['avg_quality'], quality_score)
    
    def test_track_llm_request_start_end(self):
        """Тест отслеживания LLM запроса"""
        request_id = "test_llm_request_1"
        
        # Начинаем отслеживание LLM запроса
        model_name = "gpt-3.5-turbo"
        provider = "openai"
        request_type = "nlp_layer_processing"
        
        self.collector.track_llm_request_start(request_id, model_name, provider, request_type)
        
        # Проверяем, что запрос добавлен в текущие сессии
        self.assertIn(request_id, self.collector.current_session_metrics)
        session_metrics = self.collector.current_session_metrics[request_id]
        self.assertIn('llm_requests_details', session_metrics)
        self.assertEqual(len(session_metrics['llm_requests_details']), 1)
        
        llm_request = session_metrics['llm_requests_details'][0]
        self.assertEqual(llm_request['request_id'], request_id)
        self.assertEqual(llm_request['model_name'], model_name)
        self.assertEqual(llm_request['provider'], provider)
        self.assertEqual(llm_request['request_type'], request_type)
        self.assertIn('start_time', llm_request)
        self.assertNotIn('end_time', llm_request)
        
        # Завершаем отслеживание LLM запроса
        success = True
        processing_time = 1.5
        
        # Имитируем время обработки
        import time
        time.sleep(0.01)  # Небольшая задержка для имитации обработки
        
        self.collector.track_llm_request_end(request_id, success)
        
        # Проверяем, что запрос завершен
        session_metrics = self.collector.current_session_metrics[request_id]
        llm_request = session_metrics['llm_requests_details'][0]
        self.assertIn('end_time', llm_request)
        self.assertIn('processing_time', llm_request)
        self.assertTrue(llm_request['success'])
        
        # Проверяем, что метрики добавлены в историю
        self.assertGreater(len(self.collector.llm_request_history), 0)
        last_request = self.collector.llm_request_history[-1]
        self.assertIsInstance(last_request, LLMRequestMetrics)
        self.assertEqual(last_request.request_id, request_id)
        self.assertEqual(last_request.model_name, model_name)
        self.assertEqual(last_request.provider, provider)
        self.assertEqual(last_request.success, success)
    
    def test_update_llm_request_model_info(self):
        """Тест обновления информации о модели и провайдере"""
        request_id = "test_llm_request_1"
        
        # Начинаем отслеживание LLM запроса с неизвестной моделью
        self.collector.track_llm_request_start(request_id, "unknown", "unknown", "test")
        
        # Проверяем начальные значения
        session_metrics = self.collector.current_session_metrics[request_id]
        llm_request = session_metrics['llm_requests_details'][0]
        self.assertEqual(llm_request['model_name'], "unknown")
        self.assertEqual(llm_request['provider'], "unknown")
        
        # Обновляем информацию о модели и провайдере
        new_model_name = "gpt-4"
        new_provider = "openai"
        self.collector.update_llm_request_model_info(request_id, new_model_name, new_provider)
        
        # Проверяем, что информация обновлена
        session_metrics = self.collector.current_session_metrics[request_id]
        llm_request = session_metrics['llm_requests_details'][0]
        self.assertEqual(llm_request['model_name'], new_model_name)
        self.assertEqual(llm_request['provider'], new_provider)
        
        # Завершаем отслеживание и проверяем, что информация сохранена в истории
        self.collector.track_llm_request_end(request_id, True)
        
        last_request = self.collector.llm_request_history[-1]
        self.assertEqual(last_request.model_name, new_model_name)
        self.assertEqual(last_request.provider, new_provider)
    
    def test_get_llm_statistics(self):
        """Тест получения статистики по LLM"""
        # Добавляем несколько тестовых запросов
        requests_data = [
            ("req1", "gpt-3.5-turbo", "openai", True, 1.0),
            ("req2", "gpt-3.5-turbo", "openai", True, 1.2),
            ("req3", "gpt-4", "openai", False, 0.8),
            ("req4", "claude-2", "anthropic", True, 2.0),
        ]
        
        for request_id, model_name, provider, success, processing_time in requests_data:
            self.collector.track_llm_request_start(request_id, model_name, provider, "test")
            # Имитируем время обработки
            import time
            time.sleep(0.001)
            self.collector.track_llm_request_end(request_id, success)
            
            # Обновляем время обработки вручную для тестирования
            if self.collector.llm_request_history:
                self.collector.llm_request_history[-1].processing_time = processing_time
        
        # Получаем статистику
        stats = self.collector.get_llm_statistics()
        
        # Проверяем структуру статистики
        self.assertIn('model_statistics', stats)
        self.assertIn('provider_statistics', stats)
        self.assertIn('total_llm_requests', stats)
        self.assertIn('successful_llm_requests', stats)
        self.assertIn('failed_llm_requests', stats)
        self.assertIn('overall_success_rate', stats)
        
        # Проверяем статистику по моделям
        model_stats = stats['model_statistics']
        self.assertIn('openai/gpt-3.5-turbo', model_stats)
        self.assertIn('openai/gpt-4', model_stats)
        self.assertIn('anthropic/claude-2', model_stats)
        
        # Проверяем статистику для gpt-3.5-turbo
        gpt35_stats = model_stats['openai/gpt-3.5-turbo']
        self.assertEqual(gpt35_stats['total_requests'], 2)
        self.assertEqual(gpt35_stats['successful_requests'], 2)
        self.assertEqual(gpt35_stats['failed_requests'], 0)
        self.assertEqual(gpt35_stats['success_rate'], 1.0)
        
        # Проверяем статистику для gpt-4
        gpt4_stats = model_stats['openai/gpt-4']
        self.assertEqual(gpt4_stats['total_requests'], 1)
        self.assertEqual(gpt4_stats['successful_requests'], 0)
        self.assertEqual(gpt4_stats['failed_requests'], 1)
        self.assertEqual(gpt4_stats['success_rate'], 0.0)
        
        # Проверяем статистику по провайдерам
        provider_stats = stats['provider_statistics']
        self.assertIn('openai', provider_stats)
        self.assertIn('anthropic', provider_stats)
        
        # Проверяем статистику для openai
        openai_stats = provider_stats['openai']
        self.assertEqual(openai_stats['total_requests'], 3)
        self.assertEqual(openai_stats['successful_requests'], 2)
        self.assertEqual(openai_stats['failed_requests'], 1)
        
        # Проверяем общую статистику
        self.assertEqual(stats['total_llm_requests'], 4)
        self.assertEqual(stats['successful_llm_requests'], 3)
        self.assertEqual(stats['failed_llm_requests'], 1)
        self.assertEqual(stats['overall_success_rate'], 0.75)
    
    def test_get_detailed_llm_requests(self):
        """Тест получения детальной информации по LLM запросам"""
        # Добавляем тестовые запросы
        self.collector.track_llm_request_start("req1", "gpt-3.5-turbo", "openai", "test1")
        import time
        time.sleep(0.001)
        self.collector.track_llm_request_end("req1", True)
        
        self.collector.track_llm_request_start("req2", "gpt-4", "openai", "test2")
        time.sleep(0.001)
        self.collector.track_llm_request_end("req2", False, "Timeout error")
        
        # Получаем детальную информацию
        detailed_requests = self.collector.get_detailed_llm_requests()
        
        # Проверяем структуру
        self.assertIsInstance(detailed_requests, list)
        self.assertEqual(len(detailed_requests), 2)
        
        # Проверяем поля каждого запроса
        for request in detailed_requests:
            self.assertIn('request_id', request)
            self.assertIn('timestamp', request)
            self.assertIn('model_name', request)
            self.assertIn('provider', request)
            self.assertIn('processing_time', request)
            self.assertIn('success', request)
            self.assertIn('error_message', request)
            self.assertIn('request_type', request)
        
        # Проверяем сортировку (новые запросы первые)
        self.assertEqual(detailed_requests[0]['request_id'], 'req2')
        self.assertEqual(detailed_requests[1]['request_id'], 'req1')
    
    def test_finish_request_tracking(self):
        """Тест завершения отслеживания запроса"""
        request_id = "test_request_1"
        text_length = 150
        
        # Начинаем отслеживание
        self.collector.start_request_tracking(request_id, text_length)
        
        # Добавляем метрики обработки слоев
        self.collector.track_layer_processing("structural", 0.5, 0.9)
        self.collector.track_layer_processing("semantic", 0.8, 0.85)
        
        # Добавляем LLM запросы
        self.collector.track_llm_request_start("llm_req_1", "gpt-3.5-turbo", "openai", "test")
        import time
        time.sleep(0.001)
        self.collector.track_llm_request_end("llm_req_1", True)
        
        # Создаем тестовый результат
        quality_metrics = QualityMetrics(
            character_accuracy=1.0,
            speech_attribution_accuracy=0.95,
            structural_accuracy=0.9,
            semantic_accuracy=0.85,
            contextual_accuracy=0.8,
            relational_accuracy=0.75,
            overall_score=0.88
        )
        
        processing_stats = ProcessingStats(
            total_requests=1,
            processing_time=2.0
        )
        
        result = Perfect100NLPResult(
            structural_result={},
            semantic_result={},
            character_result={},
            contextual_result={},
            relational_result={},
            characters=[],
            speech_attribution=[],
            emotional_markup=[],
            context_markup=[],
            quality_metrics=quality_metrics,
            processing_stats=processing_stats,
            text_length=text_length,
            meets_100_percent_requirement=True
        )
        
        # Завершаем отслеживание
        self.collector.finish_request_tracking(True, result)
        
        # Проверяем, что запрос удален из текущих сессий
        self.assertNotIn(request_id, self.collector.current_session_metrics)
        self.assertIsNone(self.collector.current_request_id)
        self.assertIsNone(self.collector.current_request_start_time)
        
        # Проверяем, что метрики добавлены в историю
        self.assertGreater(len(self.collector.metrics_history), 0)
        last_metrics = self.collector.metrics_history[-1]
        self.assertIsInstance(last_metrics, ProcessingMetrics)
        self.assertEqual(last_metrics.request_id, request_id)
        self.assertEqual(last_metrics.text_length, text_length)
        self.assertTrue(last_metrics.success)
        
        # Проверяем обновление агрегированных метрик
        self.assertEqual(self.collector.aggregated_metrics['total_requests'], 1)
        self.assertEqual(self.collector.aggregated_metrics['successful_requests'], 1)
        
        # Проверяем обновление метрик качества
        self.assertEqual(self.collector.quality_metrics['character_accuracy_avg'], 1.0)
        self.assertEqual(self.collector.quality_metrics['overall_accuracy_avg'], 0.88)

    def test_export_llm_statistics_to_file(self):
        """Тест экспорта статистики LLM в файл"""
        import os
        import tempfile
        
        # Добавляем тестовые запросы
        self.collector.track_llm_request_start("req1", "gpt-3.5-turbo", "openai", "test1")
        import time
        time.sleep(0.001)
        self.collector.track_llm_request_end("req1", True)
        
        self.collector.track_llm_request_start("req2", "gpt-4", "openai", "test2")
        time.sleep(0.001)
        self.collector.track_llm_request_end("req2", False, "Timeout error")
        
        # Создаем временный файл для теста
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            temp_filename = f.name
        
        try:
            # Экспортируем статистику
            self.collector.export_llm_statistics_to_file(temp_filename)
            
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
            self.assertIn("gpt-3.5-turbo", content)
            self.assertIn("gpt-4", content)
            self.assertIn("openai", content)
            
        finally:
            # Удаляем временный файл
            if os.path.exists(temp_filename):
                os.unlink(temp_filename)


if __name__ == '__main__':
    unittest.main()
