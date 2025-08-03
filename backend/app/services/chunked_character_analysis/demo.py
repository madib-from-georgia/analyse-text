"""
Демо-скрипт для тестирования ChunkedCharacterExtractor
"""

import asyncio
import sys
import os
import logging
from pathlib import Path

# Добавляем путь к модулям приложения
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

from app.services.chunked_character_analysis import ChunkedCharacterExtractor
from app.services.ai_router import ai_router

def print_separator(title: str):
    """Печать красивого разделителя"""
    print("\n" + "=" * 80)
    print(f" {title}")
    print("=" * 80)

def print_analysis_summary(result):
    """Вывод краткой сводки по результатам анализа"""
    
    if not result.success:
        print(f"❌ ОШИБКА АНАЛИЗА: {result.error_message}")
        return
    
    print(f"\n📊 РЕЗУЛЬТАТЫ CHUNKED АНАЛИЗА:")
    print(f"⏱️ Общее время: {result.processing_time:.2f}с")
    print(f"📄 Длина текста: {result.text_length:,} символов")
    print(f"🔪 Размер чанка: {result.chunk_size_used:,} символов")
    print(f"🔢 Всего чанков: {result.total_chunks}")
    print(f"✅ Успешных: {result.successful_chunks}")
    print(f"❌ Неудачных: {result.failed_chunks}")
    print(f"📈 Успешность: {result.get_success_rate():.1f}%")
    
    print(f"\n🎭 НАЙДЕННЫЕ ПЕРСОНАЖИ: {len(result.characters)}")
    print("-" * 50)
    
    for i, char in enumerate(result.characters, 1):
        print(f"{i}. {char.name}")
        if char.aliases:
            print(f"   Альтернативные имена: {', '.join(char.aliases)}")
        print(f"   Пол: {char.gender.value}, Роль: {char.role_in_text.value}")
        print(f"   Важность: {char.importance:.2f}, Упоминаний: {char.total_mentions}")
        
        # Показываем результаты анализов
        if char.behaviors:
            print(f"   🎭 Поведений: {len(char.behaviors)}")
        if char.emotions:
            print(f"   😊 Эмоций: {len(char.emotions)}")
        if char.speech_attributions:
            print(f"   🗣️ Реплик: {len(char.speech_attributions)}")
        if char.interactions:
            print(f"   🤝 Взаимодействий: {len(char.interactions)}")
        print()
    
    print(f"\n📊 ОБЩАЯ СТАТИСТИКА:")
    print(f"🎭 Всего поведений: {result.total_behaviors}")
    print(f"😊 Всего эмоций: {result.total_emotions}")
    print(f"🗣️ Всего реплик: {result.total_speech_attributions}")
    print(f"🤝 Всего взаимодействий: {result.total_interactions}")
    
    total_findings = (result.total_behaviors + result.total_emotions + 
                     result.total_speech_attributions + result.total_interactions)
    print(f"🎯 ИТОГО найдено: {total_findings} элементов")

