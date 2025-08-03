"""
Миграции базы данных
Создание и управление схемой SQLite базы данных
"""

from .connection import engine, Base, create_tables, drop_tables
from .models import Project, Text, Character, CharacterAnalysis, Quote
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_database():
    """Инициализация базы данных - создание всех таблиц"""
    try:
        logger.info("Создание таблиц базы данных...")
        create_tables()
        logger.info("Таблицы успешно созданы")
        return True
    except Exception as e:
        logger.error(f"Ошибка при создании таблиц: {e}")
        return False

def reset_database():
    """Сброс базы данных - удаление и пересоздание всех таблиц"""
    try:
        logger.info("Сброс базы данных...")
        drop_tables()
        create_tables()
        logger.info("База данных успешно сброшена")
        return True
    except Exception as e:
        logger.error(f"Ошибка при сбросе базы данных: {e}")
        return False

def migrate_add_nlp_result():
    """Добавление поля nlp_result в таблицу texts"""
    from sqlalchemy import text
    
    try:
        logger.info("Добавление поля nlp_result в таблицу texts...")
        with engine.connect() as conn:
            # Проверяем, существует ли уже поле
            result = conn.execute(text("PRAGMA table_info(texts)"))
            columns = [row[1] for row in result.fetchall()]
            
            if 'nlp_result' not in columns:
                conn.execute(text("ALTER TABLE texts ADD COLUMN nlp_result TEXT"))
                conn.commit()
                logger.info("Поле nlp_result успешно добавлено")
            else:
                logger.info("Поле nlp_result уже существует")
        return True
    except Exception as e:
        logger.error(f"Ошибка при добавлении поля nlp_result: {e}")
        return False

def create_seed_data():
    """Создание тестовых данных для разработки"""
    from sqlalchemy.orm import sessionmaker
    from datetime import datetime
    import json
    
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        logger.info("Создание тестовых данных...")
        
        # Создаем тестовый проект
        test_project = Project(
            title="Тестовый проект",
            description="Проект для тестирования функциональности"
        )
        db.add(test_project)
        db.commit()
        db.refresh(test_project)
        
        # Создаем тестовый текст
        test_text = Text(
            project_id=test_project.id,
            filename="test_story.txt",
            original_format="txt",
            content="Это тестовая история с персонажем по имени Иван. Иван был высоким мужчиной с темными волосами.",
            metadata=json.dumps({"author": "Test Author", "genre": "Test"})
        )
        db.add(test_text)
        db.commit()
        db.refresh(test_text)
        
        # Создаем тестового персонажа
        test_character = Character(
            text_id=test_text.id,
            name="Иван",
            aliases=json.dumps(["Ваня", "Иванушка"]),
            mentions_count=2,
            first_mention=0,
            importance_score=0.8
        )
        db.add(test_character)
        db.commit()
        db.refresh(test_character)
        
        logger.info("Тестовые данные успешно созданы")
        return True
        
    except Exception as e:
        logger.error(f"Ошибка при создании тестовых данных: {e}")
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    """Запуск миграций из командной строки"""
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "init":
            init_database()
        elif command == "reset":
            reset_database()
        elif command == "seed":
            create_seed_data()
        elif command == "full":
            init_database()
            create_seed_data()
        elif command == "migrate":
            migrate_add_nlp_result()
        else:
            print("Доступные команды: init, reset, seed, full, migrate")
    else:
        # По умолчанию инициализируем базу данных
        init_database()
