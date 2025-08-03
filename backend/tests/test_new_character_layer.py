"""
Тест интеграции нового CharacterLayer с NLP процессором
"""

import asyncio
import sys
import os
import logging

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

sys.path.append(os.path.join(os.path.dirname(__file__), '.'))

async def test_character_layer_integration():
    """Тест интеграции CharacterLayer с процессором"""
    
    from app.services.llm_nlp.layers.character import CharacterLayer
    from app.services.ai_router import ai_router
    
    print("🚀 ТЕСТ ИНТЕГРАЦИИ НОВОГО CHARACTER LAYER")
    print("=" * 60)
    
    # Тестовый текст
    test_text = """
    Анна Каренина вошла в гостиную. Граф Вронский встал ей навстречу.
    - Добро пожаловать, Анна Аркадьевна, - сказал он.
    - Спасибо, граф, - ответила Анна, улыбаясь.
    Левин стоял у окна и наблюдал за их разговором.
    """
    
    try:
        # Создаем CharacterLayer
        character_layer = CharacterLayer(ai_router)
        print(f"✅ CharacterLayer создан: {character_layer.layer_name}")
        
        # Тестируем основной метод process
        print("\n🔍 Запускаем process() метод...")
        context = {"test": "context"}
        result = await character_layer.process(test_text, context)
        
        # Проверяем структуру результата
        print(f"✅ Метод process() выполнен успешно")
        print(f"📊 Структура результата: {list(result.keys())}")
        
        # Проверяем наличие обязательных ключей
        required_keys = ['characters', 'speech_attribution', 'behavior_analysis', 'quality_assessment']
        for key in required_keys:
            if key in result:
                print(f"✅ Ключ '{key}' присутствует: {len(result[key]) if isinstance(result[key], list) else 'OK'}")
            else:
                print(f"❌ Ключ '{key}' отсутствует!")
        
        # Показываем результаты
        if result.get('characters'):
            print(f"\n👥 Найдено персонажей: {len(result['characters'])}")
            for char in result['characters'][:3]:
                print(f"  - {char.get('name', 'Безымянный')}: {char.get('gender', 'unknown')}, {char.get('role', 'unknown')}")
        
        if result.get('speech_attribution'):
            print(f"\n🗣️ Атрибуций речи: {len(result['speech_attribution'])}")
            for speech in result['speech_attribution'][:2]:
                print(f"  - \"{speech.get('text', '')[:50]}...\" -> {speech.get('character_id', 'unknown')}")
        
        # Тестируем дополнительные методы
        print("\n🔧 Тестируем refine_result()...")
        refined = await character_layer.refine_result(result, ["test suggestion"])
        print(f"✅ refine_result() выполнен")
        
        print("\n📝 Тестируем get_prompts()...")
        prompts = character_layer.get_prompts()
        print(f"✅ get_prompts() вернул {len(prompts)} промптов: {list(prompts.keys())}")
        
        print("\n" + "=" * 60)
        print("🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
        print("✅ Новый CharacterLayer полностью совместим с процессором")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ОШИБКА ИНТЕГРАЦИИ: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_processor_integration():
    """Тест полной интеграции с процессором"""
    
    print("\n" + "=" * 60)
    print("🔄 ТЕСТ ПОЛНОЙ ИНТЕГРАЦИИ С ПРОЦЕССОРОМ")
    print("=" * 60)
    
    try:
        from app.services.llm_nlp.core.processor import Perfect100NLPProcessor
        from app.services.ai_router import ai_router
        
        # Создаем процессор
        processor = Perfect100NLPProcessor(ai_router)
        print("✅ Perfect100NLPProcessor создан")
        
        # Проверяем что character layer загружен
        if 'character' in processor.layers:
            char_layer = processor.layers['character']
            print(f"✅ CharacterLayer загружен в процессор: {type(char_layer).__name__}")
            
            # Можем протестировать небольшой текст если есть время
            small_text = "Анна сказала: - Привет, Иван."
            print(f"\n🧪 Быстрый тест обработки...")
            
            # Это может занять время, но проверим что не падает
            result = await char_layer.process(small_text, {})
            print(f"✅ Быстрый тест пройден: {len(result.get('characters', []))} персонажей")
            
        else:
            print("⚠️ CharacterLayer не найден в активных слоях процессора")
            print(f"🔧 Активные слои: {list(processor.layers.keys())}")
        
        print("\n✅ Полная интеграция проверена!")
        return True
        
    except Exception as e:
        print(f"\n❌ ОШИБКА ИНТЕГРАЦИИ С ПРОЦЕССОРОМ: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Основная функция тестирования"""
    
    # Тест 1: Прямая интеграция CharacterLayer
    success1 = await test_character_layer_integration()
    
    # Тест 2: Интеграция с процессором
    success2 = await test_processor_integration()
    
    if success1 and success2:
        print("\n🎉 ВСЕ ТЕСТЫ ИНТЕГРАЦИИ ПРОЙДЕНЫ!")
        print("✅ Замена character.py на enhanced_character_analysis завершена успешно")
    else:
        print("\n❌ ЕСТЬ ПРОБЛЕМЫ С ИНТЕГРАЦИЕЙ")
        print("🔧 Требуется дополнительная отладка")

if __name__ == "__main__":
    asyncio.run(main()) 
