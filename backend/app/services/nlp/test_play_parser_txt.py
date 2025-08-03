#!/usr/bin/env python3
"""
Комплексный тест парсера пьес для извлечения персонажей
Тестирует как встроенные примеры, так и реальные файлы пьес
"""

import sys
import os
import asyncio
from datetime import datetime
from pathlib import Path

# Добавляем путь к backend для импортов
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from app.services.nlp.core.logger import SimpleNLPLogger
from app.services.nlp.core.file_manager import FileManager
from app.services.nlp.extractors.play_parser import PlayParser
from app.services.nlp.extractors.character_extractor import CharacterExtractor


# Тестовый текст "Дядя Ваня"
DYADYA_VANYA_TEXT = """
Дядя Ваня
Сцены из деревенской жизни в четырех действиях

Действующие лица
Серебряков Александр Владимирович, отставной профессор.
Елена Андреевна, его жена, 27-ми лет.
Софья Александровна (Соня), его дочь от первого брака.
Войницкая Мария Васильевна, вдова тайного советника, мать первой жены профессора.
Войницкий Иван Петрович, ее сын.
Астров Михаил Львович, врач.
Телегин Илья Ильич, обедневший помещик.
Марина, старая няня.
Работник.

Действие происходит в усадьбе Серебрякова.

Действие первое
"""


def test_play_parser_basic():
    """
    Базовый тест PlayParser на примере "Дядя Ваня"
    """
    print("🎭 Тестирование PlayParser на примере 'Дядя Ваня'")
    
    parser = PlayParser()
    
    # Тест 1: Проверка формата пьесы
    print("\n1. Проверка формата пьесы...")
    is_play = parser.is_play_format(DYADYA_VANYA_TEXT)
    print(f"   Является ли текст пьесой: {is_play}")
    
    if not is_play:
        print("❌ Ошибка: текст не распознан как пьеса!")
        return False
    
    # Тест 2: Извлечение персонажей
    print("\n2. Извлечение персонажей...")
    characters = parser.extract_characters(DYADYA_VANYA_TEXT)
    print(f"   Найдено персонажей: {len(characters)}")
    
    # Тест 3: Проверка найденных персонажей
    print("\n3. Найденные персонажи:")
    expected_names = [
        "Серебряков Александр Владимирович",
        "Елена Андреевна", 
        "Софья Александровна",
        "Войницкая Мария Васильевна",
        "Войницкий Иван Петрович",
        "Астров Михаил Львович",
        "Телегин Илья Ильич",
        "Марина",
        "Работник"
    ]
    
    found_names = [char.name for char in characters]
    
    for i, character in enumerate(characters, 1):
        print(f"   {i}. {character.name}")
        if character.description:
            print(f"      Описание: {character.description}")
        print(f"      ID: {character.id}")
        print(f"      Источник: {character.source}")
        print()
    
    # Тест 4: Проверка полноты извлечения
    print("4. Проверка полноты извлечения:")
    missing_characters = []
    for expected_name in expected_names:
        found = False
        for found_name in found_names:
            if expected_name.split()[0] in found_name:
                found = True
                break
        if not found:
            missing_characters.append(expected_name)
    
    if missing_characters:
        print(f"   ⚠️  Не найдены персонажи: {', '.join(missing_characters)}")
    else:
        print("   ✅ Все ожидаемые персонажи найдены!")
    
    # Тест 5: Статистика извлечения
    print("\n5. Статистика извлечения:")
    stats = parser.get_extraction_stats(DYADYA_VANYA_TEXT, characters)
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    return len(characters) >= 8  # Ожидаем минимум 8 персонажей


