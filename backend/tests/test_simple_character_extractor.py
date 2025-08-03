"""
Тестовый скрипт для простого экстрактора персонажей
"""

import asyncio
import sys
import os

# Добавляем путь к модулям приложения
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.simple_character_extractor import (
    extract_characters_sync,
    extract_characters_async,
    print_characters_summary
)

def test_with_sample_text():
    """Тест с примером текста"""
    
    sample_text = """
    Анна Каренина вошла в гостиную. Вронский встал ей навстречу.
    - Добро пожаловать, - сказал граф Вронский.
    Анна улыбнулась. В углу сидел Левин, читая книгу.
    Кити тихо играла на пианино. Стива Облонский разговаривал с князем Щербацким.
    Долли наблюдала за детьми. Алексей Александрович работал в кабинете.
    """
    
    print("🧪 ТЕСТ ПРОСТОГО ЭКСТРАКТОРА ПЕРСОНАЖЕЙ")
    print("=" * 50)
    print(f"Текст для анализа:\n{sample_text}")
    print("=" * 50)
    
    # Синхронный тест
    print("\n🔄 Синхронное извлечение персонажей...")
    result = extract_characters_sync(sample_text)
    print_characters_summary(result)

async def test_async_with_sample_text():
    """Асинхронный тест с примером текста"""
    
    sample_text = """
    В доме Ростовых собрались гости. Наташа Ростова танцевала с Андреем Болконским.
    Пьер Безухов стоял у окна и размышлял о жизни. Старый граф Ростов принимал гостей.
    Соня тихо сидела в углу. Николай Ростов рассказывал о войне.
    Марья Дмитриевна Ахросимова строго следила за порядком.
    """
    
    print("\n🧪 АСИНХРОННЫЙ ТЕСТ")
    print("=" * 50)
    print(f"Текст для анализа:\n{sample_text}")
    print("=" * 50)
    
    print("\n🔄 Асинхронное извлечение персонажей...")
    result = await extract_characters_async(sample_text)
    print_characters_summary(result)

def test_with_file():
    """Тест с файлом"""
    
    file_path = "books/txt/test_text.txt"
    
    if not os.path.exists(file_path):
        print(f"❌ Файл {file_path} не найден")
        return
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        print(f"\n🧪 ТЕСТ С ФАЙЛОМ: {file_path}")
        print("=" * 50)
        print(f"Размер текста: {len(text)} символов")
        print("=" * 50)
        
        result = extract_characters_sync(text)
        print_characters_summary(result)
        
    except Exception as e:
        print(f"❌ Ошибка чтения файла: {e}")

def compare_with_original():
    """Сравнение с оригинальным модулем"""
    
    sample_text = """
    Князь Андрей Болконский приехал в имение. Его встретила княжна Марья.
    Старый князь Болконский был недоволен. Маленький Николенька играл в саду.
    Лиза, жена Андрея, ждала ребенка. Доктор осматривал больного.
    """
    
    print("\n🔄 СРАВНЕНИЕ С ОРИГИНАЛЬНЫМ МОДУЛЕМ")
    print("=" * 50)
    
    # Тест нового модуля
    print("📝 Результат ПРОСТОГО экстрактора:")
    result_simple = extract_characters_sync(sample_text)
    print_characters_summary(result_simple)
    
    # Попытка сравнить с оригинальным (если доступен)
    try:
        from app.services.nlp_processing import process_text_for_analysis
        
        print("\n📝 Результат ОРИГИНАЛЬНОГО модуля:")
        result_original = process_text_for_analysis(sample_text)
        
        print(f"Найдено персонажей: {len(result_original.characters)}")
        for char in result_original.characters:
            print(f"- {char.name} (важность: {char.importance_score:.2f})")
            
    except Exception as e:
        print(f"❌ Оригинальный модуль недоступен: {e}")

def main():
    """Основная функция тестирования"""
    
    print("🚀 ЗАПУСК ТЕСТОВ ПРОСТОГО ЭКСТРАКТОРА ПЕРСОНАЖЕЙ")
    print("=" * 60)
    
    # Синхронный тест
    test_with_sample_text()
    
    # Асинхронный тест
    asyncio.run(test_async_with_sample_text())
    
    # Тест с файлом
    test_with_file()
    
    # Сравнение с оригинальным модулем
    compare_with_original()
    
    print("\n✅ ВСЕ ТЕСТЫ ЗАВЕРШЕНЫ")

if __name__ == "__main__":
    main()
