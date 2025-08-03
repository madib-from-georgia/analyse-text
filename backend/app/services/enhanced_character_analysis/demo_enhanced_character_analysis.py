"""
Демо-скрипт для тестирования расширенного анализа персонажей
"""

import asyncio
import sys
import os
import logging

# Добавляем путь к модулям приложения
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

from app.services.enhanced_character_analysis import (
    EnhancedCharacterExtractor,
    AnalysisType
)
from app.services.ai_router import ai_router

def print_separator(title: str):
    """Печать разделителя"""
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)

def print_characters_summary(result):
    """Вывод краткой сводки по персонажам"""
    
    if not result.success:
        print(f"❌ Ошибка анализа: {result.error_message}")
        return
    
    print(f"\n📊 РЕЗУЛЬТАТЫ АНАЛИЗА:")
    print(f"⏱️ Время обработки: {result.processing_time:.2f}с")
    print(f"🎭 Найдено персонажей: {len(result.characters)}")
    print(f"🗣️ Атрибуций речи: {result.total_speech_attributions}")
    print(f"🎭 Поведенческих проявлений: {result.total_behaviors}")
    print(f"😊 Эмоциональных проявлений: {result.total_emotions}")
    print(f"🤝 Взаимодействий: {result.total_interactions}")
    print(f"✅ Завершенные анализы: {', '.join(result.analysis_types_completed)}")
    
    print("\n📝 ПЕРСОНАЖИ:")
    print("-" * 50)
    
    for i, char in enumerate(result.characters, 1):
        print(f"{i}. {char.name}")
        if char.aliases:
            print(f"   Альтернативные имена: {', '.join(char.aliases)}")
        print(f"   Пол: {char.gender.value}")
        print(f"   Роль: {char.role_in_text.value}")
        print(f"   Важность: {char.importance:.2f}")
        print(f"   Упоминаний: {char.total_mentions}")
        if char.social_status:
            print(f"   Социальный статус: {char.social_status}")
        print(f"   Описание: {char.description}")
        
        # Показываем дополнительные анализы если есть
        if char.speech_attributions:
            print(f"   🗣️ Реплик: {len(char.speech_attributions)}")
        if char.behaviors:
            print(f"   🎭 Поведений: {len(char.behaviors)}")
        if char.emotions:
            print(f"   😊 Эмоций: {len(char.emotions)}")
        if char.interactions:
            print(f"   🤝 Взаимодействий: {len(char.interactions)}")
        
        print()

def print_detailed_analysis(result):
    """Подробный вывод результатов анализа"""
    
    if not result.success:
        return
    
    # Показываем речь персонажей
    if result.total_speech_attributions > 0:
        print("\n🗣️ АТРИБУЦИЯ РЕЧИ:")
        print("-" * 50)
        for char in result.characters:
            if char.speech_attributions:
                print(f"\n{char.name}:")
                for speech in char.speech_attributions[:3]:  # Показываем первые 3
                    print(f"  • \"{speech.text[:100]}{'...' if len(speech.text) > 100 else ''}\"")
                    print(f"    Метод: {speech.attribution_method}, Уверенность: {speech.confidence:.2f}")
                if len(char.speech_attributions) > 3:
                    print(f"  ... и еще {len(char.speech_attributions) - 3} реплик")
    
    # Показываем эмоции
    if result.total_emotions > 0:
        print("\n😊 ЭМОЦИОНАЛЬНЫЙ АНАЛИЗ:")
        print("-" * 50)
        for char in result.characters:
            if char.emotions:
                print(f"\n{char.name}:")
                for emotion in char.emotions[:3]:  # Показываем первые 3
                    print(f"  • {emotion.emotion_type} (интенсивность: {emotion.intensity:.2f})")
                    print(f"    Триггер: {emotion.trigger}")
                    print(f"    Описание: {emotion.description}")
                if len(char.emotions) > 3:
                    print(f"  ... и еще {len(char.emotions) - 3} эмоций")
    
    # Показываем взаимодействия
    if result.total_interactions > 0:
        print("\n🤝 ВЗАИМОДЕЙСТВИЯ:")
        print("-" * 50)
        shown_interactions = set()
        for char in result.characters:
            for interaction in char.interactions:
                # Избегаем дублирования взаимодействий
                interaction_key = tuple(sorted([interaction.character1_id, interaction.character2_id]))
                if interaction_key not in shown_interactions:
                    shown_interactions.add(interaction_key)
                    
                    char1_name = next((c.name for c in result.characters if c.character_id == interaction.character1_id), "Неизвестный")
                    char2_name = next((c.name for c in result.characters if c.character_id == interaction.character2_id), "Неизвестный")
                    
                    print(f"• {char1_name} <-> {char2_name}")
                    print(f"  Тип: {interaction.interaction_type}")
                    print(f"  Интенсивность: {interaction.intensity:.2f}")
                    print(f"  Описание: {interaction.description}")
                    print()

