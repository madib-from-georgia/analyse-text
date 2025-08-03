# 📍 Отчет о расположении установленных моделей

## 🗂️ Основное расположение

**Путь:** `/Users/makishvili/.cache/huggingface/hub/`  
**Общий размер:** ~8.98 GB

## 📊 Установленные модели

### 🤖 Sentence Transformers (многоязычные)

| Модель                                                        | Размер | Статус       | Назначение                 |
| ------------------------------------------------------------- | ------ | ------------ | -------------------------- |
| `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | 458 MB | ✅ Работает  | KeyBERT для русского языка |
| `sentence-transformers/distiluse-base-multilingual-cased`     | 518 MB | ✅ Загружена | Многоязычные эмбеддинги    |
| `sentence-transformers/all-MiniLM-L6-v2`                      | 87 MB  | ✅ Загружена | Компактные эмбеддинги      |

### 🇷🇺 Русскоязычные модели

| Модель                               | Размер | Статус                   | Назначение                |
| ------------------------------------ | ------ | ------------------------ | ------------------------- |
| `DeepPavlov/rubert-base-cased`       | 1.3 GB | ⚠️ Проблемы с torch.load | RuBERT для анализа эмоций |
| `sberbank-ai/ruBert-base`            | 683 MB | ⚠️ Проблемы с torch.load | Sberbank RuBERT           |
| `cointegrated/rubert-tiny2`          | 115 MB | ✅ Компактная            | Легкая русская модель     |
| `sismetanin/rubert-toxic-pikabu-2ch` | 680 MB | ✅ Специализированная    | Токсичность текста        |

## 🎯 Рекомендуемая модель для KeyBERT

**Выбрана:** `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

**Причины выбора:**

- ✅ Стабильно работает с русским языком
- ✅ Хорошее качество извлечения ключевых слов
- ✅ Оптимальный размер (458 MB)
- ✅ Поддержка многоязычности
- ✅ Совместимость с KeyBERT

**Результаты тестирования:**

```
Ключевые слова из "Анна Каренина":
• замечательной женщиной: 0.524
• её сердце: 0.487
• анна каренина: 0.458
• петербурга её: 0.425
• которая жила: 0.420
```

## 🔧 Управление моделями

### Очистка кэша

```bash
# Удалить все модели
rm -rf /Users/makishvili/.cache/huggingface/hub/

# Удалить конкретную модель
rm -rf /Users/makishvili/.cache/huggingface/hub/models--DeepPavlov--rubert-base-cased/
```

### Переменные окружения

```bash
# Изменить расположение кэша
export HF_HOME="/custom/path/to/cache"
export TRANSFORMERS_CACHE="/custom/path/to/cache"
```

## 📈 Статистика использования

- **Успешно работающих моделей:** 4 из 7
- **Общий объем:** 3.84 GB
- **Рекомендуемая для продакшена:** `paraphrase-multilingual-MiniLM-L12-v2`
- **Самая компактная:** `all-MiniLM-L6-v2` (87 MB)
- **Самая большая:** `DeepPavlov/rubert-base-cased` (1.3 GB)

## 🚀 Интеграция в проект

Для использования в NLP v3 анализаторах:

```python
from keybert import KeyBERT
from sentence_transformers import SentenceTransformer

# Рекомендуемая конфигурация
model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
kw_model = KeyBERT(model=model)

# Извлечение ключевых слов
keywords = kw_model.extract_keywords(
    text,
    keyphrase_ngram_range=(1, 3),
    top_n=10,
    use_mmr=True,
    diversity=0.5
)
```

---

_Отчет создан: 2025-08-02_  
_Система: macOS Sequoia_  
_Python окружение: analyse-text проект_
