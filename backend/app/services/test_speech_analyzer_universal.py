"""
Универсальный тест SpeechAnalyzer для любых текстов
Автоматическое определение кодировки и тестирование
"""

import asyncio
import os
import sys
import json
import chardet
from datetime import datetime
from pathlib import Path
from .nlp_v3_simple_adapter import NLPv3SimpleAdapter

def detect_encoding(file_path):
    """Автоматическое определение кодировки файла"""
    with open(file_path, 'rb') as f:
        raw_data = f.read()
        result = chardet.detect(raw_data)
        return result['encoding'], result['confidence']

def read_file_with_encoding(file_path):
    """Чтение файла с автоматическим определением кодировки"""
    # Список кодировок для попытки чтения (cp1251 первым для русских текстов)
    encodings_to_try = [
        'cp1251',
        'utf-8',
        'iso-8859-1',
        'windows-1252',
        'koi8-r',
        'utf-16'
    ]
    
    # Сначала пробуем автоматическое определение
    try:
        detected_encoding, confidence = detect_encoding(file_path)
        if detected_encoding and confidence > 0.7:
            print(f"Автоматически определена кодировка: {detected_encoding} (уверенность: {confidence:.2f})")
            with open(file_path, 'r', encoding=detected_encoding) as f:
                text = f.read()
                # Проверяем, что текст содержит кириллицу
                if any(ord(char) >= 1040 and ord(char) <= 1103 for char in text[:1000]):
                    return text, detected_encoding
    except Exception as e:
        print(f"Ошибка с автоматически определенной кодировкой {detected_encoding}: {e}")
    
    # Если автоматическое определение не сработало, пробуем список кодировок
    for encoding in encodings_to_try:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                text = f.read()
                # Проверяем, что текст читается корректно (содержит кириллицу для русских текстов)
                if any(ord(char) >= 1040 and ord(char) <= 1103 for char in text[:1000]):
                    print(f"Успешно прочитан с кодировкой: {encoding}")
                    return text, encoding
        except Exception as e:
            print(f"Ошибка с кодировкой {encoding}: {e}")
            continue
    
    raise Exception("Не удалось определить подходящую кодировку для файла")