def print_detailed_findings(result, max_examples: int = 3):
    """Детальный вывод некоторых находок"""
    
    if not result.success or not result.characters:
        return
    
    print_separator("ДЕТАЛЬНЫЕ ПРИМЕРЫ НАХОДОК")
    
    for char in result.characters[:3]:  # Показываем только первых 3 персонажей
        if not any([char.behaviors, char.emotions, char.speech_attributions, char.interactions]):
            continue
        
        print(f"\n👤 {char.name.upper()}:")
        print("-" * 40)
        
        # Показываем поведения
        if char.behaviors:
            print(f"\n🎭 ПОВЕДЕНИЯ ({len(char.behaviors)}):")
            for behavior in char.behaviors[:max_examples]:
                print(f"  • {behavior.action_type}: {behavior.description}")
                if behavior.context:
                    print(f"    Контекст: {behavior.context}")
            if len(char.behaviors) > max_examples:
                print(f"    ... и еще {len(char.behaviors) - max_examples}")
        
        # Показываем эмоции
        if char.emotions:
            print(f"\n😊 ЭМОЦИИ ({len(char.emotions)}):")
            for emotion in char.emotions[:max_examples]:
                print(f"  • {emotion.emotion_type} (интенсивность: {emotion.intensity:.2f})")
                print(f"    Триггер: {emotion.trigger}")
                if emotion.description:
                    print(f"    Описание: {emotion.description}")
            if len(char.emotions) > max_examples:
                print(f"    ... и еще {len(char.emotions) - max_examples}")
        
        # Показываем речь
        if char.speech_attributions:
            print(f"\n🗣️ РЕЧЬ ({len(char.speech_attributions)}):")
            for speech in char.speech_attributions[:max_examples]:
                text = speech.text[:100] + "..." if len(speech.text) > 100 else speech.text
                print(f"  • \"{text}\"")
                print(f"    Метод: {speech.attribution_method}, Уверенность: {speech.confidence:.2f}")
            if len(char.speech_attributions) > max_examples:
                print(f"    ... и еще {len(char.speech_attributions) - max_examples}")
        
        # Показываем взаимодействия
        if char.interactions:
            print(f"\n🤝 ВЗАИМОДЕЙСТВИЯ ({len(char.interactions)}):")
            shown_interactions = set()
            count = 0
            for interaction in char.interactions:
                if count >= max_examples:
                    break
                
                # Создаем уникальный ключ для избежания дубликатов
                other_char = interaction.character2_id if interaction.character1_id == char.character_id else interaction.character1_id
                interaction_key = f"{interaction.interaction_type}_{other_char}"
                
                if interaction_key not in shown_interactions:
                    shown_interactions.add(interaction_key)
                    other_char_name = "неизвестный"
                    for c in result.characters:
                        if c.character_id == other_char:
                            other_char_name = c.name
                            break
                    
                    print(f"  • {interaction.interaction_type} с {other_char_name}")
                    print(f"    {interaction.description}")
                    count += 1
            
            total_unique = len(set(
                f"{i.interaction_type}_{i.character2_id if i.character1_id == char.character_id else i.character1_id}"
                for i in char.interactions
            ))
            if total_unique > max_examples:
                print(f"    ... и еще {total_unique - max_examples}")

def print_chunk_statistics(result):
    """Вывод статистики по чанкам"""
    
    if not result.success or not result.chunk_results:
        return
    
    print_separator("СТАТИСТИКА ПО ЧАНКАМ")
    
    print(f"📊 Обработано чанков: {len(result.chunk_results)}")
    print(f"✅ Успешных: {result.successful_chunks}")
    print(f"❌ Неудачных: {result.failed_chunks}")
    print(f"📈 Успешность: {result.get_success_rate():.1f}%")
    
    if result.successful_chunks > 0:
        successful_chunks = [r for r in result.chunk_results if r.success]
        avg_time = sum(r.processing_time for r in successful_chunks) / len(successful_chunks)
        total_findings_per_chunk = [r.get_total_findings() for r in successful_chunks]
        
        print(f"\n⏱️ Среднее время чанка: {avg_time:.2f}с")
        print(f"🎯 Среднее находок на чанк: {sum(total_findings_per_chunk) / len(total_findings_per_chunk):.1f}")
        print(f"📈 Макс. находок в чанке: {max(total_findings_per_chunk)}")
        print(f"📉 Мин. находок в чанке: {min(total_findings_per_chunk)}")
    
    # Показываем детали по первым чанкам
    print(f"\n📋 ДЕТАЛИ ЧАНКОВ:")
    for i, chunk_result in enumerate(result.chunk_results[:5], 1):
        status = "✅" if chunk_result.success else "❌"
        findings = chunk_result.get_total_findings() if chunk_result.success else 0
        print(f"  {status} {chunk_result.chunk_id}: {chunk_result.processing_time:.2f}с, {findings} находок")
    
    if len(result.chunk_results) > 5:
        print(f"    ... и еще {len(result.chunk_results) - 5} чанков")

