#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Скрипт для ручной инициализации NLP моделей
Запуск: python scripts/init_models.py
"""

import sys
import os
from pathlib import Path

if __name__ == "__main__":
    # Меняем рабочую директорию на корень проекта
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    # Добавляем путь к backend для импорта
    backend_path = project_root / "backend"
    sys.path.insert(0, str(backend_path))
    
    # Импортируем и запускаем инициализацию
    from initialize_models import main
    
    print("🚀 Запуск инициализации NLP моделей...")
    print("=" * 60)
    
    success = main()
    
    print("=" * 60)
    if success:
        print("✅ Инициализация завершена успешно!")
        print("💡 Теперь можете запускать приложение: python -m backend.app.main")
    else:
        print("⚠️  Инициализация завершена с ошибками.")
        print("💡 Проверьте логи выше и установите недостающие зависимости.")
    
    sys.exit(0 if success else 1)
