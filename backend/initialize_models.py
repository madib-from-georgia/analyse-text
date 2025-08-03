#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Утилита для инициализации и проверки NLP моделей
Автоматически загружает и тестирует все необходимые модели для системы анализа русской литературы
"""

import sys
import time
import threading
import os
from pathlib import Path

def show_loading_progress(model_name, stop_event):
    """Показывает анимированный прогресс загрузки модели"""
    spinner = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
    i = 0
    while not stop_event.is_set():
        sys.stdout.write(f'\r   {spinner[i % len(spinner)]} Загружается {model_name}...')
        sys.stdout.flush()
        time.sleep(0.1)
        i += 1
    sys.stdout.write('\r   ✅ Модель загружена!                    \n')
    sys.stdout.flush()

def show_test_progress(stop_event):
    """Показывает прогресс тестирования"""
    dots = ['   ', '.  ', '.. ', '...']
    i = 0
    while not stop_event.is_set():
        sys.stdout.write(f'\r   🧪 Тестируем модель{dots[i % len(dots)]}')
        sys.stdout.flush()
        time.sleep(0.3)
        i += 1
    sys.stdout.write('\r   ✅ Тестирование завершено!     \n')
    sys.stdout.flush()

def initialize_keybert_models():
    """Инициализация моделей KeyBERT"""
    print('🔧 Инициализация KeyBERT моделей...')
    
    try:
        from keybert import KeyBERT
        from sentence_transformers import SentenceTransformer
    except ImportError as e:
        print(f'❌ Ошибка импорта: {e}')
        print('💡 Установите зависимости: pip install keybert sentence-transformers')
        return False
    
    # Основная модель для русского языка
    model_name = 'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'
    
    try:
        print(f'📥 Загрузка основной модели: {model_name}')
        
        # Создаем событие для остановки анимации
        stop_event = threading.Event()
        
        # Запускаем анимацию прогресса
        progress_thread = threading.Thread(
            target=show_loading_progress,
            args=(model_name.split('/')[-1], stop_event)
        )
        progress_thread.daemon = True
        progress_thread.start()
        
        # Загружаем модель
        model = SentenceTransformer(model_name)
        kw_model = KeyBERT(model=model)
        
        # Останавливаем анимацию
        stop_event.set()
        progress_thread.join(timeout=1)
        
        # Тестируем модель
        test_text = '''
        Анна Каренина была замечательной женщиной, которая жила в высшем обществе
        Петербурга. Её красота и ум привлекали многих, но её сердце было разорвано
        между долгом перед семьей и страстной любовью к Вронскому.
        '''
        
        # Показываем прогресс тестирования
        test_stop = threading.Event()
        test_thread = threading.Thread(
            target=lambda: show_test_progress(test_stop)
        )
        test_thread.daemon = True
        test_thread.start()
        
        # Тестируем извлечение ключевых слов
        keywords = kw_model.extract_keywords(
            test_text,
            keyphrase_ngram_range=(1, 3),
            top_n=5,
            use_mmr=True,
            diversity=0.5
        )
        
        # Останавливаем анимацию тестирования
        test_stop.set()
        test_thread.join(timeout=1)
        
        if keywords and len(keywords) > 0:
            print('✅ KeyBERT модель успешно инициализирована!')
            print('📊 Тестовые результаты:')
            for keyword, score in keywords[:3]:
                print(f'   • {keyword}: {score:.3f}')
            return True
        else:
            print('⚠️  Модель загружена, но тестирование не прошло')
            return False
            
    except Exception as e:
        # Останавливаем анимацию в случае ошибки
        stop_event.set()
        progress_thread.join(timeout=1)
        
        print(f'❌ Ошибка инициализации KeyBERT: {str(e)[:100]}...')
        return False

def initialize_natasha_models():
    """Инициализация моделей Natasha"""
    print('\n🔧 Инициализация Natasha моделей...')
    
    try:
        from natasha import (
            Segmenter,
            MorphVocab,
            NewsEmbedding,
            NewsMorphTagger,
            NewsNERTagger,
            Doc
        )
    except ImportError as e:
        print(f'❌ Ошибка импорта: {e}')
        print('💡 Установите зависимости: pip install natasha')
        return False
    
    try:
        # Создаем событие для остановки анимации
        stop_event = threading.Event()
        
        # Запускаем анимацию прогресса
        progress_thread = threading.Thread(
            target=show_loading_progress,
            args=('Natasha', stop_event)
        )
        progress_thread.daemon = True
        progress_thread.start()
        
        # Инициализируем компоненты Natasha
        segmenter = Segmenter()
        morph_vocab = MorphVocab()
        emb = NewsEmbedding()
        morph_tagger = NewsMorphTagger(emb)
        ner_tagger = NewsNERTagger(emb)
        
        # Останавливаем анимацию
        stop_event.set()
        progress_thread.join(timeout=1)
        
        # Тестируем на простом тексте
        test_text = "Иван Петрович работает в Москве."
        
        # Показываем прогресс тестирования
        test_stop = threading.Event()
        test_thread = threading.Thread(
            target=lambda: show_test_progress(test_stop)
        )
        test_thread.daemon = True
        test_thread.start()
        
        # Создаем документ и анализируем
        doc = Doc(test_text)
        doc.segment(segmenter)
        doc.tag_morph(morph_tagger)
        doc.tag_ner(ner_tagger)
        
        # Останавливаем анимацию тестирования
        test_stop.set()
        test_thread.join(timeout=1)
        
        # Проверяем результаты
        if len(doc.tokens) > 0:
            print('✅ Natasha модели успешно инициализированы!')
            print(f'📊 Обработано токенов: {len(doc.tokens)}')
            print(f'📊 Найдено сущностей: {len(doc.spans)}')
            return True
        else:
            print('⚠️  Модели загружены, но тестирование не прошло')
            return False
            
    except Exception as e:
        # Останавливаем анимацию в случае ошибки
        stop_event.set()
        progress_thread.join(timeout=1)
        
        print(f'❌ Ошибка инициализации Natasha: {str(e)[:100]}...')
        return False

def initialize_other_models():
    """Инициализация остальных NLP моделей"""
    print('\n🔧 Проверка остальных NLP библиотек...')
    
    models_status = {}
    
    # Проверяем BERTopic
    try:
        from bertopic import BERTopic
        # Создаем простую модель для проверки
        topic_model = BERTopic(verbose=False)
        models_status['bertopic'] = True
        print('   ✅ BERTopic готов')
    except Exception as e:
        models_status['bertopic'] = False
        print(f'   ❌ BERTopic: {str(e)[:50]}...')
    
    # Проверяем Gensim
    try:
        from gensim import corpora, models
        models_status['gensim'] = True
        print('   ✅ Gensim готов')
    except Exception as e:
        models_status['gensim'] = False
        print(f'   ❌ Gensim: {str(e)[:50]}...')
    
    # Проверяем NetworkX
    try:
        import networkx as nx
        models_status['networkx'] = True
        print('   ✅ NetworkX готов')
    except Exception as e:
        models_status['networkx'] = False
        print(f'   ❌ NetworkX: {str(e)[:50]}...')
    
    # Проверяем VaderSentiment
    try:
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
        models_status['vaderSentiment'] = True
        print('   ✅ VaderSentiment готов')
    except Exception as e:
        models_status['vaderSentiment'] = False
        print(f'   ❌ VaderSentiment: {str(e)[:50]}...')
    
    # Проверяем TextStat
    try:
        import textstat
        models_status['textstat'] = True
        print('   ✅ TextStat готов')
    except Exception as e:
        models_status['textstat'] = False
        print(f'   ❌ TextStat: {str(e)[:50]}...')
    
    return models_status

def main():
    """Основная функция инициализации"""
    print("=" * 80)
    print("🚀 ИНИЦИАЛИЗАЦИЯ NLP МОДЕЛЕЙ ДЛЯ АНАЛИЗА РУССКОЙ ЛИТЕРАТУРЫ")
    print("=" * 80)
    
    # Проверяем, что мы в правильной директории
    if not os.path.exists('backend'):
        print("⚠️  Запустите скрипт из корневой директории проекта")
        return False
    
    success_count = 0
    total_count = 0
    
    # Инициализируем KeyBERT (основная модель)
    total_count += 1
    if initialize_keybert_models():
        success_count += 1
    
    # Инициализируем Natasha
    total_count += 1
    if initialize_natasha_models():
        success_count += 1
    
    # Проверяем остальные модели
    other_models = initialize_other_models()
    for model_name, status in other_models.items():
        total_count += 1
        if status:
            success_count += 1
    
    # Итоговый отчет
    print("\n" + "=" * 80)
    print("📊 ИТОГОВЫЙ ОТЧЕТ ИНИЦИАЛИЗАЦИИ")
    print("=" * 80)
    
    success_rate = (success_count / total_count) * 100
    print(f"Всего моделей: {total_count}")
    print(f"✅ Успешно инициализировано: {success_count}")
    print(f"❌ Ошибок: {total_count - success_count}")
    print(f"🎯 Процент готовности: {success_rate:.1f}%")
    
    if success_rate >= 80:
        print("\n🎉 Отлично! Система готова к работе.")
        print("💡 Можете запускать анализ русской литературы.")
    elif success_rate >= 60:
        print("\n👍 Хорошо! Большинство моделей готово.")
        print("💡 Некоторые функции могут быть недоступны.")
    else:
        print("\n⚠️  Требуется дополнительная настройка.")
        print("💡 Проверьте установку зависимостей: pip install -r requirements.txt")
    
    # Информация о моделях
    print(f"\n📁 Модели сохранены в: ~/.cache/huggingface/hub/")
    print(f"💾 Примерный размер: ~8-10 GB")
    
    return success_rate >= 80

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
