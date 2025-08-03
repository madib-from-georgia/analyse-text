#!/usr/bin/env python3
"""
Скрипт для извлечения raw_response из файлов ответов chunked_character_analysis
"""

import sys
import os
import logging

# Добавляем путь к модулям приложения
sys.path.append('.')

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

from app.services.chunked_character_analysis.utils import extract_all_sessions_raw_responses

def main():
    """Основная функция скрипта"""
    print("🔍 ИЗВЛЕЧЕНИЕ RAW RESPONSES ИЗ CHUNKED ANALYSIS")
    print("=" * 60)
    
    try:
        extract_all_sessions_raw_responses()
        print("\n✅ Извлечение завершено успешно!")
        print("📁 Результаты сохранены в reports/chunked_analysis/responses/")
        print("🔍 Ищите файлы с суффиксом _clean.json")
        
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())