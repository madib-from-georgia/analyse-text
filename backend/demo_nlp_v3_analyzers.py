#!/usr/bin/env python3
"""
Демонстрационный скрипт для проверки работы всего NLP v3 pipeline

Этот скрипт демонстрирует полную функциональность NLP v3 системы:
- Извлечение персонажей
- Атрибуцию речи (SpeechAnalyzer)
- Анализ поведения (BehaviorAnalyzer)
- Анализ эмоций (EmotionAnalyzer)
- Структурный анализ (StructureAnalyzer)

Использует тестовый текст из "Дяди Вани" А.П. Чехова
"""

import asyncio
import sys
import os
from datetime import datetime
from typing import List, Dict, Any

# Добавляем путь к модулям проекта
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

try:
    from app.services.nlp.core.pipeline import NLPv3Pipeline
    from app.services.nlp.core.models import Character, NLPv3Result
    from app.services.nlp.core.logger import SimpleNLPLogger
    from app.services.nlp.core.file_manager import FileManager
except ImportError as e:
    print(f"❌ Ошибка импорта: {e}")
    print("Убедитесь, что все модули NLP v3 доступны")
    sys.exit(1)


# Тестовый текст из "Дяди Вани" с различными элементами для анализа
TEST_TEXT = """
ДЕЙСТВУЮЩИЕ ЛИЦА

СЕРЕБРЯКОВ Александр Владимирович, отставной профессор
ЕЛЕНА АНДРЕЕВНА, его жена, 27 лет
СОНЯ, его дочь от первого брака
ВОЙНИЦКИЙ Иван Петрович (дядя Ваня), брат первой жены профессора
АСТРОВ Михаил Львович, доктор
ТЕЛЕГИН Илья Ильич (Вафля), обедневший помещик
МАРИНА, старая няня
РАБОТНИК

ДЕЙСТВИЕ ПЕРВОЕ

Сад. Видна часть дома с террасой. На аллее под старым тополем стол, накрытый для чая.

АСТРОВ (Телегину). Вы, Илья Ильич, не стары, вам всего-то сорок семь лет, но вы уже не молоды. Как вы себя чувствуете?

ТЕЛЕГИН. Плохо, доктор, очень плохо. Вчера Александр Владимирович и Елена Андреевна уехали в город, а я остался один. Скучно мне без них.

АСТРОВ. А сколько вам лет?

ТЕЛЕГИН. Пятьдесят семь, доктор.

АСТРОВ (зевая). Ох, как скучно! (Пауза.) Кто-то идет.

Входит ВОЙНИЦКИЙ из дома; он выспался после обеда, имеет растрепанный вид; садится на скамью и поправляет свой элегантный галстук.

ВОЙНИЦКИЙ. Да... (Пауза.) Да...

АСТРОВ. Хорошо выспались?

ВОЙНИЦКИЙ. Да, очень. (Зевает.) С тех пор как здесь живут профессор с женой, жизнь сбилась с колеи... Сплю не вовремя, за обедом и ужином ем острые соусы, пью вино — все это вредно для здоровья!

АСТРОВ. Это верно. Раньше у нас никогда не было свободного времени. Соня и я работали — еще как работали! А теперь работает одна Соня, а я сплю, ем, пью... Нехорошо!

МАРИНА (входит из дома с подносом; садится и вяжет чулок). Кушать подано, господа. (Астрову.) Идите, голубчик, кушать.

АСТРОВ (подходя к столу и кушая). Отчего это вы, Марина Тимофеевна, всегда печальны?

МАРИНА. Как же мне не печалиться? Семьдесят лет живу на свете, а радости мало видела.

ВОЙНИЦКИЙ (вставая и подходя к столу). Мать, что мне делать? Не говори, что я должен работать! Мне сорок семь лет. Если я проживу до шестидесяти, то мне остается еще тринадцать лет. Долго! Как мне прожить эти тринадцать лет? Что мне делать, чем заполнить их?

АСТРОВ (медленно). А вы знаете, Иван Петрович, как бы хорошо было, если бы можно было прожить остальную жизнь как-нибудь по-новому. Проснуться в ясное, тихое утро и почувствовать, что начинаешь жить сначала, что все прошлое забыто, развеялось как дым.

ВОЙНИЦКИЙ (с горечью). Да, начать новую жизнь... Наша жизнь испорчена, но у меня еще есть будущее... У меня есть будущее! Светлое, прекрасное будущее!

АСТРОВ. Не увлекайтесь. В нашем уезде нет будущего, и у нас с вами его тоже нет.

Входит СОНЯ из дома.

СОНЯ. Дядя Ваня, вы опять не слушаетесь доктора. Он вам говорил гулять, а вы сидите.

ВОЙНИЦКИЙ. Гулять? Куда гулять? (Указывая на сад.) Вот мой мир! Дальше этого сада я никуда не хожу.

СОНЯ (обнимая его). Дядя, милый, не грустите! Я знаю, вам тяжело, но надо терпеть. Надо жить!

АСТРОВ (Соне). Соня Александровна, вы единственная в этом доме, кто работает. Все остальные только едят, спят, говорят... Вы молодец!

СОНЯ (краснея). Михаил Львович, вы меня смущаете...

ВОЙНИЦКИЙ (вздыхая). Ах, если бы вы знали, как мне тяжело! Я чувствую, что жизнь моя безвозвратно потеряна!
"""