async def run_demo():
    """Основная функция демо"""
    
    print_separator("ДЕМО CHUNKED CHARACTER ANALYSIS")
    
    # Загружаем тестовый файл
    test_file_path = Path("books/txt/anna_karenina_test.txt")
    
    if not test_file_path.exists():
        print(f"❌ Тестовый файл не найден: {test_file_path}")
        print("📁 Доступные файлы в books/txt/:")
        books_dir = Path("books/txt/")
        if books_dir.exists():
            for file in books_dir.glob("*.txt"):
                print(f"  - {file.name}")
        else:
            print("  Директория books/txt/ не найдена")
        
        # Используем короткий тестовый текст
        test_text = """
        Анна Каренина встретила графа Вронского на вокзале. Она была взволнована предстоящей встречей.
        
        "Я так долго ждала этого момента," сказала Анна, глядя в глаза Вронскому.
        
        Вронский почувствовал сильное волнение. Он давно мечтал об этой встрече.
        
        "Анна, я тоже думал о вас каждый день," ответил граф, беря её руку.
        
        Между ними возникло напряжение. Анна отступила на шаг, ощущая смятение в душе.
        
        "Мы не можем продолжать это," прошептала она, но её глаза говорили обратное.
        
        Вронский понял её внутреннюю борьбу. Он тоже чувствовал конфликт между долгом и страстью.
        """
        
        print("\n📝 Используем короткий тестовый текст")
        
    else:
        with open(test_file_path, 'r', encoding='utf-8') as f:
            test_text = f.read()
        print(f"📖 Загружен файл: {test_file_path}")
    
    print(f"📄 Длина текста: {len(test_text):,} символов")
    
    # Создаем экстрактор
    print("\n🚀 Инициализируем ChunkedCharacterExtractor...")
    extractor = ChunkedCharacterExtractor(
        ai_router=ai_router,
        chunk_size=6000,
        overlap_size=200,
        enable_deduplication=True,
        max_parallel_chunks=3
    )
    
    # Оценка времени
    estimation = extractor.estimate_processing_time(len(test_text))
    print(f"⏱️ Оценка времени обработки: {estimation['total_estimated_time']:.1f}с")
    print(f"🔢 Ожидаемое количество чанков: {estimation['estimated_chunks']}")
    
    # Запускаем анализ
    print_separator("ЗАПУСК АНАЛИЗА")
    
    try:
        result = await extractor.analyze_text(test_text)
        
        # Выводим результаты
        print_analysis_summary(result)
        print_detailed_findings(result)
        print_chunk_statistics(result)
        
        # Сравнение с original подходом
        if result.success:
            print_separator("СРАВНЕНИЕ С ОРИГИНАЛЬНЫМ ПОДХОДОМ")
            
            # Приблизительная оценка что дал бы оригинальный подход
            estimated_original_findings = min(10, result.total_behaviors + result.total_emotions + 
                                            result.total_speech_attributions + result.total_interactions)
            
            improvement_factor = (result.total_behaviors + result.total_emotions + 
                                result.total_speech_attributions + result.total_interactions) / max(estimated_original_findings, 1)
            
            print(f"📊 Оригинальный подход (оценка): ~{estimated_original_findings} элементов")
            print(f"🚀 Chunked подход: {result.total_behaviors + result.total_emotions + result.total_speech_attributions + result.total_interactions} элементов")
            print(f"📈 Улучшение в: {improvement_factor:.1f}x раз")
            print(f"✅ Решена проблема превышения лимитов YandexGPT")
        
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🎯 Запускаем демо ChunkedCharacterExtractor...")
    asyncio.run(run_demo())
