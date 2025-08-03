#!/usr/bin/env python3
"""
Тест сравнения разных моделей для KeyBERT анализа
"""

import asyncio
import sys
import os

# Добавляем путь к модулям приложения
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.nlp.analyzers.behavior_analyzer import BehaviorAnalyzer
from app.services.nlp.core.models import Character
from app.services.nlp.core.logger import SimpleNLPLogger


async def test_models_comparison():
    """Тест сравнения моделей"""
    
    print("🧪 Тестирование разных моделей для KeyBERT...")
    
    # Создаем логгер
    logger = SimpleNLPLogger("test_models")
    
    # Создаем анализатор
    analyzer = BehaviorAnalyzer(logger=logger)
    
    # Отключаем natasha для чистого тестирования KeyBERT
    analyzer.natasha_components = None
    
    print(f"✅ KeyBERT доступен: {analyzer.keybert_model is not None}")
    print(f"🎯 Используемая модель: {getattr(analyzer, 'current_model_name', 'unknown')}")
    print(f"❌ Natasha отключена для чистого тестирования KeyBERT")
    
    # Тестовый текст
    test_text = """
    Иван агрессивно злится и громко кричит на Марию. 
    Мария эмоционально плачет и быстро убегает от него.
    Петр решительно защищает Марию и строго командует Ивану остановиться.
    """
    
    # Создаем тестовых персонажей
    characters = [
        Character(id="char_1", name="Иван"),
        Character(id="char_2", name="Мария"),
        Character(id="char_3", name="Петр")
    ]
    
    print(f"\n📖 Тестовый текст: {test_text.strip()}")
    
    # Выполняем анализ
    print(f"\n🔍 Выполняем анализ поведения...")
    analyses, stats = await analyzer.analyze(test_text, characters)
    
    print(f"\n📊 Результаты анализа:")
    print(f"   Модель: {getattr(analyzer, 'current_model_name', 'unknown')}")
    print(f"   Всего анализов: {len(analyses)}")
    
    # Анализируем KeyBERT результаты
    keybert_analyses = [a for a in analyses if a.metadata.get('method') == 'keybert']
    print(f"   KeyBERT анализов: {len(keybert_analyses)}")
    
    if keybert_analyses:
        print(f"\n🎯 KeyBERT результаты:")
        for analysis in keybert_analyses:
            print(f"      - {analysis.character_name}: {analysis.action} ({analysis.behavior_type}) [уверенность: {analysis.confidence:.2f}]")
            if analysis.metadata.get('keyword'):
                print(f"        └─ ключевое слово: {analysis.metadata['keyword']}")
        
        # Статистика по типам поведения
        behavior_types = {}
        for analysis in keybert_analyses:
            if analysis.behavior_type not in behavior_types:
                behavior_types[analysis.behavior_type] = 0
            behavior_types[analysis.behavior_type] += 1
        
        print(f"\n📈 Распределение по типам поведения:")
        for behavior_type, count in behavior_types.items():
            print(f"      - {behavior_type}: {count}")
        
        # Проверяем качество классификации
        neutral_count = behavior_types.get('neutral', 0)
        total_count = len(keybert_analyses)
        quality_score = (total_count - neutral_count) / total_count if total_count > 0 else 0
        
        print(f"\n⭐ Оценка качества:")
        print(f"      - Всего результатов: {total_count}")
        print(f"      - Нейтральных: {neutral_count}")
        print(f"      - Качество классификации: {quality_score:.2%}")
        
        return quality_score > 0.5  # Ожидаем минимум 50% не-нейтральных результатов
    
    else:
        print(f"❌ KeyBERT не нашел результатов")
        return False


if __name__ == "__main__":
    try:
        result = asyncio.run(test_models_comparison())
        if result:
            print(f"\n🎉 Модель работает хорошо!")
            sys.exit(0)
        else:
            print(f"\n⚠️ Модель нуждается в улучшениях!")
            sys.exit(1)
    except Exception as e:
        print(f"\n💥 Ошибка при выполнении тестов: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
