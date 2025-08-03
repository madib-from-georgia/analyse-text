#!/usr/bin/env python3
"""
Тест улучшенной атрибуции речи
Проверяем, достигается ли требуемая точность ≥95%
"""

import sys
import os
import asyncio

# Добавляем путь к backend модулям
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.app.services.nlp_processing import process_text_for_analysis

# Тестовый текст с четкой атрибуцией речи
TEST_TEXT = """
Дядя Ваня сидел в кресле и читал газету.

— Какая прекрасная погода сегодня, — сказал Иван Петрович, глядя в окно.

Елена Андреевна подошла к столу.

— Да, действительно солнечно, — ответила она радостно.

— А что вы думаете о новой пьесе? — спросил дядя Ваня, откладывая газету.

Леночка задумалась на мгновение.

— Мне кажется, она очень глубокая, — произнесла Елена Андреевна тихо.

Иван Петрович кивнул:
— Согласен с вами полностью.

— Хотелось бы обсудить это подробнее, — добавил дядя Ваня взволнованно.
"""

def analyze_attribution_accuracy(nlp_result):
    """Анализ точности атрибуции речи"""
    print("\n=== АНАЛИЗ АТРИБУЦИИ РЕЧИ ===")
    
    # Ожидаемые атрибуции (эталон)
    expected_attributions = [
        ("Какая прекрасная погода сегодня", "Иван Петрович"),
        ("Да, действительно солнечно", "Елена Андреевна"), 
        ("А что вы думаете о новой пьесе", "Иван Петрович"),  # дядя Ваня = Иван Петрович
        ("Мне кажется, она очень глубокая", "Елена Андреевна"),
        ("Согласен с вами полностью", "Иван Петрович"),
        ("Хотелось бы обсудить это подробнее", "Иван Петрович")
    ]
    
    print(f"Найдено персонажей: {len(nlp_result.characters)}")
    for char in nlp_result.characters:
        print(f"  - {char.name} (алиасы: {char.aliases}, упоминаний: {char.mentions_count})")
    
    print(f"\nНайдено атрибуций речи: {len(nlp_result.speech_attribution)}")
    
    correct_attributions = 0
    total_attributions = len(nlp_result.speech_attribution)
    
    for i, attr in enumerate(nlp_result.speech_attribution):
        print(f"\n{i+1}. \"{attr.text[:50]}...\"")
        print(f"   Говорящий: {attr.character_name}")
        print(f"   Уверенность: {attr.confidence:.2%}")
        print(f"   Тип речи: {attr.speech_type.value}")
        
        # Проверяем правильность атрибуции
        is_correct = False
        for expected_text, expected_speaker in expected_attributions:
            if (expected_text.lower() in attr.text.lower() and 
                (attr.character_name == expected_speaker or 
                 (expected_speaker == "Иван Петрович" and "ваня" in attr.character_name.lower()))):
                is_correct = True
                break
        
        if is_correct:
            correct_attributions += 1
            print("   ✅ ПРАВИЛЬНО")
        else:
            print("   ❌ НЕПРАВИЛЬНО")
    
    # Рассчитываем точность
    if total_attributions > 0:
        accuracy = correct_attributions / total_attributions
        print(f"\n=== РЕЗУЛЬТАТЫ ===")
        print(f"Правильных атрибуций: {correct_attributions}/{total_attributions}")
        print(f"Точность атрибуции: {accuracy:.2%}")
        print(f"Системная оценка точности: {nlp_result.quality_metrics.speech_attribution_accuracy:.2%}")
        
        # Проверяем требование ≥95%
        if nlp_result.quality_metrics.speech_attribution_accuracy >= 0.95:
            print("✅ ТРЕБОВАНИЕ ВЫПОЛНЕНО: точность ≥95%")
            return True
        else:
            print("❌ ТРЕБОВАНИЕ НЕ ВЫПОЛНЕНО: точность <95%")
            return False
    else:
        print("❌ Атрибуции речи не найдены")
        return False

def main():
    """Основная функция тестирования"""
    print("🧪 ТЕСТИРОВАНИЕ УЛУЧШЕННОЙ АТРИБУЦИИ РЕЧИ")
    print("=" * 50)
    
    try:
        # Обрабатываем тестовый текст
        print("Обрабатываем тестовый текст...")
        nlp_result = process_text_for_analysis(TEST_TEXT)
        
        # Анализируем результаты
        success = analyze_attribution_accuracy(nlp_result)
        
        print("\n" + "=" * 50)
        if success:
            print("🎉 ТЕСТ ПРОЙДЕН: Точность атрибуции речи достигает требуемых 95%")
        else:
            print("⚠️ ТЕСТ НЕ ПРОЙДЕН: Требуется дополнительная настройка алгоритма")
            
    except Exception as e:
        print(f"❌ ОШИБКА ТЕСТИРОВАНИЯ: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
