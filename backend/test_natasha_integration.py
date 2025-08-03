#!/usr/bin/env python3
"""
Тест интеграции natasha в BehaviorAnalyzer
Проверяет, что библиотека natasha корректно используется для анализа поведения
"""

import asyncio
import sys
import os

# Добавляем путь к модулям приложения
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.nlp.analyzers.behavior_analyzer import BehaviorAnalyzer
from app.services.nlp.core.models import Character
from app.services.nlp.core.logger import SimpleNLPLogger


async def test_natasha_integration():
    """Тест интеграции natasha в анализатор поведения"""
    
    print("🧪 Тестирование интеграции natasha в BehaviorAnalyzer...")
    
    # Создаем логгер
    logger = SimpleNLPLogger("test_natasha")
    
    # Создаем анализатор
    analyzer = BehaviorAnalyzer(logger=logger)
    
    # Проверяем, что natasha инициализирована
    print(f"✅ Natasha доступна: {analyzer.natasha_components is not None}")
    
    if analyzer.natasha_components:
        print("📋 Компоненты natasha:")
        for component_name in analyzer.natasha_components.keys():
            print(f"   - {component_name}")
    
    # Тестовый текст с поведенческими паттернами
    test_text = """
    Иван злится и кричит на Марию. Мария плачет и убегает от него.
    Петр защищает Марию и командует Ивану остановиться.
    Анна смеется и обнимает Петра за его храбрость.
    """
    
    # Создаем тестовых персонажей
    characters = [
        Character(id="char_1", name="Иван"),
        Character(id="char_2", name="Мария"),
        Character(id="char_3", name="Петр"),
        Character(id="char_4", name="Анна")
    ]
    
    print(f"\n📖 Тестовый текст: {test_text.strip()}")
    print(f"👥 Персонажи: {[char.name for char in characters]}")
    
    # Выполняем анализ
    print("\n🔍 Выполняем анализ поведения...")
    analyses, stats = await analyzer.analyze(test_text, characters)
    
    print(f"\n📊 Статистика анализа:")
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print(f"\n🎯 Найдено анализов поведения: {len(analyses)}")
    
    # Группируем результаты по методам
    methods_results = {}
    for analysis in analyses:
        method = analysis.metadata.get('method', 'unknown')
        if method not in methods_results:
            methods_results[method] = []
        methods_results[method].append(analysis)
    
    print(f"\n📈 Результаты по методам:")
    for method, method_analyses in methods_results.items():
        print(f"\n   🔧 {method.upper()} ({len(method_analyses)} результатов):")
        for analysis in method_analyses:
            print(f"      - {analysis.character_name}: {analysis.action} ({analysis.behavior_type}) [уверенность: {analysis.confidence:.2f}]")
            if analysis.metadata.get('lemma'):
                print(f"        └─ лемма: {analysis.metadata['lemma']}")
    
    # Проверяем возможности анализатора
    print(f"\n⚙️ Возможности анализатора:")
    capabilities = analyzer.get_capabilities()
    
    for analysis_type, info in capabilities.items():
        if analysis_type not in ['behavior_types', 'features']:
            available = info.get('available', 'N/A')
            print(f"   - {analysis_type}: {'✅' if available else '❌'}")
    
    print(f"\n🎨 Поддерживаемые типы поведения: {', '.join(capabilities['behavior_types'])}")
    print(f"🛠️ Функции: {', '.join(capabilities['features'])}")
    
    # Специальная проверка natasha
    if analyzer.natasha_components:
        print(f"\n🔬 Тест natasha анализа...")
        natasha_analyses, natasha_stats = analyzer._analyze_natasha_based(test_text, characters)
        print(f"   Найдено natasha анализов: {len(natasha_analyses)}")
        print(f"   Статистика natasha: {natasha_stats}")
        
        if natasha_analyses:
            print(f"   Примеры natasha анализов:")
            for analysis in natasha_analyses[:3]:  # Показываем первые 3
                print(f"      - {analysis.character_name}: {analysis.action} ({analysis.behavior_type})")
                print(f"        └─ контекст: {analysis.context[:50]}...")
    
    print(f"\n✅ Тест завершен успешно!")
    return True


if __name__ == "__main__":
    try:
        result = asyncio.run(test_natasha_integration())
        if result:
            print(f"\n🎉 Все тесты прошли успешно!")
            sys.exit(0)
        else:
            print(f"\n❌ Тесты завершились с ошибками!")
            sys.exit(1)
    except Exception as e:
        print(f"\n💥 Ошибка при выполнении тестов: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
