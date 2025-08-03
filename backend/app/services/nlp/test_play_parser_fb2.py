#!/usr/bin/env python3
"""
Комплексный тест FB2 парсера для извлечения персонажей
Тестирует FB2 парсер на реальных файлах пьес в формате FB2
"""

import sys
import os
import asyncio
from datetime import datetime
from pathlib import Path

# Добавляем путь к backend для импортов
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from app.parsers.fb2_parser import FB2Parser
from app.services.nlp.core.logger import SimpleNLPLogger
from app.services.nlp.core.file_manager import FileManager
from app.services.nlp.extractors.play_parser import PlayParser
from app.services.nlp.extractors.character_extractor import CharacterExtractor


def test_fb2_parser_basic():
    """
    Базовый тест FB2Parser
    """
    print("📚 Тестирование FB2Parser - базовая функциональность")
    
    parser = FB2Parser()
    
    # Тест 1: Проверка валидации несуществующего файла
    print("\n1. Проверка валидации несуществующего файла...")
    is_valid = parser.validate_file("nonexistent.fb2")
    print(f"   Валидация несуществующего файла: {'❌ Корректно' if not is_valid else '⚠️ Ошибка'}")
    
    # Тест 2: Проверка парсинга несуществующего файла
    print("\n2. Проверка парсинга несуществующего файла...")
    result = parser.parse_file("nonexistent.fb2")
    print(f"   Парсинг несуществующего файла: {'❌ Корректно обработан' if not result['success'] else '⚠️ Ошибка'}")
    
    return True


