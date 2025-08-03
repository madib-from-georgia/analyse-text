"""
Вспомогательные функции для enhanced_character_analysis
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)

def save_llm_response(response_data: Dict[str, Any], analysis_type: str, character_name: str = "UNKNOWN") -> None:
    """
    Сохраняет JSON-ответ от LLM в файл.
    
    Args:
        response_data: Данные для сохранения (обычно словарь)
        analysis_type: Тип анализа (например, "behavior_analysis", "emotion_analysis")
        character_name: Имя персонажа или идентификатор анализа
    """
    try:
        # Создаем папку для отчетов, если она не существует
        reports_dir = os.path.join("reports", "llm", "analysis")
        os.makedirs(reports_dir, exist_ok=True)
        
        # Создаем уникальное имя файла
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"{analysis_type}_{character_name}_{timestamp}.json"
        filepath = os.path.join(reports_dir, filename)
        
        # Сохраняем данные в файл
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(response_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"💾 Сохранен JSON-ответ от LLM: {filepath}")
        
    except Exception as e:
        logger.error(f"❌ Ошибка сохранения JSON-ответа от LLM: {e}")
