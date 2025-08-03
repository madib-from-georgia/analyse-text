"""
Демонстрационный скрипт для экспорта статистики LLM в файл
"""

# Этот скрипт демонстрирует использование метода export_llm_statistics_to_file
# без необходимости импортировать все зависимости проекта

import sys
import os

# Добавляем путь к директории monitoring
monitoring_path = os.path.join(os.path.dirname(__file__), 'monitoring')
sys.path.insert(0, monitoring_path)

# Создаем минимальную реализацию для демонстрации
class MockLLMRequestMetrics:
    def __init__(self, request_id, timestamp, model_name, provider, processing_time, success, error_message=None, request_type=None):
        self.request_id = request_id
        self.timestamp = timestamp
        self.model_name = model_name
        self.provider = provider
        self.processing_time = processing_time
        self.success = success
        self.error_message = error_message
        self.request_type = request_type

class MockMetricsCollector:
    def __init__(self):
        self.llm_request_history = []
        self.llm_model_stats = {}
        self.aggregated_metrics = {
            'total_llm_requests': 0,
            'successful_llm_requests': 0,
            'failed_llm_requests': 0
        }
    
    def get_llm_statistics(self):
        # Статистика по моделям
        model_stats = {}
        for model_key, stats in self.llm_model_stats.items():
            model_stats[model_key] = {
                'total_requests': stats['total_requests'],
                'successful_requests': stats['successful_requests'],
                'failed_requests': stats['failed_requests'],
                'success_rate': stats['successful_requests'] / stats['total_requests'] if stats['total_requests'] > 0 else 0,
                'average_processing_time': stats['average_processing_time'],
                'min_processing_time': stats['min_processing_time'] if stats['min_processing_time'] != float('inf') else 0,
                'max_processing_time': stats['max_processing_time'],
                'total_processing_time': stats['total_processing_time']
            }
        
        # Статистика по провайдерам (агрегированная)
        provider_stats = {}
        for model_key, stats in self.llm_model_stats.items():
            provider = model_key.split('/')[0]
            if provider not in provider_stats:
                provider_stats[provider] = {
                    'total_requests': 0,
                    'successful_requests': 0,
                    'failed_requests': 0,
                    'total_processing_time': 0.0,
                    'request_count': 0
                }
            
            provider_stats[provider]['total_requests'] += stats['total_requests']
            provider_stats[provider]['successful_requests'] += stats['successful_requests']
            provider_stats[provider]['failed_requests'] += stats['failed_requests']
            provider_stats[provider]['total_processing_time'] += stats['total_processing_time']
            provider_stats[provider]['request_count'] += 1
        
        # Рассчитываем средние значения для провайдеров
        for provider, stats in provider_stats.items():
            if stats['total_requests'] > 0:
                provider_stats[provider]['success_rate'] = stats['successful_requests'] / stats['total_requests']
                provider_stats[provider]['average_processing_time'] = stats['total_processing_time'] / stats['total_requests']
            else:
                provider_stats[provider]['success_rate'] = 0
                provider_stats[provider]['average_processing_time'] = 0
        
        return {
            'model_statistics': model_stats,
            'provider_statistics': provider_stats,
            'total_llm_requests': self.aggregated_metrics['total_llm_requests'],
            'successful_llm_requests': self.aggregated_metrics['successful_llm_requests'],
            'failed_llm_requests': self.aggregated_metrics['failed_llm_requests'],
            'overall_success_rate': (
                self.aggregated_metrics['successful_llm_requests'] / self.aggregated_metrics['total_llm_requests']
                if self.aggregated_metrics['total_llm_requests'] > 0 else 0
            ),
            'total_processing_time': sum(stats['total_processing_time'] for stats in self.llm_model_stats.values())
        }
    
    def get_detailed_llm_requests(self):
        detailed_requests = []
        for llm_request in self.llm_request_history:
            detailed_requests.append({
                'request_id': llm_request.request_id,
                'timestamp': llm_request.timestamp.isoformat(),
                'model_name': llm_request.model_name,
                'provider': llm_request.provider,
                'processing_time': llm_request.processing_time,
                'success': llm_request.success,
                'error_message': llm_request.error_message,
                'request_type': llm_request.request_type
            })
        
        # Сортируем по времени
        detailed_requests.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return detailed_requests
    
    def export_llm_statistics_to_file(self, filename: str = "llm_statistics_report.txt"):
        """
        Экспорт статистики по LLM запросам в текстовый файл
        
        Args:
            filename: Имя файла для экспорта
        """
        import json
        from datetime import datetime
        
        # Получаем статистику
        llm_stats = self.get_llm_statistics()
        detailed_requests = self.get_detailed_llm_requests()
        
        # Создаем отчет
        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("ОТЧЕТ ПО СТАТИСТИКЕ LLM ЗАПРОСОВ")
        report_lines.append("=" * 80)
        report_lines.append(f"Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        
        # Общая статистика
        report_lines.append("ОБЩАЯ СТАТИСТИКА")
        report_lines.append("-" * 40)
        report_lines.append(f"Всего LLM запросов: {llm_stats['total_llm_requests']}")
        report_lines.append(f"Успешных запросов: {llm_stats['successful_llm_requests']}")
        report_lines.append(f"Неудачных запросов: {llm_stats['failed_llm_requests']}")
        report_lines.append(f"Общий коэффициент успеха: {llm_stats['overall_success_rate']:.2%}")
        report_lines.append(f"Общее время обработки: {llm_stats['total_processing_time']:.2f} секунд")
        report_lines.append("")
        
        # Статистика по провайдерам
        report_lines.append("СТАТИСТИКА ПО ПРОВАЙДЕРАМ")
        report_lines.append("-" * 40)
        for provider, stats in llm_stats['provider_statistics'].items():
            report_lines.append(f"Провайдер: {provider}")
            report_lines.append(f"  Всего запросов: {stats['total_requests']}")
            report_lines.append(f"  Успешных запросов: {stats['successful_requests']}")
            report_lines.append(f"  Неудачных запросов: {stats['failed_requests']}")
            report_lines.append(f"  Коэффициент успеха: {stats['success_rate']:.2%}")
            report_lines.append(f"  Среднее время обработки: {stats['average_processing_time']:.2f} секунд")
            report_lines.append("")
        
        # Статистика по моделям
        report_lines.append("СТАТИСТИКА ПО МОДЕЛЯМ")
        report_lines.append("-" * 40)
        for model, stats in llm_stats['model_statistics'].items():
            report_lines.append(f"Модель: {model}")
            report_lines.append(f"  Всего запросов: {stats['total_requests']}")
            report_lines.append(f"  Успешных запросов: {stats['successful_requests']}")
            report_lines.append(f"  Неудачных запросов: {stats['failed_requests']}")
            report_lines.append(f"  Коэффициент успеха: {stats['success_rate']:.2%}")
            report_lines.append(f"  Среднее время обработки: {stats['average_processing_time']:.2f} секунд")
            report_lines.append(f"  Минимальное время: {stats['min_processing_time']:.2f} секунд")
            report_lines.append(f"  Максимальное время: {stats['max_processing_time']:.2f} секунд")
            report_lines.append("")
        
        # Детальная информация по запросам
        report_lines.append("ДЕТАЛЬНАЯ ИНФОРМАЦИЯ ПО ЗАПРОСАМ")
        report_lines.append("-" * 40)
        report_lines.append(f"Всего запросов в истории: {len(detailed_requests)}")
        report_lines.append("")
        
        # Выводим последние 50 запросов
        recent_requests = detailed_requests[:50]
        for i, request in enumerate(recent_requests, 1):
            report_lines.append(f"{i}. Запрос ID: {request['request_id']}")
            report_lines.append(f"   Время: {request['timestamp']}")
            report_lines.append(f"   Модель: {request['model_name']}")
            report_lines.append(f"   Провайдер: {request['provider']}")
            report_lines.append(f"   Время обработки: {request['processing_time']:.2f} секунд")
            report_lines.append(f"   Успех: {'Да' if request['success'] else 'Нет'}")
            if request['error_message']:
                report_lines.append(f"   Ошибка: {request['error_message']}")
            if request['request_type']:
                report_lines.append(f"   Тип запроса: {request['request_type']}")
            report_lines.append("")
        
        # Записываем отчет в файл
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write('\n'.join(report_lines))
            print(f"📊 Статистика LLM экспортирована в файл: {filename}")
        except Exception as e:
            print(f"❌ Ошибка при экспорте статистики LLM в файл: {e}")
            raise

def main():
    # Создаем экземпляр сборщика метрик
    collector = MockMetricsCollector()
    
    # Имитируем несколько LLM запросов
    print("Имитация LLM запросов...")
    
    from datetime import datetime, timedelta
    import random
    
    # Добавляем тестовые данные
    models = [
        ("gpt-3.5-turbo", "openai"),
        ("gpt-4", "openai"),
        ("claude-2", "anthropic"),
        ("llama-2", "meta"),
        ("mistral-7b", "mistral")
    ]
    
    # Создаем 20 тестовых запросов
    for i in range(20):
        model_name, provider = random.choice(models)
        request_id = f"req_{i+1:03d}"
        timestamp = datetime.now() - timedelta(minutes=random.randint(1, 60))
        processing_time = random.uniform(0.1, 2.0)
        success = random.random() > 0.1  # 90% успеха
        error_message = None if success else "Timeout error"
        request_type = random.choice(["structural_analysis", "semantic_analysis", "character_analysis", "contextual_analysis", "relational_analysis"])
        
        # Добавляем в историю
        collector.llm_request_history.append(MockLLMRequestMetrics(
            request_id, timestamp, model_name, provider, processing_time, success, error_message, request_type
        ))
        
        # Обновляем статистику по моделям
        model_key = f"{provider}/{model_name}"
        if model_key not in collector.llm_model_stats:
            collector.llm_model_stats[model_key] = {
                'total_requests': 0,
                'successful_requests': 0,
                'failed_requests': 0,
                'total_processing_time': 0.0,
                'average_processing_time': 0.0,
                'min_processing_time': float('inf'),
                'max_processing_time': 0.0
            }
        
        model_stats = collector.llm_model_stats[model_key]
        model_stats['total_requests'] += 1
        if success:
            model_stats['successful_requests'] += 1
        else:
            model_stats['failed_requests'] += 1
        
        model_stats['total_processing_time'] += processing_time
        model_stats['min_processing_time'] = min(model_stats['min_processing_time'], processing_time)
        model_stats['max_processing_time'] = max(model_stats['max_processing_time'], processing_time)
        
        # Пересчитываем среднее время
        model_stats['average_processing_time'] = (
            model_stats['total_processing_time'] / model_stats['total_requests']
        )
        
        # Обновляем агрегированные метрики
        collector.aggregated_metrics['total_llm_requests'] += 1
        if success:
            collector.aggregated_metrics['successful_llm_requests'] += 1
        else:
            collector.aggregated_metrics['failed_llm_requests'] += 1
    
    # Экспортируем статистику в файл
    report_filename = "llm_statistics_demo_report.txt"
    print(f"Экспорт статистики в файл: {report_filename}")
    collector.export_llm_statistics_to_file(report_filename)
    
    print(f"Статистика успешно экспортирована в файл: {report_filename}")
    print("Вы можете открыть этот файл в текстовом редакторе для просмотра отчета.")

if __name__ == "__main__":
    main()