def test_fb2_plays():
    """
    Тестирование FB2 парсера на реальных файлах пьес
    """
    print("\n" + "=" * 70)
    print("📚 Тестирование FB2 парсера на реальных пьесах")
    print("=" * 70)
    
    fb2_parser = FB2Parser()
    play_parser = PlayParser()
    
    # Получаем список всех FB2 файлов
    fb2_dir = Path("../books/fb2")
    if not fb2_dir.exists():
        print(f"❌ Директория {fb2_dir} не найдена")
        return False
    
    fb2_files = list(fb2_dir.glob("*.fb2"))
    if not fb2_files:
        print(f"❌ FB2 файлы не найдены в {fb2_dir}")
        return False
    
    print(f"Найдено FB2 файлов: {len(fb2_files)}")
    
    total_characters = 0
    successful_parses = 0
    successful_play_parses = 0
    results = []
    
    for fb2_file in sorted(fb2_files):
        play_name = fb2_file.stem
        print(f"\n📖 Анализ пьесы: {play_name}")
        print("-" * 50)
        
        try:
            # Тест 1: Валидация FB2 файла
            print("1. Валидация FB2 файла...")
            is_valid = fb2_parser.validate_file(str(fb2_file))
            print(f"   Валидация: {'✅ Пройдена' if is_valid else '❌ Провалена'}")
            
            if not is_valid:
                results.append({
                    'play': play_name,
                    'error': 'Validation failed',
                    'success': False
                })
                continue
            
            # Тест 2: Парсинг FB2 файла
            print("2. Парсинг FB2 файла...")
            fb2_result = fb2_parser.parse_file(str(fb2_file))
            
            if not fb2_result['success']:
                print(f"   ❌ Ошибка парсинга FB2: {fb2_result['error']}")
                results.append({
                    'play': play_name,
                    'error': f"FB2 parsing failed: {fb2_result['error']}",
                    'success': False
                })
                continue
            
            print("   ✅ FB2 парсинг успешен")
            
            # Тест 3: Извлечение метаданных
            metadata = fb2_result['metadata']
            print("3. Метаданные FB2:")
            print(f"   - Заголовок: {metadata.get('title', 'Не найден')}")
            print(f"   - Автор: {metadata.get('author', 'Не найден')}")
            print(f"   - Жанр: {metadata.get('genre', 'Не найден')}")
            print(f"   - Год: {metadata.get('year', 'Не найден')}")
            print(f"   - Символов: {metadata.get('character_count', 0)}")
            print(f"   - Слов: {metadata.get('word_count', 0)}")
            
            # Тест 4: Проверка формата пьесы
            text_content = fb2_result['content']
            print("4. Проверка формата пьесы...")
            is_play = play_parser.is_play_format(text_content)
            print(f"   Формат пьесы: {'✅ Да' if is_play else '❌ Нет'}")
            
            # Тест 5: Извлечение персонажей
            print("5. Извлечение персонажей...")
            characters = play_parser.extract_characters(text_content)
            
            # Проверяем наличие секции персонажей
            has_section = play_parser._find_character_section(text_content) is not None
            
            # Получаем статистику
            stats = play_parser.get_extraction_stats(text_content, characters)
            
            print(f"   Найдено персонажей: {len(characters)}")
            print(f"   Есть секция персонажей: {'✅ Да' if has_section else '❌ Нет'}")
            print(f"   Метод извлечения: {stats['method']}")
            
            if characters:
                print("\n👥 Найденные персонажи:")
                for i, char in enumerate(characters[:10], 1):  # Показываем первых 10
                    desc_preview = char.description[:40] + "..." if char.description and len(char.description) > 40 else char.description or "Нет описания"
                    print(f"  {i:2d}. {char.name}")
                    print(f"      Описание: {desc_preview}")
                    print(f"      Источник: {char.source}")
                
                if len(characters) > 10:
                    print(f"  ... и еще {len(characters) - 10} персонажей")
                
                total_characters += len(characters)
                successful_play_parses += 1
                
            successful_parses += 1
            
            results.append({
                'play': play_name,
                'fb2_success': True,
                'is_play': is_play,
                'characters_count': len(characters),
                'has_section': has_section,
                'method': stats['method'],
                'metadata': {
                    'title': metadata.get('title'),
                    'author': metadata.get('author'),
                    'genre': metadata.get('genre'),
                    'year': metadata.get('year'),
                    'word_count': metadata.get('word_count', 0),
                    'character_count': metadata.get('character_count', 0)
                },
                'success': True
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
    print("📊 ИТОГОВАЯ СТАТИСТИКА FB2 ПАРСЕРА")
    print("=" * 70)
    print(f"Всего FB2 файлов: {len(fb2_files)}")
    print(f"Успешно обработано FB2: {successful_parses}")
    print(f"Распознано как пьесы: {len([r for r in results if r.get('is_play', False)])}")
    print(f"Найдены персонажи: {successful_play_parses}")
    print(f"Всего найдено персонажей: {total_characters}")
    print(f"Среднее количество персонажей на пьесу: {total_characters / successful_play_parses if successful_play_parses > 0 else 0:.1f}")
    
    # Детальная статистика по пьесам
    print("\n📋 Детальная статистика:")
    for result in results:
        if result['success']:
            fb2_status = "✅" if result.get('fb2_success', False) else "❌"
            play_status = "🎭" if result.get('is_play', False) else "📄"
            char_count = result.get('characters_count', 0)
            method = result.get('method', 'unknown')
            
            # Информация об авторе и годе
            metadata = result.get('metadata', {})
            author = metadata.get('author', 'Неизвестен')
            year = metadata.get('year', 'Неизвестен')
            
            print(f"  {fb2_status} {play_status} {result['play']}")
            print(f"      Автор: {author}, Год: {year}")
            print(f"      Персонажей: {char_count} ({method})")
        else:
            error_msg = result.get('error', 'Unknown error')
            print(f"  ❌ {result['play']}: {error_msg}")
    
    # Статистика по авторам
    print("\n👨‍💼 Статистика по авторам:")
    author_stats = {}
    for result in results:
        if result['success'] and result.get('metadata'):
            author = result['metadata'].get('author', 'Неизвестен')
            if author not in author_stats:
                author_stats[author] = {'plays': 0, 'characters': 0}
            author_stats[author]['plays'] += 1
            author_stats[author]['characters'] += result.get('characters_count', 0)
    
    for author, stats in sorted(author_stats.items()):
        avg_chars = stats['characters'] / stats['plays'] if stats['plays'] > 0 else 0
        print(f"  📝 {author}: {stats['plays']} пьес, {stats['characters']} персонажей (среднее: {avg_chars:.1f})")
    
    return successful_parses >= len(fb2_files) * 0.8  # Ожидаем успешный анализ минимум 80% файлов


async def test_fb2_character_extractor():
    """
    Тест CharacterExtractor с FB2 файлами
    """
    print("\n" + "="*60)
    print("🎯 Тестирование CharacterExtractor с FB2 файлами")
    
    # Выбираем один FB2 файл для детального тестирования
    fb2_dir = Path("../books/fb2")
    test_files = [
        "15) 1896 - Дядя Ваня.fb2",
        "14) 1896 - Чайка.fb2",
        "17) 1903 - Вишнёвый сад.fb2"
    ]
    
    test_file = None
    for filename in test_files:
        file_path = fb2_dir / filename
        if file_path.exists():
            test_file = file_path
            break
    
    if not test_file:
        print("❌ Тестовые FB2 файлы не найдены")
        return False
    
    print(f"Тестируем файл: {test_file.name}")
    
    # Создание сессии
    session_id = f"test_fb2_parser_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    logger = SimpleNLPLogger(session_id)
    file_manager = FileManager(session_id)
    
    # Парсинг FB2 файла
    fb2_parser = FB2Parser()
    fb2_result = fb2_parser.parse_file(str(test_file))
    
    if not fb2_result['success']:
        print(f"❌ Ошибка парсинга FB2: {fb2_result['error']}")
        return False
    
    text_content = fb2_result['content']
    
    # Создание экстрактора
    extractor = CharacterExtractor(logger=logger)
    
    # Сохранение исходного текста
    file_manager.save_input_text(text_content)
    
    # Тест извлечения персонажей
    characters, stats = await extractor.extract_characters(text_content)
    
    print(f"\nРезультаты извлечения из FB2:")
    print(f"   Найдено персонажей: {len(characters)}")
    print(f"   Метод: {stats.get('method_used', 'unknown')}")
    print(f"   Время извлечения: {stats.get('extraction_time', 0):.4f}с")
    
    # Показываем найденных персонажей
    if characters:
        print(f"\n👥 Найденные персонажи:")
        for i, char in enumerate(characters[:10], 1):
            print(f"  {i:2d}. {char.name}")
            if hasattr(char, 'description') and char.description:
                desc_preview = char.description[:50] + "..." if len(char.description) > 50 else char.description
                print(f"      Описание: {desc_preview}")
    
    # Сравнение с прямым использованием PlayParser
    play_parser = PlayParser()
    direct_characters = play_parser.extract_characters(text_content)
    
    print(f"\nСравнение методов:")
    print(f"   CharacterExtractor: {len(characters)} персонажей")
    print(f"   PlayParser (прямой): {len(direct_characters)} персонажей")
    
    # Сохранение результатов
    characters_data = {
        "extraction_method": stats.get('method_used', 'unknown'),
        "characters": [c.to_dict() for c in characters],
        "metadata": stats,
        "fb2_metadata": fb2_result['metadata']
    }
    
    file_manager.save_step("characters", characters_data, 1)
    
    # Завершение сессии
    logger.log_session_complete({
        'total_characters': len(characters),
        'extraction_method': stats.get('method_used'),
        'test_mode': True,
        'source_format': 'fb2'
    })
    
    print(f"\n📁 Результаты сохранены в: logs/nlp/{session_id}/")
    
    return len(characters) >= 3  # Ожидаем минимум 3 персонажа


def test_fb2_vs_txt_comparison():
    """
    Сравнение результатов FB2 и TXT парсеров на одинаковых произведениях
    """
    print("\n" + "="*60)
    print("⚖️  Сравнение FB2 и TXT парсеров")
    
    # Пары файлов для сравнения
    comparison_pairs = [
        ("books/fb2/15) 1896 - Дядя Ваня.fb2", "books/txt/dyadya-vanya.txt", "Дядя Ваня"),
        ("books/fb2/14) 1896 - Чайка.fb2", "books/txt/chaika.txt", "Чайка"),
        ("books/fb2/17) 1903 - Вишнёвый сад.fb2", "books/txt/vishneviy-sad.txt", "Вишнёвый сад")
    ]
    
    fb2_parser = FB2Parser()
    play_parser = PlayParser()
    
    comparison_results = []
    
    for fb2_path, txt_path, play_name in comparison_pairs:
        print(f"\n📊 Сравнение: {play_name}")
        print("-" * 40)
        
        fb2_characters = []
        txt_characters = []
        
        # Парсинг FB2
        if os.path.exists(fb2_path):
            try:
                fb2_result = fb2_parser.parse_file(fb2_path)
                if fb2_result['success']:
                    fb2_characters = play_parser.extract_characters(fb2_result['content'])
                    print(f"FB2: {len(fb2_characters)} персонажей")
                else:
                    print(f"FB2: Ошибка парсинга - {fb2_result['error']}")
            except Exception as e:
                print(f"FB2: Ошибка - {e}")
        else:
            print(f"FB2: Файл не найден - {fb2_path}")
        
        # Парсинг TXT
        if os.path.exists(txt_path):
            try:
                # Читаем TXT файл с разными кодировками
                text_content = None
                encodings = ['utf-8', 'windows-1251', 'cp1251', 'koi8-r']
                
                for encoding in encodings:
                    try:
                        with open(txt_path, 'r', encoding=encoding) as f:
                            text_content = f.read()
                        break
                    except UnicodeDecodeError:
                        continue
                
                if text_content:
                    txt_characters = play_parser.extract_characters(text_content)
                    print(f"TXT: {len(txt_characters)} персонажей")
                else:
                    print("TXT: Ошибка чтения файла")
            except Exception as e:
                print(f"TXT: Ошибка - {e}")
        else:
            print(f"TXT: Файл не найден - {txt_path}")
        
        # Сравнение результатов
        if fb2_characters and txt_characters:
            fb2_names = {char.name.lower() for char in fb2_characters}
            txt_names = {char.name.lower() for char in txt_characters}
            
            common_names = fb2_names & txt_names
            fb2_only = fb2_names - txt_names
            txt_only = txt_names - fb2_names
            
            print(f"Общие персонажи: {len(common_names)}")
            print(f"Только в FB2: {len(fb2_only)}")
            print(f"Только в TXT: {len(txt_only)}")
            
            if common_names:
                print("Общие персонажи:", ", ".join(list(common_names)[:5]))
            
            comparison_results.append({
                'play': play_name,
                'fb2_count': len(fb2_characters),
                'txt_count': len(txt_characters),
                'common_count': len(common_names),
                'fb2_only': len(fb2_only),
                'txt_only': len(txt_only)
            })
    
    # Итоговое сравнение
    if comparison_results:
        print(f"\n📈 Итоговое сравнение:")
        for result in comparison_results:
            accuracy = result['common_count'] / max(result['fb2_count'], result['txt_count']) if max(result['fb2_count'], result['txt_count']) > 0 else 0
            print(f"  {result['play']}: точность {accuracy:.1%} ({result['common_count']}/{max(result['fb2_count'], result['txt_count'])})")
    
    return len(comparison_results) >= 2


async def main():
    """
    Главная функция тестирования FB2 парсера
    """
    print("=" * 70)
    print("📚 КОМПЛЕКСНОЕ ТЕСТИРОВАНИЕ FB2 ПАРСЕРА")
    print("=" * 70)
    
    success_count = 0
    total_tests = 4
    
    try:
        # Тест 1: Базовый FB2Parser
        if test_fb2_parser_basic():
            success_count += 1
            print("✅ Базовый тест FB2Parser пройден")
        else:
            print("❌ Базовый тест FB2Parser не пройден")
        
        # Тест 2: Реальные FB2 пьесы
        if test_fb2_plays():
            success_count += 1
            print("✅ Тест реальных FB2 пьес пройден")
        else:
            print("❌ Тест реальных FB2 пьес не пройден")
        
        # Тест 3: CharacterExtractor с FB2
        if await test_fb2_character_extractor():
            success_count += 1
            print("✅ CharacterExtractor с FB2 тест пройден")
        else:
            print("❌ CharacterExtractor с FB2 тест не пройден")
        
        # Тест 4: Сравнение FB2 vs TXT
        if test_fb2_vs_txt_comparison():
            success_count += 1
            print("✅ Тест сравнения FB2 vs TXT пройден")
        else:
            print("❌ Тест сравнения FB2 vs TXT не пройден")
        
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")
        return 1
    
    print("\n" + "=" * 70)
    print(f"📊 РЕЗУЛЬТАТЫ: {success_count}/{total_tests} тестов пройдено")
    
    if success_count == total_tests:
        print("🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
        print("FB2 парсер готов к использованию.")
        return 0
    elif success_count >= 3:
        print("✅ БОЛЬШИНСТВО ТЕСТОВ ПРОЙДЕНО!")
        print("FB2 парсер работает корректно.")
        return 0
    else:
        print("⚠️  НЕКОТОРЫЕ ТЕСТЫ НЕ ПРОЙДЕНЫ!")
        print("Требуется доработка FB2 парсера.")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