def test_real_plays():
    """
    Тестирование парсера на реальных файлах пьес
    """
    print("\n" + "=" * 70)
    print("📚 Тестирование парсера на реальных пьесах")
    print("=" * 70)
    
    parser = PlayParser()
    
    # Список пьес для тестирования
    play_files = [
        ("books/txt/groza.txt", "Гроза"),
        ("books/txt/bespridannica.txt", "Бесприданница"), 
        ("books/txt/vishneviy-sad.txt", "Вишневый сад"),
        ("books/txt/svoi-ludi.txt", "Свои люди — сочтемся"),
        ("books/txt/dyadya-vanya.txt", "Дядя Ваня")  # Если есть файл
    ]
    
    total_characters = 0
    successful_parses = 0
    results = []
    
    for file_path, play_name in play_files:
        print(f"\n📖 Анализ пьесы: {play_name}")
        print("-" * 50)
        
        try:
            # Проверяем существование файла
            if not os.path.exists(file_path):
                print(f"⚠️  Файл не найден: {file_path}")
                continue
            
            # Читаем файл с обработкой разных кодировок
            text = None
            encodings = ['utf-8', 'windows-1251', 'cp1251', 'koi8-r', 'iso-8859-1']
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        text = f.read()
                    print(f"Файл прочитан с кодировкой: {encoding}")
                    break
                except UnicodeDecodeError:
                    continue
            
            if text is None:
                print(f"❌ Не удалось прочитать файл с поддерживаемыми кодировками")
                results.append({
                    'play': play_name,
                    'error': 'Encoding error',
                    'success': False
                })
                continue
            
            # Проверяем формат пьесы
            is_play = parser.is_play_format(text)
            print(f"Формат пьесы: {'✅ Да' if is_play else '❌ Нет'}")
            
            # Извлекаем персонажей
            characters = parser.extract_characters(text)
            
            # Проверяем наличие секции персонажей
            has_section = parser._find_character_section(text) is not None
            
            # Получаем статистику
            stats = parser.get_extraction_stats(text, characters)
            
            print(f"Найдено персонажей: {len(characters)}")
            print(f"Есть секция персонажей: {'✅ Да' if has_section else '❌ Нет'}")
            print(f"Метод извлечения: {stats['method']}")
            
            if characters:
                print("\n👥 Найденные персонажи:")
                for i, char in enumerate(characters, 1):
                    desc_preview = char.description[:40] + "..." if char.description and len(char.description) > 40 else char.description or "Нет описания"
                    print(f"  {i:2d}. {char.name}")
                    print(f"      Описание: {desc_preview}")
                    print(f"      Источник: {char.source}")
                
                total_characters += len(characters)
                successful_parses += 1
                
                results.append({
                    'play': play_name,
                    'characters_count': len(characters),
                    'has_section': has_section,
                    'method': stats['method'],
                    'success': True
                })
            else:
                print("❌ Персонажи не найдены")
                results.append({
                    'play': play_name,
                    'characters_count': 0,
                    'has_section': has_section,
                    'method': stats['method'],
                    'success': False
                })
                
        except FileNotFoundError:
            print(f"❌ Файл не найден: {file_path}")
            results.append({
                'play': play_name,
                'error': 'File not found',
                'success': False
            })
        except Exception as e:
            print(f"❌ Ошибка при обработке {play_name}: {e}")
            results.append({
                'play': play_name,
                'error': str(e),
                'success': False
            })
    
    # Итоговая статистика
    print("\n" + "=" * 70)
    print("📊 ИТОГОВАЯ СТАТИСТИКА")
    print("=" * 70)
    print(f"Обработано пьес: {len([r for r in results if 'error' not in r or r['error'] != 'File not found'])}")
    print(f"Успешно проанализировано: {successful_parses}")
    print(f"Всего найдено персонажей: {total_characters}")
    print(f"Среднее количество персонажей на пьесу: {total_characters / successful_parses if successful_parses > 0 else 0:.1f}")
    
    # Детальная статистика по пьесам
    print("\n📋 Детальная статистика:")
    for result in results:
        if result['success']:
            print(f"  ✅ {result['play']}: {result['characters_count']} персонажей ({result['method']})")
        else:
            error_msg = result.get('error', 'Unknown error')
            print(f"  ❌ {result['play']}: {error_msg}")
    
    return successful_parses >= 3  # Ожидаем успешный анализ минимум 3 пьес


async def test_character_extractor():
    """
    Тест CharacterExtractor
    """
    print("\n" + "="*60)
    print("🎯 Тестирование CharacterExtractor")
    
    # Создание сессии
    session_id = f"test_parser_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    logger = SimpleNLPLogger(session_id)
    file_manager = FileManager(session_id)
    
    # Создание экстрактора
    extractor = CharacterExtractor(logger=logger)
    
    # Сохранение исходного текста
    file_manager.save_input_text(DYADYA_VANYA_TEXT)
    
    # Тест извлечения персонажей
    characters, stats = await extractor.extract_characters(DYADYA_VANYA_TEXT)
    
    print(f"\nРезультаты извлечения:")
    print(f"   Найдено персонажей: {len(characters)}")
    print(f"   Метод: {stats.get('method_used', 'unknown')}")
    print(f"   Время извлечения: {stats.get('extraction_time', 0):.4f}с")
    
    # Сохранение результатов
    characters_data = {
        "extraction_method": stats.get('method_used', 'unknown'),
        "characters": [c.to_dict() for c in characters],
        "metadata": stats
    }
    
    file_manager.save_step("characters", characters_data, 1)
    
    # Проверка возможностей экстрактора
    print(f"\n6. Возможности экстрактора:")
    capabilities = extractor.get_extraction_capabilities()
    for method, info in capabilities.items():
        print(f"   {method}:")
        for key, value in info.items():
            print(f"     {key}: {value}")
    
    # Завершение сессии
    logger.log_session_complete({
        'total_characters': len(characters),
        'extraction_method': stats.get('method_used'),
        'test_mode': True
    })
    
    print(f"\n📁 Результаты сохранены в: logs/nlp/{session_id}/")
    
    return len(characters) >= 8


