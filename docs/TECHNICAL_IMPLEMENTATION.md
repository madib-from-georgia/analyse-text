# Техническая реализация системы

## Сравнение AI сервисов

### Yandex GPT API (основное решение)

#### Преимущества

- **Понимание русского языка**: Лучше анализирует русскоязычные тексты, понимает культурные нюансы
- **Знание русской литературы**: Знаком с классическими произведениями и театральными традициями
- **Доступность**: Работает в России без VPN, стабильное соединение
- **Стоимость**: Относительно недорогой для российских пользователей
- **Локализация**: API документация на русском языке

#### Недостатки

- **Ограниченный контекст**: До 8K токенов (примерно 6000 слов)
- **Аналитические способности**: Менее развитые по сравнению с западными аналогами
- **Документация**: Менее подробная техническая документация
- **Экосистема**: Меньше готовых решений и библиотек

#### Технические характеристики

- **Модель**: YandexGPT Pro
- **Контекст**: 8,192 токена
- **Стоимость**: ~2 руб за 1K токенов
- **Скорость**: 1-3 секунды на запрос
- **API**: REST API с JSON

### Claude API (дополнительное решение)

#### Преимущества

- **Большой контекст**: До 200K токенов (целая книга)
- **Аналитические способности**: Превосходный анализ сложных текстов
- **Структурированность**: Отлично структурирует сложные ответы
- **Психологический анализ**: Глубокое понимание человеческой психологии
- **Литературный анализ**: Хорошо работает с метафорами и символизмом

#### Недостатки

- **Русский язык**: Может хуже понимать культурные нюансы
- **Доступность**: Требует VPN в России
- **Стоимость**: Дороже (особенно для больших текстов)
- **Задержки**: Возможны проблемы с соединением

#### Технические характеристики

- **Модель**: Claude 3.5 Sonnet
- **Контекст**: 200,000 токенов
- **Стоимость**: $3 за 1M входных токенов, $15 за 1M выходных
- **Скорость**: 2-5 секунд на запрос
- **API**: REST API с JSON

### Рекомендуемая стратегия использования

1. **Yandex GPT для основного анализа**:

   - Извлечение персонажей из текста
   - Базовый анализ характеристик
   - Анализ речевых особенностей
   - Эмоциональный профиль

2. **Claude API для сложного анализа**:
   - Глубокий психологический анализ
   - Анализ длинных произведений (романы)
   - Сложные литературные приемы
   - Подтекст и символизм

## Архитектура базы данных

### Основные таблицы

#### users

- id (UUID, PK)
- email (VARCHAR, UNIQUE)
- password_hash (VARCHAR)
- name (VARCHAR)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)

#### projects

- id (UUID, PK)
- user_id (UUID, FK)
- title (VARCHAR)
- description (TEXT)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)

#### texts

- id (UUID, PK)
- project_id (UUID, FK)
- filename (VARCHAR)
- original_format (ENUM: txt, pdf, fb2, epub)
- content (TEXT)
- metadata (JSONB)
- processed_at (TIMESTAMP)
- created_at (TIMESTAMP)

#### characters

- id (UUID, PK)
- text_id (UUID, FK)
- name (VARCHAR)
- aliases (JSONB) -- альтернативные имена
- mentions_count (INTEGER)
- first_mention (INTEGER) -- позиция в тексте
- importance_score (FLOAT)
- created_at (TIMESTAMP)

#### character_analyses

- id (UUID, PK)
- character_id (UUID, FK)
- analysis_type (ENUM: physical, emotional, speech, etc.)
- content (JSONB)
- ai_service (ENUM: yandex_gpt, claude)
- confidence_score (FLOAT)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)

#### quotes

- id (UUID, PK)
- character_id (UUID, FK)
- text (TEXT)
- context (TEXT)
- position (INTEGER) -- позиция в тексте
- quote_type (ENUM: self_description, others_about, actions)
- analysis_id (UUID, FK)
- created_at (TIMESTAMP)

### Индексы

