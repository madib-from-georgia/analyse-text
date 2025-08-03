from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import logging
import os
import atexit
import asyncio
from dotenv import load_dotenv

from .database.connection import create_tables
from .database.migrations import init_database
from .routers import projects
# from .services.llm_nlp.core.cancellation_manager import get_cancellation_manager  # DEPRECATED - убрано

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
# from .services.llm_nlp.monitoring.log_formatter import (  # DEPRECATED - убрано
#     setup_enhanced_logging,
#     log_step,
#     log_error,
#     log_warning,
#     log_success,
#     log_info,
#     start_processing_block,
#     end_processing_block
# )

# Простое логирование
def log_info(logger, message):
    logger.info(message)

def log_success(logger, message):
    logger.info(f"✅ {message}")

def log_error(logger, message):
    logger.error(f"❌ {message}")

def log_warning(logger, message):
    logger.warning(f"⚠️ {message}")

def start_processing_block(logger, message):
    logger.info(f"🚀 {message}")

def end_processing_block(logger, message):
    logger.info(f"✅ {message} завершен")

def setup_enhanced_logging(level=logging.INFO):
    """Заглушка для setup_enhanced_logging"""
    logging.basicConfig(level=level)

setup_enhanced_logging(level=logging.INFO)
logger = logging.getLogger(__name__)

def initialize_nlp_models_background():
    """Фоновая инициализация NLP моделей"""
    try:
        log_info(logger, "🚀 Запускаем фоновую инициализацию NLP моделей...")
        
        # Импортируем и запускаем инициализацию моделей
        import subprocess
        import sys
        from pathlib import Path
        
        # Путь к скрипту инициализации
        init_script = Path(__file__).parent.parent / "initialize_models.py"
        
        if init_script.exists():
            # Запускаем скрипт инициализации в фоновом режиме
            def run_init():
                try:
                    result = subprocess.run(
                        [sys.executable, str(init_script)],
                        cwd=Path(__file__).parent.parent.parent,
                        capture_output=True,
                        text=True,
                        timeout=300  # 5 минут таймаут
                    )
                    
                    if result.returncode == 0:
                        log_success(logger, "NLP модели успешно инициализированы в фоне")
                        # Выводим последние строки лога для информации
                        output_lines = result.stdout.strip().split('\n')
                        for line in output_lines[-3:]:
                            if line.strip() and '=' not in line:
                                log_info(logger, f"   {line.strip()}")
                    else:
                        log_warning(logger, "Некоторые NLP модели могут быть недоступны")
                        if result.stderr:
                            error_lines = result.stderr.strip().split('\n')
                            for line in error_lines[-2:]:
                                if line.strip():
                                    log_warning(logger, f"   {line.strip()}")
                except subprocess.TimeoutExpired:
                    log_warning(logger, "Инициализация моделей превысила таймаут (5 мин)")
                except Exception as e:
                    log_error(logger, f"Ошибка фоновой инициализации: {str(e)}")
            
            # Запускаем в отдельном потоке
            import threading
            init_thread = threading.Thread(target=run_init, daemon=True)
            init_thread.start()
            log_info(logger, "📡 Инициализация моделей запущена в фоновом режиме")
            
        else:
            log_warning(logger, "Скрипт инициализации моделей не найден")
            
    except Exception as e:
        log_error(logger, f"Ошибка запуска фоновой инициализации: {str(e)}")
        log_warning(logger, "Приложение будет работать, но некоторые функции могут быть недоступны")

# # Инициализация менеджера отмены LLM запросов - DEPRECATED - убрано
# cancellation_manager = get_cancellation_manager()
# log_info(logger, "🛡️ Менеджер отмены LLM запросов активирован")

# # Регистрация функции отмены при завершении приложения
# def cleanup_on_exit():
#     """Отмена всех LLM запросов при завершении приложения"""
#     log_warning(logger, "🚨 Завершение приложения - отменяем все LLM запросы!")
#     cancellation_manager.cancel_all_requests()

# atexit.register(cleanup_on_exit)

# Создаем FastAPI приложение
app = FastAPI(
    title="Analyse Text API",
    description="API для анализа персонажей художественных произведений",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Настройка CORS для frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Безопасность - доверенные хосты
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "*.localhost"]
)

# Подключаем роуты
app.include_router(projects.router)

@app.on_event("startup")
async def startup_event():
    """Инициализация при запуске приложения"""
    # from .services.llm_nlp.monitoring.log_formatter import start_processing_block, end_processing_block  # DEPRECATED - убрано
    start_processing_block(logger, "Запуск приложения Analyse Text API")
    
    # Инициализируем базу данных
    success = init_database()
    if success:
        log_success(logger, "База данных успешно инициализирована")
    else:
        log_error(logger, "Ошибка инициализации базы данных")
    
    # Создаем необходимые директории
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("cache", exist_ok=True)
    log_success(logger, "Директории созданы")
    
    # Инициализируем NLP модели в фоновом режиме
    initialize_nlp_models_background()
    
    end_processing_block(logger, "Запуск приложения Analyse Text API")

@app.on_event("shutdown")
async def shutdown_event():
    """Очистка при завершении приложения"""
    # from .services.llm_nlp.monitoring.log_formatter import start_processing_block, end_processing_block  # DEPRECATED - убрано
    start_processing_block(logger, "Завершение работы приложения")
    
    # # Отменяем все активные LLM запросы - DEPRECATED - убрано
    # log_warning(logger, "🚨 FastAPI shutdown - отменяем все LLM запросы!")
    # cancellation_manager.cancel_all_requests()
    end_processing_block(logger, "Завершение работы приложения")

@app.get("/")
async def root():
    """Корневой эндпоинт"""
    return {
        "message": "Analyse Text API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """Проверка состояния API"""
    return {
        "status": "healthy",
        "database": "connected",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )
