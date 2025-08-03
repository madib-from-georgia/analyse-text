"""
FileManager - управление сохранением промежуточных результатов
"""

import json
from pathlib import Path
from typing import Any, Optional


class FileManager:
    """
    Управление сохранением промежуточных результатов
    
    Особенности:
    - Автоматическое создание структуры директорий
    - JSON сериализация с поддержкой пользовательских объектов
    - Символическая ссылка на последнюю сессию
    """
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.session_dir = Path(f"logs/nlp/{session_id}")
        self.session_dir.mkdir(parents=True, exist_ok=True)
        
        # Создание символической ссылки на последнюю сессию
        self._create_latest_link()
    
    def save_input_text(self, text: str) -> None:
        """
        Сохранение исходного текста
        
        Args:
            text: Исходный текст для анализа
        """
        input_file = self.session_dir / "input_text.txt"
        with open(input_file, 'w', encoding='utf-8') as f:
            f.write(text)
    
    def save_step(self, step_name: str, data: Any, step_number: Optional[int] = None) -> None:
        """
        Сохранение результата этапа
        
        Args:
            step_name: Название этапа (characters, speech_attribution и т.д.)
            data: Данные для сохранения
            step_number: Номер этапа для упорядочивания файлов
        """
        if step_number:
            filename = f"{step_number:02d}_{step_name}.json"
        else:
            filename = f"{step_name}.json"
            
        filepath = self.session_dir / filename
        
        # Конвертация в JSON-сериализуемый формат
        json_data = self._prepare_for_json(data)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)
    
    def load_step(self, step_name: str, step_number: Optional[int] = None) -> Optional[Any]:
        """
        Загрузка результата этапа
        
        Args:
            step_name: Название этапа
            step_number: Номер этапа
            
        Returns:
            Загруженные данные или None, если файл не существует
        """
        if step_number:
            filename = f"{step_number:02d}_{step_name}.json"
        else:
            filename = f"{step_name}.json"
            
        filepath = self.session_dir / filename
        
        if not filepath.exists():
            return None
            
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def get_session_dir(self) -> Path:
        """
        Получение пути к директории сессии
        
        Returns:
            Path: Путь к директории сессии
        """
        return self.session_dir
    
    def list_saved_steps(self) -> list[str]:
        """
        Получение списка сохраненных этапов
        
        Returns:
            Список названий файлов этапов
        """
        json_files = list(self.session_dir.glob("*.json"))
        return [f.stem for f in json_files if f.name != "statistics.json"]
    
    def _create_latest_link(self) -> None:
        """
        Создание символической ссылки на последнюю сессию
        """
        try:
            latest_link = Path("logs/nlp/latest")
            if latest_link.exists() or latest_link.is_symlink():
                latest_link.unlink()
            latest_link.symlink_to(self.session_dir.name)
        except (OSError, NotImplementedError):
            # Символические ссылки могут не поддерживаться на некоторых системах
            pass
    
    def _prepare_for_json(self, data: Any) -> Any:
        """
        Подготовка данных для JSON сериализации
        
        Args:
            data: Данные для подготовки
            
        Returns:
            JSON-сериализуемые данные
        """
        if hasattr(data, 'to_dict'):
            # Объекты с методом to_dict (наши модели)
            return data.to_dict()
        elif isinstance(data, list):
            # Списки - рекурсивно обрабатываем элементы
            return [self._prepare_for_json(item) for item in data]
        elif isinstance(data, dict):
            # Словари - рекурсивно обрабатываем значения
            return {k: self._prepare_for_json(v) for k, v in data.items()}
        else:
            # Примитивные типы - возвращаем как есть
            return data
