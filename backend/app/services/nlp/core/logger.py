"""
SimpleNLPLogger - простая и эффективная система логирования для NLP v3
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict


class SimpleNLPLogger:
    """
    Простая и эффективная система логирования для NLP v3
    
    Особенности:
    - Лаконичные и информативные сообщения
    - Автоматическое создание лог-файлов
    - Вывод в консоль + сохранение в файл
    """
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.session_dir = Path(f"logs/nlp/{session_id}")
        self.session_dir.mkdir(parents=True, exist_ok=True)
        
        self.log_file = self.session_dir / "session.log"
        self.start_time = time.time()
        
        # Инициализация лога
        self._write_log(f"🚀 Начата сессия NLP v3: {session_id}")
        self._write_log(f"📁 Директория: {self.session_dir}")
    
    def log_step_start(self, step_name: str, input_data: Dict[str, Any]) -> float:
        """
        Логирование начала этапа
        
        Args:
            step_name: Название этапа
            input_data: Входные данные (text_length, characters_count и т.д.)
            
        Returns:
            float: Время начала этапа для последующего расчета длительности
        """
        msg = f"▶️  {step_name}"
        
        if 'text_length' in input_data:
            msg += f" (текст: {input_data['text_length']} символов)"
        if 'characters_count' in input_data:
            msg += f" (персонажей: {input_data['characters_count']})"
        if 'method' in input_data:
            msg += f" (метод: {input_data['method']})"
            
        self._write_log(msg)
        print(f"  {msg}")
        return time.time()
    
    def log_step_complete(self, step_name: str, start_time: float, 
                         output_data: Dict[str, Any]) -> None:
        """
        Логирование завершения этапа
        
        Args:
            step_name: Название этапа
            start_time: Время начала этапа (из log_step_start)
            output_data: Выходные данные (count, success_rate и т.д.)
        """
        duration = time.time() - start_time
        
        msg = f"✅ {step_name} завершен за {duration:.2f}с"
        
        if 'count' in output_data:
            msg += f" (получено: {output_data['count']})"
        if 'success_rate' in output_data:
            msg += f" (успешность: {output_data['success_rate']:.1%})"
        if 'status' in output_data:
            msg += f" (статус: {output_data['status']})"
            
        self._write_log(msg)
        print(f"  {msg}")
    
    def log_error(self, step_name: str, error: Exception) -> None:
        """
        Логирование ошибки
        
        Args:
            step_name: Название этапа, где произошла ошибка
            error: Объект исключения
        """
        msg = f"❌ Ошибка в {step_name}: {str(error)}"
        self._write_log(msg)
        print(f"  {msg}")
    
    def log_warning(self, step_name: str, warning: str) -> None:
        """
        Логирование предупреждения
        
        Args:
            step_name: Название этапа
            warning: Текст предупреждения
        """
        msg = f"⚠️  {step_name}: {warning}"
        self._write_log(msg)
        print(f"  {msg}")
    
    def log_session_complete(self, final_stats: Dict[str, Any]) -> None:
        """
        Логирование завершения сессии
        
        Args:
            final_stats: Финальная статистика сессии
        """
        total_time = time.time() - self.start_time
        
        msg = f"🎉 Сессия завершена за {total_time:.2f}с"
        
        if 'total_characters' in final_stats:
            msg += f" (персонажей: {final_stats['total_characters']})"
        if 'total_analyses' in final_stats:
            msg += f" (анализов: {final_stats['total_analyses']})"
        if 'demo_mode' in final_stats:
            msg += " (демо-режим)"
            
        self._write_log(msg)
        print(f"  {msg}")
        
        # Сохранение финальной статистики
        stats_file = self.session_dir / "statistics.json"
        with open(stats_file, 'w', encoding='utf-8') as f:
            json.dump({
                'session_id': self.session_id,
                'total_duration': total_time,
                'completed_at': datetime.now().isoformat(),
                **final_stats
            }, f, ensure_ascii=False, indent=2)
    
    def _write_log(self, message: str) -> None:
        """
        Запись в лог-файл
        
        Args:
            message: Сообщение для записи
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] {message}\n")
    
    def info(self, message: str) -> None:
        """
        Логирование информационного сообщения
        
        Args:
            message: Информационное сообщение
        """
        self._write_log(f"ℹ️  {message}")
        print(f"  ℹ️  {message}")
    
    def debug(self, message: str) -> None:
        """
        Логирование отладочного сообщения
        
        Args:
            message: Отладочное сообщение
        """
        self._write_log(f"🐛 {message}")
        print(f"  🐛 {message}")
    
    def error(self, message: str) -> None:
        """
        Логирование ошибки
        
        Args:
            message: Сообщение об ошибке
        """
        self._write_log(f"❌ {message}")
        print(f"  ❌ {message}")
