"""
Пример использования метода экспорта статистики LLM в файл
"""

import sys
import os

# Добавляем путь к корню проекта в sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
sys.path.insert(0, project_root)

# Добавляем также путь к директории backend
backend_path = os.path.join(project_root, 'backend')
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

# Теперь можем импортировать модули
try:
    from app.services.llm_nlp.monitoring.metrics_collector import MetricsCollector
    print("Импорты успешно загружены")
except ImportError as e:
    print(f"Ошибка импорта: {e}")
    # Попробуем другой путь
    try:
        from backend.app.services.llm_nlp.monitoring.metrics_collector import MetricsCollector
        print("Импорты успешно загружены (вариант 2)")
    except ImportError as e2:
        print(f"Ошибка импорта (вариант 2): {e2}")
        sys.exit(1)

def main():
    # Создаем экземпляр сборщика метрик
    collector = MetricsCollector()
    
    # Имитируем несколько LLM запросов
    print("Имитация LLM запросов...")
    
    # Запрос 1
    collector.track_llm_request_start("req_001", "gpt-3.5-turbo", "openai", "structural_analysis")
    import time
    time.sleep(0.01)  # Имитируем время обработки
    collector.track_llm_request_end("req_001", True)
    
    # Запрос 2
    collector.track_llm_request_start("req_002", "gpt-4", "openai", "semantic_analysis")
    time.sleep(0.02)  # Имитируем время обработки
    collector.track_llm_request_end("req_002", True)
    
    # Запрос 3 (с ошибкой)
    collector.track_llm_request_start("req_003", "claude-2", "anthropic", "character_analysis")
    time.sleep(0.015)  # Имитируем время обработки
    collector.track_llm_request_end("req_003", False, "Timeout error")
    
    # Запрос 4
    collector.track_llm_request_start("req_004", "gpt-3.5-turbo", "openai", "contextual_analysis")
    time.sleep(0.01)  # Имитируем время обработки
    collector.track_llm_request_end("req_004", True)
    
    # Запрос 5
    collector.track_llm_request_start("req_005", "gpt-4", "openai", "relational_analysis")
    time.sleep(0.025)  # Имитируем время обработки
    collector.track_llm_request_end("req_005", True)
    
    # Экспортируем статистику в файл
    report_filename = "llm_statistics_report.txt"
    print(f"Экспорт статистики в файл: {report_filename}")
    collector.export_llm_statistics_to_file(report_filename)
    
    print(f"Статистика успешно экспортирована в файл: {report_filename}")
    print("Вы можете открыть этот файл в текстовом редакторе для просмотра отчета.")

if __name__ == "__main__":
    main()