async def save_analysis_artifacts(file_path: str, result: dict, characters, speech_attributions, text: str):
    """Сохраняет артефакты анализа в папку logs"""
    try:
        # Создаем папку logs если её нет
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        
        # Создаем имя файла на основе исходного
        file_name = Path(file_path).stem
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 1. Сохраняем общий отчет
        report_path = logs_dir / f"{file_name}_report_{timestamp}.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        # 2. Сохраняем детальный список персонажей
        characters_path = logs_dir / f"{file_name}_characters_{timestamp}.txt"
        with open(characters_path, 'w', encoding='utf-8') as f:
            f.write(f"ПЕРСОНАЖИ ПРОИЗВЕДЕНИЯ: {file_name}\n")
            f.write(f"Дата анализа: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            
            for i, char in enumerate(characters, 1):
                f.write(f"{i:2d}. {char.name}\n")
                if hasattr(char, 'description') and char.description:
                    f.write(f"    Описание: {char.description}\n")
                f.write("\n")
        
        # 3. Сохраняем атрибуции речи
        speech_path = logs_dir / f"{file_name}_speech_{timestamp}.txt"
        with open(speech_path, 'w', encoding='utf-8') as f:
            f.write(f"АТРИБУЦИИ РЕЧИ: {file_name}\n")
            f.write(f"Дата анализа: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Всего найдено: {len(speech_attributions)} атрибуций\n")
            f.write("=" * 60 + "\n\n")
            
            for i, attr in enumerate(speech_attributions, 1):
                f.write(f"{i:3d}. {attr.character_name} (уверенность: {attr.confidence:.2f})\n")
                f.write(f"     Позиция: {attr.position}\n")
                f.write(f"     Текст: {attr.text}\n")
                f.write("-" * 40 + "\n")
        
        # 4. Сохраняем статистику по персонажам
        stats_path = logs_dir / f"{file_name}_stats_{timestamp}.txt"
        with open(stats_path, 'w', encoding='utf-8') as f:
            f.write(f"СТАТИСТИКА ПО ПЕРСОНАЖАМ: {file_name}\n")
            f.write(f"Дата анализа: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            
            # Подсчитываем статистику по персонажам
            char_stats = {}
            for attr in speech_attributions:
                char_name = attr.character_name
                if char_name not in char_stats:
                    char_stats[char_name] = {
                        'count': 0,
                        'total_confidence': 0,
                        'total_length': 0
                    }
                char_stats[char_name]['count'] += 1
                char_stats[char_name]['total_confidence'] += attr.confidence
                char_stats[char_name]['total_length'] += len(attr.text)
            
            # Сортируем по количеству реплик
            sorted_chars = sorted(char_stats.items(), key=lambda x: x[1]['count'], reverse=True)
            
            f.write(f"{'Персонаж':<30} {'Реплик':<8} {'Ср.увер.':<10} {'Ср.длина':<10}\n")
            f.write("-" * 60 + "\n")
            
            for char_name, stats in sorted_chars:
                avg_conf = stats['total_confidence'] / stats['count']
                avg_length = stats['total_length'] / stats['count']
                f.write(f"{char_name:<30} {stats['count']:<8} {avg_conf:<10.2f} {avg_length:<10.1f}\n")
        
        print(f"📁 Артефакты сохранены в папку logs:")
        print(f"   📊 Отчет: {report_path.name}")
        print(f"   👥 Персонажи: {characters_path.name}")
        print(f"   💬 Речь: {speech_path.name}")
        print(f"   📈 Статистика: {stats_path.name}")
        
    except Exception as e:
        print(f"❌ Ошибка сохранения артефактов: {e}")


async def test_file(file_path, sample_size=None, save_logs=True):
    """Тестирование одного файла"""
    print(f"\n{'='*80}")
    print(f"ТЕСТИРОВАНИЕ ФАЙЛА: {file_path}")
    print(f"{'='*80}")
    
    if not os.path.exists(file_path):
        print(f"❌ Файл не найден: {file_path}")
        return None
    
    # Получаем размер файла
    file_size = os.path.getsize(file_path)
    print(f"📁 Размер файла: {file_size:,} байт")
    
    try:
        # Читаем файл с автоматическим определением кодировки
        text, encoding = read_file_with_encoding(file_path)
        print(f"✅ Файл успешно прочитан с кодировкой: {encoding}")
        print(f"📝 Размер текста: {len(text):,} символов")
        
        # Показываем первые символы для проверки
        print(f"🔍 Первые 200 символов:")
        print(repr(text[:200]))
        print()
        
    except Exception as e:
        print(f"❌ Ошибка чтения файла: {e}")
        return None
    
    # Создаем адаптер
    adapter = NLPv3SimpleAdapter(enable_logging=False)  # Отключаем логирование для массового тестирования
    
    # Проверяем, определяется ли как пьеса
    is_play = adapter.character_extractor.is_play_format(text)
    print(f"🎭 Определяется как пьеса: {is_play}")
    
    # Определяем размер для анализа
    if sample_size is None:
        # Анализируем весь текст для пьес, ограничиваем для прозы
        if is_play:
            text_sample = text  # Весь текст для пьес
            print(f"🔬 Анализируем ВЕСЬ ТЕКСТ: {len(text_sample):,} символов")
        else:
            text_sample = text[:15000]  # Ограничиваем прозу
            print(f"🔬 Анализируем образец прозы: {len(text_sample):,} символов")
    else:
        text_sample = text[:sample_size]
        print(f"🔬 Анализируем образец: {len(text_sample):,} символов")
    
    try:
        # Извлекаем персонажей
        characters, char_stats = await adapter.character_extractor.extract_characters(text_sample)
        print(f"👥 Найдено персонажей: {len(characters)}")
        
        if characters:
            print("📋 Список персонажей:")
            for i, char in enumerate(characters[:10], 1):  # Показываем первых 10
                print(f"  {i}. {char.name}")
            if len(characters) > 10:
                print(f"  ... и еще {len(characters) - 10} персонажей")
        
        print(f"📊 Статистика извлечения: {char_stats.get('method_used', 'unknown')} за {char_stats.get('extraction_time', 0):.3f}с")
        
        # Анализируем речь, если есть персонажи
        if characters:
            speech_attributions, speech_stats = await adapter.speech_analyzer.analyze_speech(text_sample, characters)
            print(f"💬 Найдено атрибуций речи: {len(speech_attributions)}")
            print(f"🎯 Средняя уверенность: {speech_stats.get('confidence_avg', 0):.2f}")
            print(f"⚡ Метод анализа: {speech_stats.get('method_used', 'unknown')} за {speech_stats.get('processing_time', 0):.3f}с")
            
            if speech_attributions:
                print("💭 Примеры атрибуций речи:")
                for i, attr in enumerate(speech_attributions[:5], 1):
                    text_preview = attr.text[:50] + "..." if len(attr.text) > 50 else attr.text
                    print(f"  {i}. {attr.character_name}: '{text_preview}' (уверенность: {attr.confidence:.2f})")
            
            # Полная обработка через адаптер
            print(f"\n🔄 ПОЛНАЯ ОБРАБОТКА ЧЕРЕЗ АДАПТЕР")
            result = await adapter.process_text(text_sample)
            
            print(f"📈 ИТОГОВЫЕ МЕТРИКИ:")
            print(f"  👥 Персонажи: {len(result.characters)}")
            print(f"  💬 Атрибуции речи: {len(result.speech_attribution)}")
            print(f"  🎯 Точность извлечения персонажей: {result.quality_metrics.character_extraction_accuracy:.2f}")
            print(f"  💭 Точность атрибуции речи: {result.quality_metrics.speech_attribution_accuracy:.2f}")
            print(f"  📊 Покрытие диалогов: {result.quality_metrics.dialogue_coverage:.2f}")
            print(f"  ⏱️  Время обработки: {result.quality_metrics.processing_time:.4f}с")
            
            result_dict = {
                'file_path': file_path,
                'file_size': file_size,
                'encoding': encoding,
                'text_length': len(text),
                'is_play': is_play,
                'characters_count': len(result.characters),
                'speech_attributions_count': len(result.speech_attribution),
                'character_extraction_accuracy': result.quality_metrics.character_extraction_accuracy,
                'speech_attribution_accuracy': result.quality_metrics.speech_attribution_accuracy,
                'dialogue_coverage': result.quality_metrics.dialogue_coverage,
                'processing_time': result.quality_metrics.processing_time,
                'method_used': char_stats.get('method_used', 'unknown'),
                'characters': [char.name for char in result.characters],
                'speech_attributions_preview': [
                    {
                        'character': attr.character_name,
                        'text': attr.text[:100] + '...' if len(attr.text) > 100 else attr.text,
                        'confidence': attr.confidence,
                        'position': attr.position
                    } for attr in result.speech_attribution[:50]  # Первые 50 для баланса размера и полноты
                ],
                'speech_attributions_full': [
                    {
                        'character': attr.character_name,
                        'text': attr.text,
                        'confidence': attr.confidence,
                        'position': attr.position
                    } for attr in result.speech_attribution  # Все атрибуции
                ]
            }
            
            # Сохраняем артефакты в logs
            if save_logs:
                await save_analysis_artifacts(file_path, result_dict, result.characters, result.speech_attribution, text)
            
            return result_dict
        else:
            print("❌ Персонажи не найдены, анализ речи невозможен")
            return {
                'file_path': file_path,
                'file_size': file_size,
                'encoding': encoding,
                'text_length': len(text),
                'is_play': is_play,
                'characters_count': 0,
                'speech_attributions_count': 0,
                'character_extraction_accuracy': 0.0,
                'speech_attribution_accuracy': 0.0,
                'dialogue_coverage': 0.0,
                'processing_time': 0.0,
                'method_used': char_stats.get('method_used', 'unknown')
            }
            
    except Exception as e:
        print(f"❌ Ошибка анализа: {e}")
        return None

async def test_directory(directory_path, sample_size=None, save_logs=True):
    """Тестирование всех файлов в директории"""
    print(f"\n🚀 МАССОВОЕ ТЕСТИРОВАНИЕ SPEECHANALYZER")
    print(f"📁 Директория: {directory_path}")
    if sample_size:
        print(f"🔬 Размер образца: {sample_size:,} символов")
    else:
        print(f"🔬 Режим: ПОЛНЫЙ АНАЛИЗ для пьес, образец 15K для прозы")
    
    if not os.path.exists(directory_path):
        print(f"❌ Директория не найдена: {directory_path}")
        return
    
    # Находим все текстовые файлы
    text_extensions = ['.txt', '.md', '.text']
    files_to_test = []
    
    for root, dirs, files in os.walk(directory_path):
        for file in files:
            if any(file.lower().endswith(ext) for ext in text_extensions):
                files_to_test.append(os.path.join(root, file))
    
    print(f"📋 Найдено файлов для тестирования: {len(files_to_test)}")
    
    if not files_to_test:
        print("❌ Не найдено текстовых файлов для тестирования")
        return
    
    # Тестируем каждый файл
    results = []
    successful_tests = 0
    
    for i, file_path in enumerate(files_to_test, 1):
        print(f"\n📄 [{i}/{len(files_to_test)}] Тестирование: {os.path.basename(file_path)}")
        
        try:
            result = await test_file(file_path, sample_size, save_logs)
            if result:
                results.append(result)
                successful_tests += 1
                print(f"✅ Тест завершен успешно")
            else:
                print(f"❌ Тест не удался")
        except Exception as e:
            print(f"❌ Ошибка тестирования: {e}")
    
    # Выводим сводную статистику
    print(f"\n{'='*80}")
    print(f"📊 СВОДНАЯ СТАТИСТИКА")
    print(f"{'='*80}")
    print(f"📁 Всего файлов: {len(files_to_test)}")
    print(f"✅ Успешно протестировано: {successful_tests}")
    print(f"❌ Неудачных тестов: {len(files_to_test) - successful_tests}")
    
    if results:
        # Статистика по типам текстов
        plays_count = sum(1 for r in results if r['is_play'])
        prose_count = len(results) - plays_count
        
        print(f"\n📚 ТИПЫ ТЕКСТОВ:")
        print(f"  🎭 Пьесы: {plays_count}")
        print(f"  📖 Проза: {prose_count}")
        
        # Статистика по методам
        rule_based_count = sum(1 for r in results if r['method_used'] == 'rule_based')
        llm_fallback_count = sum(1 for r in results if r['method_used'] == 'llm_fallback')
        
        print(f"\n⚙️  МЕТОДЫ АНАЛИЗА:")
        print(f"  🔧 Rule-based: {rule_based_count}")
        print(f"  🤖 LLM fallback: {llm_fallback_count}")
        
        # Средние показатели
        avg_characters = sum(r['characters_count'] for r in results) / len(results)
        avg_speech = sum(r['speech_attributions_count'] for r in results) / len(results)
        avg_processing_time = sum(r['processing_time'] for r in results) / len(results)
        
        print(f"\n📈 СРЕДНИЕ ПОКАЗАТЕЛИ:")
        print(f"  👥 Персонажей на файл: {avg_characters:.1f}")
        print(f"  💬 Атрибуций речи на файл: {avg_speech:.1f}")
        print(f"  ⏱️  Время обработки: {avg_processing_time:.4f}с")
        
        # Топ файлы по количеству атрибуций
        top_files = sorted(results, key=lambda x: x['speech_attributions_count'], reverse=True)[:5]
        print(f"\n🏆 ТОП-5 ФАЙЛОВ ПО АТРИБУЦИЯМ РЕЧИ:")
        for i, result in enumerate(top_files, 1):
            filename = os.path.basename(result['file_path'])
            print(f"  {i}. {filename}: {result['speech_attributions_count']} атрибуций")

async def main():
    """Главная функция"""
    save_logs = "--no-logs" not in sys.argv
    
    if len(sys.argv) > 1:
        # Если передан аргумент, тестируем конкретный файл или директорию
        path = sys.argv[1]
        if os.path.isfile(path):
            await test_file(path, save_logs=save_logs)
        elif os.path.isdir(path):
            await test_directory(path, save_logs=save_logs)
        else:
            print(f"❌ Путь не найден: {path}")
    else:
        # По умолчанию тестируем папку books
        books_path = "../books"
        await test_directory(books_path, save_logs=save_logs)

if __name__ == "__main__":
    asyncio.run(main())