- characters(text_id, name)
- character_analyses(character_id, analysis_type)
- quotes(character_id, quote_type)
- texts(project_id)

## API Endpoints

### Аутентификация

```
POST /api/auth/register
POST /api/auth/login
POST /api/auth/logout
GET /api/auth/me
```

### Проекты

```
GET /api/projects
POST /api/projects
GET /api/projects/:id
PUT /api/projects/:id
DELETE /api/projects/:id
```

### Загрузка и обработка текстов

```
POST /api/projects/:id/texts/upload
GET /api/projects/:id/texts
GET /api/texts/:id
DELETE /api/texts/:id
POST /api/texts/:id/process
```

### Персонажи

```
GET /api/texts/:id/characters
GET /api/characters/:id
POST /api/characters/:id/analyze
GET /api/characters/:id/analyses
```

### Анализ персонажей

```
POST /api/characters/:id/analyze/physical
POST /api/characters/:id/analyze/emotional
POST /api/characters/:id/analyze/speech
POST /api/characters/:id/analyze/conflicts
POST /api/characters/:id/analyze/motivation
POST /api/characters/:id/analyze/relationships
POST /api/characters/:id/analyze/biography
POST /api/characters/:id/analyze/social
POST /api/characters/:id/analyze/key-scenes
POST /api/characters/:id/analyze/acting-tasks
POST /api/characters/:id/analyze/exercises
POST /api/characters/:id/analyze/subtext
POST /api/characters/:id/analyze/tempo-rhythm
```

### Экспорт

```
GET /api/characters/:id/export/pdf
GET /api/characters/:id/export/json
```

## Структура проекта

### Backend (Python + FastAPI)

```
app/
├── routers/
│   ├── auth.py
│   ├── projects.py
│   ├── texts.py
│   ├── characters.py
│   └── analysis.py
├── services/
│   ├── auth_service.py
│   ├── file_parser.py
│   ├── character_extractor.py
│   ├── yandex_gpt.py
│   ├── claude.py
│   └── analysis.py
├── models/
│   ├── user.py
│   ├── project.py
│   ├── text.py
│   ├── character.py
│   └── analysis.py
├── middleware/
│   ├── auth_middleware.py
│   ├── validation_middleware.py
│   └── error_middleware.py
├── parsers/
│   ├── txt_parser.py
│   ├── pdf_parser.py
│   ├── fb2_parser.py
│   └── epub_parser.py
├── ai/
│   ├── yandex_gpt_client.py
│   ├── claude_client.py
│   └── prompt_templates.py
├── utils/
│   ├── text_processing.py
│   ├── character_detection.py
│   └── quote_extraction.py
├── config/
│   ├── database.py
│   ├── cache.py
│   └── ai_services.py
└── main.py
```

### Frontend (React + TypeScript)

```
src/
├── components/
│   ├── common/
│   │   ├── Header.tsx
│   │   ├── Sidebar.tsx
│   │   └── Loading.tsx
│   ├── upload/
│   │   ├── FileUploader.tsx
│   │   └── ProcessingStatus.tsx
│   ├── characters/
│   │   ├── CharacterList.tsx
│   │   ├── CharacterCard.tsx
│   │   └── CharacterSelector.tsx
│   └── analysis/
│       ├── AnalysisPanel.tsx
│       ├── PhysicalPortrait.tsx
│       ├── EmotionalProfile.tsx
│       ├── SpeechCharacteristics.tsx
│       └── ActingRecommendations.tsx
├── pages/
│   ├── HomePage.tsx
│   ├── ProjectsPage.tsx
│   ├── AnalysisPage.tsx
│   └── SettingsPage.tsx
├── hooks/
│   ├── useAuth.ts
│   ├── useProjects.ts
│   ├── useCharacters.ts
│   └── useAnalysis.ts
├── services/
│   ├── api.service.ts
│   ├── auth.service.ts
│   └── analysis.service.ts
├── types/
│   ├── user.types.ts
│   ├── project.types.ts
│   ├── character.types.ts
│   └── analysis.types.ts
├── utils/
│   ├── text-formatting.ts
│   └── export.utils.ts
└── stores/
    ├── auth.store.ts
    ├── projects.store.ts
    └── analysis.store.ts
```