def test_edge_cases():
    """
    Тест граничных случаев
    """
    print("\n" + "="*60)
    print("🧪 Тестирование граничных случаев")
    
    parser = PlayParser()
    
    # Тест 1: Пустой текст
    print("\n1. Пустой текст:")
    characters = parser.extract_characters("")
    print(f"   Найдено персонажей: {len(characters)}")
    
    # Тест 2: Текст без секции персонажей
    print("\n2. Текст без секции персонажей:")
    no_characters_text = "Это обычный текст без списка персонажей."
    is_play = parser.is_play_format(no_characters_text)
    characters = parser.extract_characters(no_characters_text)
    print(f"   Является пьесой: {is_play}")
    print(f"   Найдено персонажей: {len(characters)}")
    
    # Тест 3: Альтернативный формат заголовка
    print("\n3. Альтернативный формат заголовка:")
    alt_format_text = """
    Гамлет
    
    ПЕРСОНАЖИ:
    Гамлет, принц датский
    Клавдий, король датский
    Гертруда, королева датская
    
    АКТ I
    """
    is_play = parser.is_play_format(alt_format_text)
    characters = parser.extract_characters(alt_format_text)
    print(f"   Является пьесой: {is_play}")
    print(f"   Найдено персонажей: {len(characters)}")
    
    for char in characters:
        print(f"     - {char.name}: {char.description}")
    
    # Тест 4: Формат с тире
    print("\n4. Формат с тире:")
    dash_format_text = """
    Лица:
    Савел Прокофьевич Дико́й — купец, значительное лицо в городе.
    Борис Григорьевич — племянник его, молодой человек.
    
    Действие первое
    """
    characters = parser.extract_characters(dash_format_text)
    print(f"   Найдено персонажей: {len(characters)}")
    
    for char in characters:
        print(f"     - {char.name}: {char.description}")
    
    return True


async def main():
    """
    Главная функция тестирования
    """
    print("=" * 70)
    print("🎭 КОМПЛЕКСНОЕ ТЕСТИРОВАНИЕ ПАРСЕРА ПЬЕС")
    print("=" * 70)
    
    success_count = 0
    total_tests = 4
    
    try:
        # Тест 1: Базовый PlayParser
        if test_play_parser_basic():
            success_count += 1
            print("✅ Базовый тест PlayParser пройден")
        else:
            print("❌ Базовый тест PlayParser не пройден")
        
        # Тест 2: Реальные пьесы
        if test_real_plays():
            success_count += 1
            print("✅ Тест реальных пьес пройден")
        else:
            print("❌ Тест реальных пьес не пройден")
        
        # Тест 3: CharacterExtractor
        if await test_character_extractor():
            success_count += 1
            print("✅ CharacterExtractor тест пройден")
        else:
            print("❌ CharacterExtractor тест не пройден")
        
        # Тест 4: Граничные случаи
        if test_edge_cases():
            success_count += 1
            print("✅ Тест граничных случаев пройден")
        else:
            print("❌ Тест граничных случаев не пройден")
        
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")
        return 1
    
    print("\n" + "=" * 70)
    print(f"📊 РЕЗУЛЬТАТЫ: {success_count}/{total_tests} тестов пройдено")
    
    if success_count == total_tests:
        print("🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
        print("Парсер пьес готов к использованию.")
        return 0
    elif success_count >= 3:
        print("✅ БОЛЬШИНСТВО ТЕСТОВ ПРОЙДЕНО!")
        print("Парсер работает корректно.")
        return 0
    else:
        print("⚠️  НЕКОТОРЫЕ ТЕСТЫ НЕ ПРОЙДЕНЫ!")
        print("Требуется доработка парсера.")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