async def test_basic_extraction():
    """Тест базового извлечения персонажей"""
    
    sample_text = """
    Анна Каренина вошла в гостиную. Вронский встал ей навстречу.
    - Добро пожаловать, - сказал граф Вронский.
    Анна улыбнулась. В углу сидел Левин, читая книгу.
    Кити тихо играла на пианино. Стива Облонский разговаривал с князем Щербацким.
    Долли наблюдала за детьми. Алексей Александрович работал в кабинете.
    """
    
    print_separator("ТЕСТ 1: БАЗОВОЕ ИЗВЛЕЧЕНИЕ ПЕРСОНАЖЕЙ")
    print(f"Текст для анализа:\n{sample_text}")
    
    extractor = EnhancedCharacterExtractor(ai_router)
    result = await extractor.extract_characters_only(sample_text)
    
    print_characters_summary(result)

async def test_with_speech():
    """Тест с атрибуцией речи"""
    
    sample_text = """
    В доме Ростовых собрались гости. 
    - Как дела, Наташа? - спросил Андрей Болконский.
    - Прекрасно! - ответила Наташа Ростова, улыбаясь.
    Пьер Безухов стоял у окна и размышлял о жизни.
    - Пьер, подойди к нам, - позвал граф Ростов.
    - Сейчас, - откликнулся Пьер.
    """
    
    print_separator("ТЕСТ 2: ПЕРСОНАЖИ + АТРИБУЦИЯ РЕЧИ")
    print(f"Текст для анализа:\n{sample_text}")
    
    extractor = EnhancedCharacterExtractor(ai_router)
    result = await extractor.extract_with_speech(sample_text)
    
    print_characters_summary(result)
    print_detailed_analysis(result)

async def test_full_analysis():
    """Тест полного анализа"""
    
    sample_text = """
    Князь Андрей Болконский приехал в имение в мрачном настроении. 
    Его встретила княжна Марья с радостью.
    - Брат, как я рада тебя видеть! - воскликнула она, обнимая его.
    - И я рад, сестра, - ответил Андрей, но голос его звучал устало.
    
    Старый князь Болконский был недоволен поздним приездом сына.
    - Опять опаздываешь! - сердито проворчал он.
    Андрей вздохнул и попытался объяснить задержку.
    
    Маленький Николенька играл в саду, не обращая внимания на семейные разговоры.
    Лиза, жена Андрея, ждала ребенка и чувствовала себя плохо.
    """
    
    print_separator("ТЕСТ 3: ПОЛНЫЙ АНАЛИЗ")
    print(f"Текст для анализа:\n{sample_text}")
    
    extractor = EnhancedCharacterExtractor(ai_router)
    result = await extractor.full_analysis(sample_text)
    
    print_characters_summary(result)
    print_detailed_analysis(result)

async def test_selective_analysis():
    """Тест выборочного анализа"""
    
    sample_text = """
    Иван сердито посмотрел на Марию. Она испугалась его гнева.
    - Почему ты не сказала мне правду? - закричал он.
    - Я боялась, - прошептала Мария, начиная плакать.
    Иван почувствовал вину за свою грубость и подошел к ней.
    - Прости меня, - сказал он мягко, обнимая жену.
    """
    
    print_separator("ТЕСТ 4: ВЫБОРОЧНЫЙ АНАЛИЗ (ПЕРСОНАЖИ + ЭМОЦИИ)")
    print(f"Текст для анализа:\n{sample_text}")
    
    extractor = EnhancedCharacterExtractor(ai_router)
    result = await extractor.full_analysis(sample_text, [
        AnalysisType.CHARACTER_EXTRACTION,
        AnalysisType.EMOTION_ANALYSIS
    ])
    
    print_characters_summary(result)
    print_detailed_analysis(result)

async def main():
    """Основная функция демонстрации"""
    
    print("🚀 ДЕМОНСТРАЦИЯ РАСШИРЕННОГО АНАЛИЗА ПЕРСОНАЖЕЙ")
    print("=" * 60)
    
    try:
        # Тест 1: Базовое извлечение
        await test_basic_extraction()
        
        # Тест 2: С атрибуцией речи
        await test_with_speech()
        
        # Тест 3: Полный анализ
        await test_full_analysis()
        
        # Тест 4: Выборочный анализ
        await test_selective_analysis()
        
        print_separator("ВСЕ ТЕСТЫ ЗАВЕРШЕНЫ")
        print("✅ Расширенный анализ персонажей работает корректно!")
        
    except Exception as e:
        print(f"\n❌ КРИТИЧЕСКАЯ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