## Алгоритм обработки текста

### 1. Загрузка и парсинг файла

```
1. Валидация файла (размер, формат)
2. Определение формата файла
3. Извлечение текста соответствующим парсером
4. Очистка от служебных символов
5. Сохранение в базу данных
```

### 2. Извлечение персонажей

```
1. Токенизация текста
2. Поиск имен собственных (NER)
3. Фильтрация по частоте упоминаний
4. Группировка альтернативных имен
5. Ранжирование по важности
6. Сохранение списка персонажей
```

### 3. Анализ персонажа

```
1. Сбор всех упоминаний персонажа
2. Извлечение контекста вокруг упоминаний
3. Классификация цитат по типам
4. Отправка запроса к AI сервису
5. Обработка и структурирование ответа
6. Сохранение результатов анализа
```

## Промпты для AI сервисов

### Базовый промпт для анализа персонажа

```
Ты - эксперт по анализу литературных персонажей для актеров театра и кино.

Проанализируй персонажа "{character_name}" из произведения на основе предоставленных цитат.

ЦИТАТЫ:
{quotes}

Создай детальный анализ для актера, включающий:
1. Физический портрет
2. Эмоциональный профиль
3. Речевые характеристики
4. Мотивацию и цели
5. Отношения с другими персонажами
6. Рекомендации по игре

Формат ответа: JSON с четкой структурой.
```

### Специализированные промпты для каждого модуля

- Физический портрет: фокус на внешности и манерах
- Эмоциональный профиль: анализ чувств и реакций
- Речевые характеристики: особенности языка и стиля
- И т.д. для каждого модуля

## Кэширование и оптимизация

### Redis кэширование

- Результаты анализа персонажей (TTL: 24 часа)
- Списки персонажей для текстов (TTL: 1 час)
- Обработанные тексты (TTL: 7 дней)

### Оптимизация запросов к AI

- Батчинг запросов для нескольких персонажей
- Повторное использование анализа для похожих персонажей
- Инкрементальный анализ при добавлении новых данных

### Производительность

- Асинхронная обработка больших файлов
- Прогрессивная загрузка результатов
- Пагинация для больших списков

## Безопасность

### Аутентификация и авторизация

- JWT токены для аутентификации
- Refresh токены для продления сессии
- Роли пользователей (user, admin)

### Защита данных

- Хэширование паролей (bcrypt)
- Валидация всех входных данных
- Санитизация пользовательского ввода
- HTTPS для всех соединений

### Защита API ключей

- Хранение в переменных окружения
- Ротация ключей
- Мониторинг использования

## Развертывание

### Docker конфигурация

```dockerfile
# Backend Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose для разработки

```yaml
version: "3.8"
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - ENVIRONMENT=development
    volumes:
      - ./backend:/app
      - sqlite_data:/app/data

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NODE_ENV=development
    volumes:
      - ./frontend:/app
      - /app/node_modules

volumes:
  sqlite_data:
```

### Production развертывание

- Использование Gunicorn + Uvicorn для управления процессами
- Nginx как reverse proxy
- SSL сертификаты от Let's Encrypt
- Мониторинг с помощью Prometheus + Grafana
- Логирование с структурированными логами Python

## Мониторинг и логирование

### Метрики

- Время обработки файлов
- Успешность запросов к AI сервисам
- Использование ресурсов
- Количество активных пользователей

### Логирование

- Структурированные логи в JSON формате
- Разные уровни логирования (error, warn, info, debug)
- Централизованное хранение логов
- Алерты при критических ошибках

## Тестирование

### Unit тесты

- Тестирование парсеров файлов
- Тестирование AI сервисов (с моками)
- Тестирование бизнес-логики

### Integration тесты

- Тестирование API endpoints
- Тестирование работы с базой данных
- Тестирование полного цикла обработки

### E2E тесты

- Тестирование пользовательских сценариев
- Автоматизированное тестирование UI
- Тестирование производительности
