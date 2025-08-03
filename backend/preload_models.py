#!/usr/bin/env python3
"""
Скрипт для предварительной загрузки моделей для KeyBERT анализа
Основан на MODELS_LOCATION_REPORT.md
"""

import sys
import os
from sentence_transformers import SentenceTransformer

def preload_models():
    """Предварительная загрузка моделей"""
    
    print("🚀 Предварительная загрузка моделей для KeyBERT...")
    
    # Модели из MODELS_LOCATION_REPORT.md в порядке приоритета
    models_to_preload = [
        # Русскоязычные модели (работающие)
        ('cointegrated/rubert-tiny2', '115 MB', 'Легкая русская модель'),
        ('sismetanin/rubert-toxic-pikabu-2ch', '680 MB', 'Специализированная для токсичности'),
        
        # Многоязычные модели (загруженные и работающие)
        ('sentence-transformers/distiluse-base-multilingual-cased', '518 MB', 'Многоязычные эмбеддинги'),
        ('sentence-transformers/all-MiniLM-L6-v2', '87 MB', 'Компактные эмбеддинги'),
        ('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2', '458 MB', 'Текущая рабочая модель'),
    ]
    
    loaded_models = []
    failed_models = []
    
    for model_name, size, description in models_to_preload:
        try:
            print(f"\n📥 Загружаем {model_name} ({size}) - {description}")
            
            # Пытаемся загрузить модель
            model = SentenceTransformer(model_name)
            
            # Тестируем модель на простом тексте
            test_text = "Иван злится и кричит на Марию"
            embeddings = model.encode([test_text])
            
            print(f"✅ {model_name} успешно загружена и протестирована")
            print(f"   Размер эмбеддинга: {embeddings.shape}")
            
            loaded_models.append((model_name, size, description))
            
        except Exception as e:
            print(f"❌ Ошибка загрузки {model_name}: {e}")
            failed_models.append((model_name, size, description, str(e)))
    
    # Отчет о результатах
    print(f"\n📊 Результаты загрузки:")
    print(f"✅ Успешно загружено: {len(loaded_models)} моделей")
    print(f"❌ Не удалось загрузить: {len(failed_models)} моделей")
    
    if loaded_models:
        print(f"\n🎯 Успешно загруженные модели:")
        for model_name, size, description in loaded_models:
            print(f"   - {model_name} ({size}) - {description}")
    
    if failed_models:
        print(f"\n⚠️ Проблемные модели:")
        for model_name, size, description, error in failed_models:
            print(f"   - {model_name} ({size}) - {description}")
            print(f"     Ошибка: {error}")
    
    # Рекомендации
    print(f"\n💡 Рекомендации:")
    if loaded_models:
        best_model = loaded_models[0]
        print(f"   - Лучшая доступная модель: {best_model[0]}")
        print(f"   - Для KeyBERT будет использована первая доступная модель из списка")
    else:
        print(f"   - Ни одна модель не загружена! Проверьте подключение к интернету")
        print(f"   - Установите модели вручную или используйте fallback модели")
    
    return len(loaded_models) > 0


if __name__ == "__main__":
    try:
        success = preload_models()
        if success:
            print(f"\n🎉 Предварительная загрузка завершена успешно!")
            sys.exit(0)
        else:
            print(f"\n💥 Не удалось загрузить ни одной модели!")
            sys.exit(1)
    except Exception as e:
        print(f"\n💥 Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
