# Система мониторинга LLM запросов

## Обзор

Система мониторинга LLM запросов предоставляет детальную аналитику о производительности и качестве работы LLM-моделей в NLP-модуле. Она отслеживает время выполнения каждого запроса, собирает статистику по моделям и провайдерам, и предоставляет методы для экспорта этой информации.

## Автоматическое создание отчетов

После завершения обработки текста система автоматически создает отчет со статистикой LLM запросов. Отчет сохраняется в файл с именем `llm_statistics_report_YYYYMMDD_HHMMSS.txt` в корневой директории проекта.

## Основные компоненты

### MetricsCollector

Основной класс для сбора метрик. Содержит методы для отслеживания:

- Времени выполнения каждого LLM запроса
- Статистики по моделям и провайдерам
- Общих метрик производительности

### LLMRequestMetrics

Класс для хранения метрик отдельного LLM запроса, включая:
- Время обработки
- Модель и провайдер
- Статус выполнения
- Тип запроса

## Основные методы

### track_llm_request_start

Начинает отслеживание LLM запроса.

```python
collector.track_llm_request_start(request_id, model_name, provider, request_type)
```

### track_llm_request_end

Завершает отслеживание LLM запроса.

```python
collector.track_llm_request_end(request_id, success, error_message=None)
```

### update_llm_request_model_info

Обновляет информацию о модели и провайдере для уже начатого запроса.

```python
collector.update_llm_request_model_info(request_id, model_name, provider)
```

### get_llm_statistics

Возвращает статистику по моделям и провайдерам.

```python
stats = collector.get_llm_statistics()
```

### get_detailed_llm_requests

Возвращает детальную информацию по каждому LLM запросу.

```python
detailed_requests = collector.get_detailed_llm_requests()
```

### export_llm_statistics_to_file

Экспортирует статистику по LLM запросам в текстовый файл.

```python
collector.export_llm_statistics_to_file(filename="llm_statistics_report.txt")
```

## Формат отчета

Отчет содержит следующие разделы:

1. **Общая статистика**
   - Всего запросов
   - Успешных/неудачных запросов
   - Общий коэффициент успеха
   - Общее время обработки

2. **Статистика по провайдерам**
   - Количество запросов по каждому провайдеру
   - Коэффициент успеха
   - Среднее время обработки

3. **Статистика по моделям**
   - Количество запросов по каждой модели
   - Коэффициент успеха
   - Среднее/минимальное/максимальное время обработки

4. **Детальная информация по запросам**
   - Список последних запросов с подробной информацией

## Использование

### В NLP-модуле

Система автоматически интегрирована в NLP-модуль через метод `_call_llm` в базовом классе слоя. Все LLM запросы автоматически отслеживаются.

### Для экспорта статистики

Для экспорта статистики в файл используйте метод `export_llm_statistics_to_file`:

```python
# Создайте экземпляр MetricsCollector
collector = MetricsCollector()

# После выполнения запросов экспортируйте статистику
collector.export_llm_statistics_to_file("my_report.txt")
```

### Демонстрационный скрипт

Для демонстрации работы системы можно использовать скрипт `export_llm_stats_demo.py`:

```bash
python backend/app/services/llm_nlp/export_llm_stats_demo.py
```

Этот скрипт создаст файл `llm_statistics_demo_report.txt` с примером отчета.

## Тестирование

Система покрыта тестами в файле `test_metrics_collector.py`. Для запуска тестов:

```bash
python -m unittest backend.app.services.llm_nlp.tests.test_metrics_collector -v
