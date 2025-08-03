#!/usr/bin/env python3
"""
Тест улучшенного KeyBERT анализа в BehaviorAnalyzer
Проверяет работу KeyBERT с отключенной natasha
"""

import asyncio
import sys
import os

# Добавляем путь к модулям приложения
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.nlp.analyzers.behavior_analyzer import BehaviorAnalyzer
from app.services.nlp.core.models import Character
from app.services.nlp.core.logger import SimpleNLPLogger


async def test_keybert_improved():
    """Тест улучшенного KeyBERT анализа"""
    
    print("🧪 Тестирование улучшенного KeyBERT анализа...")
    
    # Создаем логгер
    logger = SimpleNLPLogger("test_keybert")
    
    # Создаем анализатор
    analyzer = BehaviorAnalyzer(logger=logger)
    
    # Принудительно отключаем natasha для тестирования KeyBERT
    analyzer.natasha_components = None
    
    print(f"✅ KeyBERT доступен: {analyzer.keybert_model is not None}")
    print(f"❌ Natasha отключена: {analyzer.natasha_components is None}")
    
    # Расширенный тестовый текст с большим количеством поведенческих паттернов
    test_text = """
    Иван агрессивно злится и громко кричит на Марию. Он сильно бьет кулаком по столу.
    Мария эмоционально плачет и быстро убегает от него в страхе.
    Петр решительно защищает Марию и строго командует Ивану немедленно остановиться.
    Анна весело смеется и нежно обнимает Петра за его храбрость и доброту.
    Сергей покорно просит прощения и тихо подчиняется старшим.
    Ольга осторожно прячется за дверью и боязливо избегает конфликта.
    """
    
    # Создаем тестовых персонажей
    characters = [
        Character(id="char_1", name="Иван"),
        Character(id="char_2", name="Мария"),
        Character(id="char_3", name="Петр"),
        Character(id="char_4", name="Анна"),
        Character(id="char_5", name="Сергей"),
        Character(id="char_6", name="Ольга")
    ]
    
    print(f"\n📖 Тестовый текст: {test_text.strip()}")
    print(f"👥 Персонажи: {[char.name for char in characters]}")
    
    # Выполняем анализ
    print(f"\n🔍 Выполняем анализ поведения (только KeyBERT)...")
    analyses, stats = await analyzer.analyze(test_text, characters)
    
    print(f"\n📊 Статистика анализа:")
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print(f"\n🎯 Найдено анализов поведения: {len(analyses)}")
    
    # Группируем результаты по методам
    methods_results = {}
    for analysis in analyses:
        method = analysis.metadata.get('method', 'rule_based')
        if method not in methods_results:
            methods_results[method] = []
        methods_results[method].append(analysis)
    
    print(f"\n📈 Результаты по методам:")
    for method, method_analyses in methods_results.items():
        print(f"\n   🔧 {method.upper()} ({len(method_analyses)} результатов):")
        for analysis in method_analyses:
            print(f"      - {analysis.character_name}: {analysis.action} ({analysis.behavior_type}) [уверенность: {analysis.confidence:.2f}]")
            if analysis.metadata.get('keyword'):
                print(f"        └─ ключевое слово: {analysis.metadata['keyword']}")
            if analysis.metadata.get('original_confidence'):
                print(f"        └─ исходная уверенность KeyBERT: {analysis.metadata['original_confidence']:.2f}")
    
    # Специальная проверка KeyBERT
    keybert_analyses = [a for a in analyses if a.metadata.get('method') == 'keybert']
    print(f"\n🔬 Детальный анализ KeyBERT результатов:")
    print(f"   Найдено KeyBERT анализов: {len(keybert_analyses)}")
    
    if keybert_analyses:
        # Анализ по типам поведения
        behavior_types = {}
        for analysis in keybert_analyses:
            if analysis.behavior_type not in behavior_types:
                behavior_types[analysis.behavior_type] = 0
            behavior_types[analysis.behavior_type] += 1
        
        print(f"   Распределение по типам поведения:")
        for behavior_type, count in behavior_types.items():
            print(f"      - {behavior_type}: {count}")
        
        # Анализ по персонажам
        character_analyses = {}
        for analysis in keybert_analyses:
            if analysis.character_name not in character_analyses:
                character_analyses[analysis.character_name] = 0
            character_analyses[analysis.character_name] += 1
        
        print(f"   Распределение по персонажам:")
        for char_name, count in character_analyses.items():
            print(f"      - {char_name}: {count}")
        
        # Средняя уверенность
        avg_confidence = sum(a.confidence for a in keybert_analyses) / len(keybert_analyses)
        print(f"   Средняя уверенность: {avg_confidence:.2f}")
        
        # Примеры лучших результатов
        best_analyses = sorted(keybert_analyses, key=lambda x: x.confidence, reverse=True)[:5]
        print(f"   Топ-5 результатов по уверенности:")
        for i, analysis in enumerate(best_analyses, 1):
            print(f"      {i}. {analysis.character_name}: {analysis.action} ({analysis.behavior_type}) - {analysis.confidence:.2f}")
    
    # Сравнение с ожидаемыми результатами
    expected_behaviors = {
        'иван': ['aggressive', 'злится', 'кричит', 'бьет'],
        'мария': ['emotional', 'passive', 'плачет', 'убегает'],
        'петр': ['protective', 'dominant', 'защищает', 'командует'],
        'анна': ['emotional', 'protective', 'смеется', 'обнимает'],
        'сергей': ['submissive', 'просит', 'подчиняется'],
        'ольга': ['passive', 'прячется', 'избегает']
    }
    
    print(f"\n🎯 Проверка ожидаемых результатов:")
    for char_name, expected in expected_behaviors.items():
        char_analyses = [a for a in keybert_analyses if a.character_name == char_name]
        found_behaviors = [a.behavior_type for a in char_analyses]
        found_actions = [a.action for a in char_analyses]
        
        print(f"   {char_name.capitalize()}:")
        print(f"      Ожидаемые типы: {[b for b in expected if b in ['aggressive', 'passive', 'dominant', 'submissive', 'protective', 'emotional']]}")
        print(f"      Найденные типы: {list(set(found_behaviors))}")
        print(f"      Найденные действия: {found_actions}")
    
    print(f"\n✅ Тест завершен!")
    return len(keybert_analyses) > 5  # Ожидаем минимум 5 KeyBERT результатов


if __name__ == "__main__":
    try:
        result = asyncio.run(test_keybert_improved())
        if result:
            print(f"\n🎉 KeyBERT анализ работает хорошо!")
            sys.exit(0)
        else:
            print(f"\n⚠️ KeyBERT анализ нуждается в дополнительных улучшениях!")
            sys.exit(1)
    except Exception as e:
        print(f"\n💥 Ошибка при выполнении тестов: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
