"""
Тест для проверки исправления обрезки текста в character_extractor
"""

import sys
import os

# Добавляем путь к модулям приложения
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.services.enhanced_character_analysis.extractors.character_extractor import CharacterExtractor

def test_text_truncation_fix():
    """Тест, проверяющий, что текст не обрезается"""
    
    # Создаем длинный текст (больше 3000 символов)
    long_text = "А" * 4000 + " Текст для проверки обрезки. "
    
    # Создаем экземпляр экстрактора (без AI роутера для простоты)
    # Мы просто проверим создание промпта
    class MockAIRouter:
        pass
    
    extractor = CharacterExtractor(MockAIRouter())
    
    # Создаем промпт
    prompt = extractor._create_extraction_prompt(long_text)
    
    # Проверяем, что весь текст присутствует в промпте
    if long_text in prompt:
        print("✅ ТЕСТ ПРОЙДЕН: Текст не обрезается")
        print(f"   Длина исходного текста: {len(long_text)} символов")
        print(f"   Длина промпта: {len(prompt)} символов")
        return True
    else:
        print("❌ ТЕСТ НЕ ПРОЙДЕН: Текст обрезается")
        print(f"   Длина исходного текста: {len(long_text)} символов")
        print(f"   Длина промпта: {len(prompt)} символов")
        return False

if __name__ == "__main__":
    print("🚀 ТЕСТ ИСПРАВЛЕНИЯ ОБРЕЗКИ ТЕКСТА")
    print("=" * 50)
    
    success = test_text_truncation_fix()
    
    print("\n" + "=" * 50)
    if success:
        print("✅ Все тесты пройдены успешно!")
    else:
        print("❌ Обнаружены проблемы с обрезкой текста")
