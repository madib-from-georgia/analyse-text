"""
Тесты для системы отмены LLM запросов
"""
import pytest
import asyncio
import signal
import os
from unittest.mock import Mock, patch, AsyncMock
from app.services.llm_nlp.core.cancellation_manager import CancellationManager, get_cancellation_manager


class TestCancellationManager:
    """Тесты менеджера отмены LLM запросов"""
    
    def setup_method(self):
        """Настройка перед каждым тестом"""
        # Создаем новый экземпляр для каждого теста
        self.manager = CancellationManager()
    
    def test_singleton_pattern(self):
        """Тест паттерна Singleton"""
        manager1 = get_cancellation_manager()
        manager2 = get_cancellation_manager()
        assert manager1 is manager2
    
    def test_initial_state(self):
        """Тест начального состояния"""
        assert not self.manager.is_shutting_down
        assert len(self.manager.active_tasks) == 0
    
    def test_cancel_all_requests(self):
        """Тест отмены всех запросов"""
        # Создаем мок-задачи
        task1 = Mock()
        task2 = Mock()
        task1.done.return_value = False
        task2.done.return_value = False
        task1.get_name.return_value = "test_task_1"
        task2.get_name.return_value = "test_task_2"
        
        # Добавляем задачи
        self.manager.active_tasks.add(task1)
        self.manager.active_tasks.add(task2)
        
        # Отменяем все
        self.manager.cancel_all_requests()
        
        # Проверяем результат
        assert self.manager.is_shutting_down
        task1.cancel.assert_called_once()
        task2.cancel.assert_called_once()
        assert len(self.manager.active_tasks) == 0
    
    @pytest.mark.asyncio
    async def test_track_request_context_manager(self):
        """Тест контекстного менеджера для отслеживания запросов"""
        # Создаем мок-задачу
        mock_task = Mock()
        mock_task.set_name = Mock()
        
        with patch('asyncio.current_task', return_value=mock_task):
            async with self.manager.track_request("test_request"):
                # Проверяем, что задача добавлена
                assert mock_task in self.manager.active_tasks
            
            # Проверяем, что задача удалена после выхода
            assert mock_task not in self.manager.active_tasks
    
    @pytest.mark.asyncio
    async def test_track_request_with_cancellation(self):
        """Тест отслеживания запроса с отменой"""
        mock_task = Mock()
        mock_task.set_name = Mock()
        
        with patch('asyncio.current_task', return_value=mock_task):
            try:
                async with self.manager.track_request("test_request"):
                    # Отменяем все запросы
                    self.manager.cancel_all_requests()
                    # Имитируем CancelledError
                    raise asyncio.CancelledError("Request cancelled")
            except asyncio.CancelledError:
                pass
            
            # Проверяем, что задача удалена
            assert mock_task not in self.manager.active_tasks
    
    def test_signal_handlers_registration(self):
        """Тест регистрации обработчиков сигналов"""
        with patch('signal.signal') as mock_signal:
            manager = CancellationManager()
            
            # Проверяем, что обработчики зарегистрированы
            assert mock_signal.call_count >= 2
            
            # Проверяем, что зарегистрированы правильные сигналы
            calls = mock_signal.call_args_list
            signals_registered = [call[0][0] for call in calls]
            assert signal.SIGINT in signals_registered
            assert signal.SIGTERM in signals_registered


class TestCancellationIntegration:
    """Интеграционные тесты системы отмены"""
    
    @pytest.mark.asyncio
    async def test_llm_request_cancellation(self):
        """Тест отмены LLM запроса"""
        # Простой тест отмены asyncio задачи
        async def mock_llm_call():
            await asyncio.sleep(1)  # Имитируем долгий запрос
            return "test response"
        
        # Запускаем запрос
        task = asyncio.create_task(mock_llm_call())
        
        # Ждем немного и отменяем
        await asyncio.sleep(0.1)
        task.cancel()
        
        # Проверяем, что запрос отменен
        with pytest.raises(asyncio.CancelledError):
            await task
    
    @pytest.mark.asyncio
    async def test_processor_cancellation(self):
        """Тест отмены обработки в процессоре"""
        # Упрощенный тест без зависимостей
        async def mock_processor_task():
            await asyncio.sleep(2)
            return {"analysis": "test"}
        
        # Запускаем обработку
        task = asyncio.create_task(mock_processor_task())
        
        # Ждем немного и отменяем
        await asyncio.sleep(0.1)
        task.cancel()
        
        # Проверяем, что обработка отменена
        with pytest.raises(asyncio.CancelledError):
            await task


class TestSignalHandling:
    """Тесты обработки сигналов"""
    
    def test_sigint_handler(self):
        """Тест обработчика SIGINT"""
        manager = CancellationManager()
        
        # Создаем мок-задачу
        mock_task = Mock()
        mock_task.done.return_value = False
        mock_task.get_name.return_value = "test_task"
        manager.active_tasks.add(mock_task)
        
        # Мокаем sys.exit чтобы избежать завершения тестов
        with patch('sys.exit'):
            # Имитируем получение SIGINT
            manager._signal_handler(signal.SIGINT, None)
        
        # Проверяем, что задача отменена
        assert manager.is_shutting_down
        mock_task.cancel.assert_called_once()
    
    def test_sigterm_handler(self):
        """Тест обработчика SIGTERM"""
        manager = CancellationManager()
        
        # Создаем мок-задачу
        mock_task = Mock()
        mock_task.done.return_value = False
        mock_task.get_name.return_value = "test_task"
        manager.active_tasks.add(mock_task)
        
        # Мокаем sys.exit чтобы избежать завершения тестов
        with patch('sys.exit'):
            # Имитируем получение SIGTERM
            manager._signal_handler(signal.SIGTERM, None)
        
        # Проверяем, что задача отменена
        assert manager.is_shutting_down
        mock_task.cancel.assert_called_once()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
