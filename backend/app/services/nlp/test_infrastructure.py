#!/usr/bin/env python3
"""
Тестовый скрипт для проверки базовой инфраструктуры NLP v3
Реализация Sonnet
"""

import sys
import os
from datetime import datetime

# Добавляем путь к backend для импортов
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from app.services.nlp.core.logger import SimpleNLPLogger
from app.services.nlp.core.file_manager import FileManager
from app.services.nlp.core.models import Character, NLPv3Result


def test_basic_infrastructure():
    """
    Тест базовой инфраструктуры NLP v3
    
    Проверяет:
    - Создание сессии
    - Работу логгера
    - Работу файлового менеджера
    - Работу моделей данных
    - Сохранение артефактов
    """
    
    print("🚀 Тестирование базовой инфраструктуры NLP v3 (Sonnet)")
    
    # Создание сессии
    session_id = f"test_sonnet_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    print(f"Создание сессии: {session_id}")
    
    try:
        # Тест логгера
        print("\n1. Тестирование SimpleNLPLogger...")
        logger = SimpleNLPLogger(session_id)
        
        # Тест различных типов логирования
        start_time = logger.log_step_start("Тест логгера", {
            "test": True,
            "text_length": 1000
        })
        
        logger.log_warning("Тест логгера", "Это тестовое предупреждение")
        
        logger.log_step_complete("Тест логгера", start_time, {
            "status": "success",
            "count": 5
        })
        
        # Тест файлового менеджера
        print("\n2. Тестирование FileManager...")
        file_manager = FileManager(session_id)
        
        # Сохранение исходного текста
        test_text = """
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
        
        file_manager.save_input_text(test_text)
        
        # Тест моделей данных
        print("\n3. Тестирование моделей данных...")
        
        # Создание тестовых персонажей
        characters = [
            Character(
                id="serebryakov_1",
                name="Серебряков Александр Владимирович",
                description="отставной профессор",
                source="character_list"
            ),
            Character(
                id="elena_1",
                name="Елена Андреевна",
                description="его жена, 27-ми лет",
                source="character_list"
            )
        ]
        
        # Сохранение промежуточных результатов
        characters_data = {
            "extraction_method": "test",
            "characters": [c.to_dict() for c in characters],
            "metadata": {
                "total_found": len(characters),
                "extraction_time": 0.01,
                "confidence": 1.0
            }
        }
        
        file_manager.save_step("characters", characters_data, 1)
        
        # Создание финального результата
        print("\n4. Создание финального результата...")
        result = NLPv3Result(
            session_id=session_id,
            characters=characters,
            processing_time=0.05
        )
        
        # Сохранение финального результата
        file_manager.save_step("final_result", result)
        
        # Тест загрузки данных
        print("\n5. Тестирование загрузки данных...")
        loaded_characters = file_manager.load_step("characters", 1)
        if loaded_characters:
            print(f"   Загружено персонажей: {len(loaded_characters['characters'])}")
        
        # Получение статистики
        stats = result.get_statistics()
        print(f"\n6. Статистика результата:")
        for key, value in stats.items():
            print(f"   {key}: {value}")
        
        # Завершение сессии
        logger.log_session_complete({
            'total_characters': len(characters),
            'total_analyses': 0,
            'test_mode': True,
            'implementation': 'sonnet'
        })
        
        print(f"\n✅ Все компоненты работают корректно!")
        print(f"📁 Результаты сохранены в: logs/nlp/{session_id}/")
        print(f"📄 Основной лог: logs/nlp/{session_id}/session.log")
        
        # Дополнительная информация
        session_dir = file_manager.get_session_dir()
        saved_steps = file_manager.list_saved_steps()
        print(f"📊 Сохраненные этапы: {', '.join(saved_steps)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        if 'logger' in locals():
            logger.log_error("Тест инфраструктуры", e)
        return False


def main():
    """Главная функция"""
    print("=" * 60)
    print("NLP v3 Infrastructure Test (Sonnet Implementation)")
    print("=" * 60)
    
    success = test_basic_infrastructure()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 ТЕСТ ПРОЙДЕН УСПЕШНО!")
        print("Базовая инфраструктура NLP v3 готова к использованию.")
    else:
        print("❌ ТЕСТ НЕ ПРОЙДЕН!")
        print("Обнаружены проблемы в базовой инфраструктуре.")
    print("=" * 60)
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