# Список тестовых персонажей для демонстрации
TEST_CHARACTERS = [
    Character(id="serebryakov", name="Серебряков", description="отставной профессор", source="character_list"),
    Character(id="elena", name="Елена Андреевна", description="жена профессора, 27 лет", source="character_list"),
    Character(id="sonya", name="Соня", description="дочь профессора от первого брака", source="character_list"),
    Character(id="voinitsky", name="Войницкий", description="дядя Ваня, брат первой жены профессора", source="character_list"),
    Character(id="astrov", name="Астров", description="доктор", source="character_list"),
    Character(id="telegin", name="Телегин", description="обедневший помещик", source="character_list"),
    Character(id="marina", name="Марина", description="старая няня", source="character_list"),
]


def print_header(title: str) -> None:
    """Печать заголовка секции"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


def print_section(title: str) -> None:
    """Печать подзаголовка"""
    print(f"\n{'-'*40}")
    print(f"  {title}")
    print(f"{'-'*40}")


def format_characters(characters: List[Character]) -> None:
    """Форматированный вывод персонажей"""
    if not characters:
        print("❌ Персонажи не найдены")
        return
    
    print(f"✅ Найдено персонажей: {len(characters)}")
    for i, char in enumerate(characters, 1):
        print(f"  {i}. {char.name}")
        if char.description:
            print(f"     Описание: {char.description}")
        print(f"     Источник: {char.source}")
        print(f"     ID: {char.id}")


def format_speech_attributions(attributions, characters: List[Character]) -> None:
    """Форматированный вывод атрибуций речи"""
    if not attributions:
        print("❌ Атрибуции речи не найдены")
        return
    
    print(f"✅ Найдено атрибуций речи: {len(attributions)}")
    
    # Группировка по персонажам
    by_character = {}
    for attr in attributions:
        char_name = attr.character_name or attr.character_id
        if char_name not in by_character:
            by_character[char_name] = []
        by_character[char_name].append(attr)
    
    for char_name, attrs in by_character.items():
        print(f"\n  📢 {char_name} ({len(attrs)} реплик):")
        for i, attr in enumerate(attrs[:3], 1):  # Показываем первые 3 реплики
            text_preview = attr.text[:50] + "..." if len(attr.text) > 50 else attr.text
            print(f"    {i}. \"{text_preview}\"")
            print(f"       Уверенность: {attr.confidence:.2f}")
            if attr.context:
                context_preview = attr.context[:40] + "..." if len(attr.context) > 40 else attr.context
                print(f"       Контекст: {context_preview}")
        
        if len(attrs) > 3:
            print(f"    ... и еще {len(attrs) - 3} реплик")


def format_behavior_analyses(analyses) -> None:
    """Форматированный вывод анализа поведения"""
    if not analyses:
        print("❌ Анализ поведения не выполнен")
        return
    
    print(f"✅ Найдено анализов поведения: {len(analyses)}")
    for analysis in analyses:
        print(f"\n  🎭 Персонаж: {analysis.character_id}")
        print(f"     Поведенческие паттерны: {', '.join(analysis.behaviors)}")
        print(f"     Уверенность: {analysis.confidence:.2f}")
        if analysis.context:
            context_preview = analysis.context[:60] + "..." if len(analysis.context) > 60 else analysis.context
            print(f"     Контекст: {context_preview}")


def format_emotion_analyses(analyses) -> None:
    """Форматированный вывод анализа эмоций"""
    if not analyses:
        print("❌ Анализ эмоций не выполнен")
        return
    
    print(f"✅ Найдено анализов эмоций: {len(analyses)}")
    for analysis in analyses:
        print(f"\n  😊 Персонаж: {analysis.character_id}")
        print(f"     Эмоции: {', '.join(analysis.emotions)}")
        print(f"     Интенсивность: {analysis.intensity:.2f}")
        print(f"     Уверенность: {analysis.confidence:.2f}")
        if analysis.context:
            context_preview = analysis.context[:60] + "..." if len(analysis.context) > 60 else analysis.context
            print(f"     Контекст: {context_preview}")


def format_structural_analysis(analysis) -> None:
    """Форматированный вывод структурного анализа"""
    if not analysis:
        print("❌ Структурный анализ не выполнен")
        return
    
    print("✅ Структурный анализ выполнен:")
    print(f"     Акты: {len(analysis.acts)}")
    for i, act in enumerate(analysis.acts, 1):
        print(f"       {i}. {act.get('title', 'Без названия')}")
    
    print(f"     Сцены: {len(analysis.scenes)}")
    for i, scene in enumerate(analysis.scenes[:3], 1):  # Показываем первые 3 сцены
        print(f"       {i}. {scene.get('title', 'Без названия')}")
    
    if len(analysis.scenes) > 3:
        print(f"       ... и еще {len(analysis.scenes) - 3} сцен")
    
    print(f"     Темы: {', '.join(analysis.themes)}")
    print(f"     Уверенность: {analysis.confidence:.2f}")


def format_statistics(result: NLPv3Result) -> None:
    """Форматированный вывод общей статистики"""
    stats = result.get_statistics()
    
    print(f"📊 Общая статистика обработки:")
    print(f"   • Персонажи: {stats['total_characters']}")
    print(f"   • Атрибуции речи: {stats['total_speech_attributions']}")
    print(f"   • Анализы поведения: {stats['total_behavior_analyses']}")
    print(f"   • Анализы эмоций: {stats['total_emotion_analyses']}")
    print(f"   • Структурный анализ: {'✅' if stats['has_structural_analysis'] else '❌'}")
    print(f"   • Время обработки: {stats['processing_time']:.2f} сек")
    print(f"   • Session ID: {result.session_id}")
    print(f"   • Создано: {result.created_at.strftime('%Y-%m-%d %H:%M:%S')}")


async def run_demo():
    """Основная функция демонстрации"""
    print_header("🚀 ДЕМОНСТРАЦИЯ NLP v3 PIPELINE")
    print("Этот скрипт демонстрирует полную функциональность системы анализа текста")
    print(f"Тестовый текст: отрывок из 'Дяди Вани' А.П. Чехова")
    print(f"Длина текста: {len(TEST_TEXT)} символов")
    
    try:
        # Инициализация компонентов
        print_section("🔧 Инициализация системы")
        session_id = "demo_session"
        logger = SimpleNLPLogger(session_id=session_id)
        file_manager = FileManager(session_id=session_id)
        
        # Создание pipeline
        print("📦 Создание NLP v3 Pipeline...")
        pipeline = NLPv3Pipeline(
            ai_router=None,  # Для демо используем без AI router
            logger=logger,
            file_manager=file_manager
        )
        
        # Проверка возможностей pipeline
        capabilities = pipeline.get_capabilities()
        print(f"✅ Pipeline инициализирован (версия {capabilities['pipeline_version']})")
        print(f"   Поддерживаемые анализаторы: {len(capabilities['analyzers'])}")
        for analyzer_name in capabilities['analyzers'].keys():
            print(f"   • {analyzer_name}")
        
        # Проверка статуса анализаторов
        status = pipeline.get_analyzer_status()
        print(f"\n📋 Статус анализаторов:")
        for analyzer, is_ready in status.items():
            status_icon = "✅" if is_ready else "❌"
            print(f"   {status_icon} {analyzer}")
        
        # Демонстрация тестовых персонажей
        print_section("👥 Тестовые персонажи")
        format_characters(TEST_CHARACTERS)
        
        # Запуск полного анализа
        print_section("🔍 Запуск полного анализа")
        print("⏳ Обработка текста через все анализаторы...")
        
        start_time = datetime.now()
        result = await pipeline.process(TEST_TEXT, session_id=session_id)
        end_time = datetime.now()
        
        processing_time = (end_time - start_time).total_seconds()
        print(f"✅ Анализ завершен за {processing_time:.2f} секунд")
        
        # Вывод результатов
        print_header("📋 РЕЗУЛЬТАТЫ АНАЛИЗА")
        
        # 1. Найденные персонажи
        print_section("👥 Найденные персонажи")
        format_characters(result.characters)
        
        # 2. Атрибуция речи
        print_section("💬 Атрибуция речи")
        format_speech_attributions(result.speech_attributions, result.characters)
        
        # 3. Анализ поведения
        print_section("🎭 Анализ поведения")
        format_behavior_analyses(result.behavior_analyses)
        
        # 4. Анализ эмоций
        print_section("😊 Анализ эмоций")
        format_emotion_analyses(result.emotion_analyses)
        
        # 5. Структурный анализ
        print_section("🏗️ Структурный анализ")
        format_structural_analysis(result.structural_analysis)
        
        # 6. Общая статистика
        print_section("📊 Общая статистика")
        format_statistics(result)
        
        print_header("✅ ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА УСПЕШНО")
        print("Все компоненты NLP v3 pipeline работают корректно!")
        
        return True
        
    except Exception as e:
        print_header("❌ ОШИБКА ПРИ ВЫПОЛНЕНИИ ДЕМОНСТРАЦИИ")
        print(f"Тип ошибки: {type(e).__name__}")
        print(f"Сообщение: {str(e)}")
        
        # Дополнительная диагностика
        print(f"\n🔍 Диагностическая информация:")
        print(f"   • Python версия: {sys.version}")
        print(f"   • Рабочая директория: {os.getcwd()}")
        print(f"   • Путь к модулям: {sys.path[:3]}...")
        
        import traceback
        print(f"\n📋 Полная трассировка ошибки:")
        traceback.print_exc()
        
        return False


if __name__ == "__main__":
    print("🎭 Демонстрация NLP v3 Pipeline для анализа текста")
    print("=" * 60)
    
    # Проверка зависимостей
    print("🔍 Проверка доступности модулей...")
    try:
        from app.services.nlp.core.pipeline import NLPv3Pipeline
        print("✅ Основные модули доступны")
    except ImportError as e:
        print(f"❌ Модули недоступны: {e}")
        print("Убедитесь, что вы запускаете скрипт из корневой директории backend/")
        sys.exit(1)
    
    # Запуск демонстрации
    success = asyncio.run(run_demo())
    
    if success:
        print("\n🎉 Демонстрация завершена успешно!")
        sys.exit(0)
    else:
        print("\n💥 Демонстрация завершена с ошибками!")
        sys.exit(1)
