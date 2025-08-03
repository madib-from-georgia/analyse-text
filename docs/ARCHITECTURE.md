# Архитектура локального приложения для анализа персонажей

## Обзор системы

Локальное десктопное веб-приложение для актеров, которое анализирует художественные произведения и создает детальные характеристики персонажей. Приложение работает полностью на локальной машине пользователя.

## Упрощенный технический стек

### Frontend

- **React 18** с TypeScript
- **Vite** для сборки и dev-сервера
- **Tailwind CSS** для стилизации
- **React Query** для управления состоянием
- **React Hook Form** для работы с формами

### Backend

- **Python** с FastAPI
- **SQLite** для локального хранения данных
- **SQLAlchemy** для работы с базой данных
- **Pydantic** для валидации данных
- **Python-multipart** для загрузки файлов

### AI/ML сервисы

- **Yandex GPT API** (30-70% нагрузки) - базовый анализ, речевые характеристики, мотивация
- **Claude 3.5 Sonnet API** (40-60% нагрузки) - глубокий психологический анализ, травма-информированный подход
- **GPT-4 API** (15-30% нагрузки) - клинические критерии, когнитивные функции, MBTI-типирование
- **Специализированные AI модели** (10-25% нагрузки):
  - Травма-модели для безопасного анализа ПТСР
  - Архетипические модели для символического анализа
  - Психометрические модели для Big Five профилирования
  - Соционические алгоритмы для типологической валидации
- **Библиотеки парсинга**: pdf-parse, epub-parser, fb2-parser

### Локальное хранение

- **SQLite база данных** - один файл `database.db`
- **Файловая система** - для хранения загруженных файлов
- **JSON файлы** - для конфигурации и кэша

## Архитектура локального приложения

### Структура проекта

```
analyse-text/
├── frontend/                 # React приложение
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.ts
├── backend/                  # Python FastAPI сервер
│   ├── app/
│   ├── database.db          # SQLite база
│   ├── uploads/             # Загруженные файлы
│   ├── cache/               # Кэш результатов
│   └── requirements.txt
├── shared/                   # Общие типы
│   └── types.ts
├── scripts/                  # Скрипты запуска
│   ├── start.js
│   └── install.js
├── package.json             # Root package.json
└── README.md
```

### Упрощенная база данных (SQLite)

#### Таблицы

```sql
-- Проекты пользователя
CREATE TABLE projects (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Загруженные тексты
CREATE TABLE texts (
    id TEXT PRIMARY KEY,
    project_id TEXT,
    filename TEXT NOT NULL,
    original_format TEXT NOT NULL, -- txt, pdf, fb2, epub
    content TEXT NOT NULL,
    metadata TEXT, -- JSON
    processed_at DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(id)
);

-- Найденные персонажи
CREATE TABLE characters (
    id TEXT PRIMARY KEY,
    text_id TEXT,
    name TEXT NOT NULL,
    aliases TEXT, -- JSON массив альтернативных имен
    mentions_count INTEGER DEFAULT 0,
    first_mention INTEGER,
    importance_score REAL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (text_id) REFERENCES texts(id)
);

-- Результаты анализа персонажей
CREATE TABLE character_analyses (
    id TEXT PRIMARY KEY,
    character_id TEXT,
    analysis_type TEXT NOT NULL, -- physical, emotional, speech, etc.
    content TEXT NOT NULL, -- JSON результат анализа
    ai_service TEXT, -- yandex_gpt, claude
    confidence_score REAL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (character_id) REFERENCES characters(id)
);

-- Цитаты из текста
CREATE TABLE quotes (
    id TEXT PRIMARY KEY,
    character_id TEXT,
    text TEXT NOT NULL,
    context TEXT,
    position INTEGER, -- позиция в тексте
    quote_type TEXT, -- self_description, others_about, actions
    analysis_id TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (character_id) REFERENCES characters(id),
    FOREIGN KEY (analysis_id) REFERENCES character_analyses(id)
);
```

## Локальная архитектура системы

### Компоненты системы

1. **Локальный веб-сервер** (FastAPI на порту 8000)
2. **Веб-интерфейс** (React на порту 3000)
3. **SQLite база данных** (файл database.db)
4. **Файловое хранилище** (папка uploads/)
5. **Кэш в памяти** (Python dict)

### Поток данных

```
Пользователь → React UI → FastAPI → SQLite + AI API → Результат
```

### API Endpoints (упрощенные)

#### Проекты

```
GET /api/projects           # Список проектов
POST /api/projects          # Создать проект
GET /api/projects/:id       # Получить проект
PUT /api/projects/:id       # Обновить проект
DELETE /api/projects/:id    # Удалить проект
```

#### Тексты

```
POST /api/projects/:id/texts/upload  # Загрузить файл
GET /api/projects/:id/texts          # Список текстов проекта
GET /api/texts/:id                   # Получить текст
DELETE /api/texts/:id                # Удалить текст
POST /api/texts/:id/process          # Обработать текст
```

#### Персонажи

```
GET /api/texts/:id/characters        # Персонажи в тексте
GET /api/characters/:id              # Данные персонажа
POST /api/characters/:id/analyze     # Анализировать персонажа
GET /api/characters/:id/analyses     # Результаты анализа
```

## Упрощенная структура backend

```
backend/app/
├── main.py                  # Главный файл приложения FastAPI
├── database/
│   ├── connection.py        # Подключение к SQLite
│   ├── migrations.py        # Создание таблиц
│   └── models/
│       ├── project.py
│       ├── text.py
│       ├── character.py
│       └── analysis.py
├── routers/
│   ├── projects.py
│   ├── texts.py
│   ├── characters.py
│   └── analysis.py
├── services/
│   ├── file_parser.py
│   ├── character_extractor.py
│   ├── ai_router.py           # Маршрутизация запросов к AI моделям
│   ├── yandex_gpt.py
│   ├── claude.py
│   ├── gpt4.py               # GPT-4 интеграция
│   ├── specialized_models.py  # Специализированные AI модели
│   └── analysis.py
├── parsers/
│   ├── txt_parser.py
│   ├── pdf_parser.py
│   ├── fb2_parser.py
│   └── epub_parser.py
├── utils/
│   ├── text_processing.py
│   ├── cache.py
│   └── file_utils.py
└── config/
    └── ai_services.py
```

## Локальное кэширование

### В памяти (Python dict)

```python
import time
from typing import Dict, Any

# Простой кэш в памяти
cache: Dict[str, Dict[str, Any]] = {}

def set_cache(key: str, value: Any, ttl: int = 3600):
    """Кэширование результатов AI"""
    cache[key] = {
        'value': value,
        'expires': time.time() + ttl
    }

def get_cache(key: str) -> Any:
    """Получение из кэша"""
    if key in cache:
        if time.time() < cache[key]['expires']:
            return cache[key]['value']
        else:
            del cache[key]
    return None
```

### На диске (JSON файлы)

```
backend/cache/
├── ai_responses/           # Ответы AI сервисов
├── parsed_texts/          # Обработанные тексты
└── character_extractions/ # Извлеченные персонажи
```

## Конфигурация AI сервисов

### Файл конфигурации (config/ai_services.py)

```python
import os
from pydantic import BaseSettings
from enum import Enum

class AIProvider(str, Enum):
    YANDEX_GPT = "yandex_gpt"
    CLAUDE = "claude"
    GPT4 = "gpt4"
    SPECIALIZED = "specialized"

class AIConfig(BaseSettings):
    # Yandex GPT конфигурация (30-70% нагрузки)
    yandex_gpt_api_key: str = ""
    yandex_gpt_endpoint: str = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
    yandex_gpt_model: str = "yandexgpt/latest"
    yandex_gpt_max_tokens: int = 8000

    # Claude 3.5 Sonnet конфигурация (40-60% нагрузки)
    claude_api_key: str = ""
    claude_endpoint: str = "https://api.anthropic.com/v1/messages"
    claude_model: str = "claude-3-5-sonnet-20241022"
    claude_max_tokens: int = 200000

    # GPT-4 конфигурация (15-30% нагрузки)
    openai_api_key: str = ""
    openai_endpoint: str = "https://api.openai.com/v1/chat/completions"
    gpt4_model: str = "gpt-4-turbo-preview"
    gpt4_max_tokens: int = 128000

    # Специализированные модели конфигурация (10-25% нагрузки)
    trauma_model_endpoint: str = ""
    archetypal_model_endpoint: str = ""
    psychometric_model_endpoint: str = ""

    # Маршрутизация запросов
    routing_strategy: str = "module_based"  # module_based, load_balanced

    class Config:
        env_file = ".env"

ai_config = AIConfig()
```

### Переменные окружения (.env)

```
# Основные AI провайдеры
YANDEX_GPT_API_KEY=your_yandex_api_key
CLAUDE_API_KEY=your_claude_api_key
OPENAI_API_KEY=your_openai_api_key

# Специализированные модели
TRAUMA_MODEL_ENDPOINT=your_trauma_model_endpoint
ARCHETYPAL_MODEL_ENDPOINT=your_archetypal_model_endpoint
PSYCHOMETRIC_MODEL_ENDPOINT=your_psychometric_model_endpoint

# Конфигурация маршрутизации
ROUTING_STRATEGY=module_based
AI_LOAD_BALANCING=enabled

# Универсальная настройка провайдера (добавлено для удобства тестирования)
# Если установлена - все модули будут использовать этого провайдера
# Возможные значения: yandex_gpt, claude, gpt4
DEFAULT_AI_PROVIDER=yandex_gpt

# Этап развертывания (работает только если DEFAULT_AI_PROVIDER не установлен)
DEPLOYMENT_STAGE=mvp

# Приоритеты провайдеров (меньше = выше приоритет)
YANDEX_GPT_PRIORITY=1
CLAUDE_PRIORITY=2
GPT4_PRIORITY=3

# Приложение
PORT=8000
ENVIRONMENT=development
```

## Запуск локального приложения

### Скрипт установки (scripts/install.py)

```python
import subprocess
import os

def run_command(command, cwd=None):
    """Выполнить команду в указанной директории"""
    subprocess.run(command, shell=True, cwd=cwd, check=True)

print('Установка зависимостей...')
run_command('pip install -r requirements.txt', cwd='./backend')
run_command('npm install', cwd='./frontend')

print('Создание базы данных...')
run_command('python -m app.database.migrations', cwd='./backend')

print('Установка завершена!')
```

### Скрипт запуска (scripts/start.py)

```python
import subprocess
import time
import os
from pathlib import Path

def start_backend():
    """Запуск backend сервера"""
    backend_dir = Path(__file__).parent.parent / 'backend'
    return subprocess.Popen(
        ['uvicorn', 'app.main:app', '--reload', '--port', '8000'],
        cwd=backend_dir
    )

def start_frontend():
    """Запуск frontend сервера"""
    frontend_dir = Path(__file__).parent.parent / 'frontend'
    return subprocess.Popen(
        ['npm', 'run', 'dev'],
        cwd=frontend_dir
    )

if __name__ == "__main__":
    print('Запуск backend сервера...')
    backend_process = start_backend()

    time.sleep(3)  # Ждем запуска backend

    print('Запуск frontend сервера...')
    frontend_process = start_frontend()

    print('Приложение запущено!')
    print('Backend: http://localhost:8000')
    print('Frontend: http://localhost:3000')

    try:
        backend_process.wait()
        frontend_process.wait()
    except KeyboardInterrupt:
        print('Остановка серверов...')
        backend_process.terminate()
        frontend_process.terminate()
```

### Requirements.txt (backend)

```txt
fastapi==0.104.1
uvicorn==0.24.0
sqlalchemy==2.0.23
pydantic==2.5.0
python-multipart==0.0.6
aiofiles==23.2.1
```

## Упрощенная установка и использование

### Для пользователя

1. **Скачать архив** с приложением
2. **Распаковать** в любую папку
3. **Запустить** `python scripts/install.py` (один раз)
4. **Настроить** API ключи в файле `.env`
5. **Запустить** `python scripts/start.py`
6. **Открыть** http://localhost:3000 в браузере

### Требования к системе

- **Python** 3.11+
- **pip** (менеджер пакетов Python)
- **Node.js** 18+ (для frontend)
- **Интернет** для AI API
- **5 ГБ** свободного места

## Преимущества локального подхода

### Для пользователя

- **Приватность**: все данные остаются на локальной машине
- **Скорость**: нет задержек сети для локальных операций
- **Автономность**: работает без интернета (кроме AI запросов)
- **Простота**: не нужна регистрация и аутентификация

### Для разработки

- **Простота**: нет сложной инфраструктуры
- **Быстрота**: быстрая разработка и тестирование
- **Дешевизна**: нет расходов на хостинг
- **Масштабируемость**: каждый пользователь = отдельный инстанс

## Ограничения локального подхода

### Технические

- **AI зависимость**: требует интернет для анализа
- **Производительность**: ограничена мощностью локальной машины
- **Обновления**: нужно распространять новые версии

### Пользовательские

- **Установка**: пользователь должен установить Node.js
- **Настройка**: нужно получить и настроить API ключи
- **Поддержка**: сложнее оказывать техническую поддержку

## Рекомендации по реализации

### Приоритет разработки

1. **Базовый функционал**: загрузка TXT, простой анализ
2. **Парсеры файлов**: PDF, FB2, EPUB
3. **Все модули анализа**: 13 модулей персонажа
4. **UI/UX**: удобный интерфейс
5. **Упаковка**: простая установка для пользователей

### Упаковка для распространения

- **PyInstaller** - для создания исполняемых файлов Python
- **Docker** - для контейнеризации (опционально)
- **Electron** - для создания десктопного приложения (опционально)

Локальная архитектура с Python FastAPI значительно упрощает разработку и развертывание, делая проект более доступным для индивидуальных пользователей.
