"""
Утилиты для логирования и сохранения промптов/ответов chunked_character_analysis
"""

import logging
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

class ChunkedAnalysisLogger:
    """Логгер для chunked анализа"""
    
    def __init__(self, save_to_files: bool = True):
        self.save_to_files = save_to_files
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if self.save_to_files:
            self.setup_directories()
    
    def setup_directories(self):
        """Создание директорий для сохранения файлов"""
        # ОТКЛЮЧЕНО: Создание отчетов chunked_analysis
        # base_dir = Path("reports/chunked_analysis")
        # self.prompts_dir = base_dir / "prompts" / self.session_id
        # self.responses_dir = base_dir / "responses" / self.session_id
        # self.statistics_dir = base_dir / "statistics" / self.session_id
        
        # for directory in [self.prompts_dir, self.responses_dir, self.statistics_dir]:
        #     directory.mkdir(parents=True, exist_ok=True)
        
        # logger.info(f"📁 Созданы директории для сессии: {self.session_id}")
        
        # Заглушки для совместимости
        self.prompts_dir = None
        self.responses_dir = None
        self.statistics_dir = None
        logger.debug(f"📁 Создание отчетов отключено для сессии: {self.session_id}")
    
    def log_start_analysis(self, text_length: int, chunk_count: int, chunk_size: int):
        """Логирование начала анализа"""
        logger.info("🚀 НАЧАЛО CHUNKED АНАЛИЗА")
        logger.info(f"📄 Длина текста: {text_length:,} символов")
        logger.info(f"🔪 Разбито на чанков: {chunk_count}")
        logger.info(f"📏 Размер чанка: {chunk_size:,} символов")
        logger.info(f"🆔 ID сессии: {self.session_id}")
    
    def log_chunk_processing(self, chunk_id: str, chunk_length: int, characters_count: int):
        """Логирование обработки чанка"""
        logger.info(f"🔄 Обрабатываем {chunk_id}")
        logger.info(f"  📏 Размер чанка: {chunk_length:,} символов")
        logger.info(f"  👥 Персонажей для анализа: {characters_count}")
    
    def log_chunk_success(self, chunk_id: str, processing_time: float, findings: Dict[str, int]):
        """Логирование успешной обработки чанка"""
        total_findings = sum(findings.values())
        logger.info(f"✅ {chunk_id} обработан за {processing_time:.2f}с")
        logger.info(f"  📊 Найдено: {total_findings} элементов")
        logger.info(f"    🎭 Поведений: {findings.get('behaviors', 0)}")
        logger.info(f"    😊 Эмоций: {findings.get('emotions', 0)}")
        logger.info(f"    🗣️ Реплик: {findings.get('speech', 0)}")
        logger.info(f"    🤝 Взаимодействий: {findings.get('interactions', 0)}")
    
    def log_chunk_error(self, chunk_id: str, error: str):
        """Логирование ошибки чанка"""
        logger.error(f"❌ Ошибка в {chunk_id}: {error}")
    
    def log_final_results(self, total_time: float, total_chunks: int, successful_chunks: int, 
                         total_findings: Dict[str, int]):
        """Логирование финальных результатов"""
        success_rate = (successful_chunks / total_chunks * 100) if total_chunks > 0 else 0
        overall_total = sum(total_findings.values())
        
        logger.info("🏁 АНАЛИЗ ЗАВЕРШЕН")
        logger.info(f"⏱️ Общее время: {total_time:.2f}с")
        logger.info(f"📊 Чанков обработано: {successful_chunks}/{total_chunks} ({success_rate:.1f}%)")
        logger.info(f"🎯 Всего найдено: {overall_total} элементов")
        logger.info(f"  🎭 Поведений: {total_findings.get('behaviors', 0)}")
        logger.info(f"  😊 Эмоций: {total_findings.get('emotions', 0)}")
        logger.info(f"  🗣️ Реплик: {total_findings.get('speech', 0)}")
        logger.info(f"  🤝 Взаимодействий: {total_findings.get('interactions', 0)}")
    
    def save_prompt(self, chunk_id: str, prompt: str, characters_info: Dict[str, Any]):
        """Сохранение промпта в файл"""
        # ОТКЛЮЧЕНО: Сохранение промптов в файлы
        if not self.save_to_files or not self.prompts_dir:
            return
        
        # try:
        #     timestamp = datetime.now().strftime("%H%M%S_%f")[:-3]
        #     filename = f"{chunk_id}_{timestamp}_prompt.txt"
        #     filepath = self.prompts_dir / filename
        #
        #     with open(filepath, 'w', encoding='utf-8') as f:
        #         f.write(f"TIMESTAMP: {datetime.now().isoformat()}\n")
        #         f.write(f"CHUNK_ID: {chunk_id}\n")
        #         f.write(f"CHARACTERS_COUNT: {len(characters_info.get('characters', []))}\n")
        #         f.write(f"PROMPT_LENGTH: {len(prompt)} symbols\n")
        #         f.write("=" * 80 + "\n")
        #         f.write("CHARACTERS INFO:\n")
        #         f.write(json.dumps(characters_info, ensure_ascii=False, indent=2))
        #         f.write("\n" + "=" * 80 + "\n")
        #         f.write("PROMPT:\n")
        #         f.write(prompt)
        #
        #     logger.debug(f"💾 Промпт сохранен: {filename}")
        #
        # except Exception as e:
        #     logger.error(f"❌ Ошибка сохранения промпта {chunk_id}: {e}")
        
        logger.debug(f"💾 Сохранение промпта отключено для {chunk_id}")
    
    def save_response(self, chunk_id: str, response: str, parsed_data: Optional[Dict[str, Any]] = None):
        """Сохранение ответа LLM в файл"""
        # ОТКЛЮЧЕНО: Сохранение ответов в файлы
        if not self.save_to_files or not self.responses_dir:
            return
        
        # try:
        #     timestamp = datetime.now().strftime("%H%M%S_%f")[:-3]
        #     filename = f"{chunk_id}_{timestamp}_response.json"
        #     filepath = self.responses_dir / filename
        #
        #     response_data = {
        #         "timestamp": datetime.now().isoformat(),
        #         "chunk_id": chunk_id,
        #         "raw_response": response,
        #         "response_length": len(response),
        #         "parsed_data": parsed_data,
        #         "parsing_success": parsed_data is not None
        #     }
        #
        #     with open(filepath, 'w', encoding='utf-8') as f:
        #         json.dump(response_data, f, ensure_ascii=False, indent=2)
        #
        #     logger.debug(f"💾 Ответ сохранен: {filename}")
        #
        #     # Автоматически извлекаем clean JSON из raw_response
        #     try:
        #         clean_filepath = self._extract_clean_json_from_file(filepath, chunk_id, timestamp)
        #         if clean_filepath:
        #             logger.debug(f"✨ Clean JSON извлечен: {clean_filepath.name}")
        #     except Exception as e:
        #         logger.warning(f"⚠️ Не удалось извлечь clean JSON для {filename}: {e}")
        #
        # except Exception as e:
        #     logger.error(f"❌ Ошибка сохранения ответа {chunk_id}: {e}")
        
        logger.debug(f"💾 Сохранение ответа отключено для {chunk_id}")
    
    def save_statistics(self, statistics: Dict[str, Any]):
        """Сохранение статистики сессии"""
        # ОТКЛЮЧЕНО: Сохранение статистики в файлы
        if not self.save_to_files or not self.statistics_dir:
            return
        
        # try:
        #     filename = f"session_statistics_{self.session_id}.json"
        #     filepath = self.statistics_dir / filename
        #
        #     stats_data = {
        #         "session_id": self.session_id,
        #         "timestamp": datetime.now().isoformat(),
        #         "statistics": statistics
        #     }
        #
        #     with open(filepath, 'w', encoding='utf-8') as f:
        #         json.dump(stats_data, f, ensure_ascii=False, indent=2)
        #
        #     logger.info(f"📊 Статистика сохранена: {filename}")
        #
        # except Exception as e:
        #     logger.error(f"❌ Ошибка сохранения статистики: {e}")
        
        logger.debug(f"📊 Сохранение статистики отключено для сессии: {self.session_id}")
    
    def _extract_clean_json_from_file(self, response_filepath: Path, chunk_id: str, timestamp: str) -> Optional[Path]:
        """Извлечение clean JSON из конкретного файла ответа"""
        try:
            with open(response_filepath, 'r', encoding='utf-8') as f:
                response_data = json.load(f)
            
            raw_response = response_data.get('raw_response', '')
            if not raw_response:
                logger.warning(f"⚠️ Нет raw_response в файле {response_filepath.name}")
                return None
            
            # Извлекаем JSON из markdown блока
            json_content = None
            if raw_response.startswith('```') and raw_response.endswith('```'):
                # Убираем обертку ```
                content = raw_response.strip()
                if content.startswith('```json'):
                    content = content[7:]  # убираем ```json
                elif content.startswith('```'):
                    content = content[3:]   # убираем ```
                if content.endswith('```'):
                    content = content[:-3]  # убираем ```
                content = content.strip()
                
                try:
                    json_content = json.loads(content)
                except json.JSONDecodeError as e:
                    logger.warning(f"⚠️ Ошибка парсинга JSON в {response_filepath.name}: {e}")
                    return None
            else:
                # Пытаемся парсить как обычный JSON
                try:
                    json_content = json.loads(raw_response)
                except json.JSONDecodeError:
                    logger.warning(f"⚠️ raw_response не является валидным JSON в {response_filepath.name}")
                    return None
            
            if json_content:
                # Создаем clean файл
                clean_filename = f"{chunk_id}_{timestamp}_clean.json"
                clean_filepath = response_filepath.parent / clean_filename
                
                with open(clean_filepath, 'w', encoding='utf-8') as f:
                    json.dump(json_content, f, ensure_ascii=False, indent=2)
                
                return clean_filepath
                
        except Exception as e:
            logger.warning(f"⚠️ Ошибка извлечения clean JSON из {response_filepath.name}: {e}")
            return None

# Глобальный экземпляр логгера
chunked_logger = ChunkedAnalysisLogger()

def log_info(message: str):
    """Быстрый доступ к info логированию"""
    logger.info(message)

def log_error(message: str):
    """Быстрый доступ к error логированию"""
    logger.error(message)

def log_debug(message: str):
    """Быстрый доступ к debug логированию"""
    logger.debug(message)

def extract_raw_responses_from_session(session_id: str):
    """Извлечение raw_response из файлов ответов и сохранение как отдельные JSON"""
    responses_dir = Path(f"reports/chunked_analysis/responses/{session_id}")
    
    if not responses_dir.exists():
        log_error(f"❌ Директория сессии не найдена: {responses_dir}")
        return
    
    log_info(f"🔍 Извлекаем raw_response из сессии: {session_id}")
    
    extracted_count = 0
    for response_file in responses_dir.glob("*_response.json"):
        try:
            with open(response_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            raw_response = data.get("raw_response", "")
            if not raw_response:
                continue
            
            # Извлекаем JSON из raw_response
            json_start = raw_response.find('{')
            json_end = raw_response.rfind('}') + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = raw_response[json_start:json_end]
                try:
                    parsed_json = json.loads(json_str)
                    
                    # Создаем имя файла для чистого JSON
                    clean_filename = response_file.stem.replace("_response", "_clean.json")
                    clean_filepath = response_file.parent / clean_filename
                    
                    # Сохраняем чистый JSON
                    with open(clean_filepath, 'w', encoding='utf-8') as f:
                        json.dump(parsed_json, f, ensure_ascii=False, indent=2)
                    
                    extracted_count += 1
                    log_debug(f"✅ Извлечен: {clean_filename}")
                
                except json.JSONDecodeError as e:
                    log_debug(f"⚠️ Ошибка парсинга JSON в {response_file.name}: {e}")
            
        except Exception as e:
            log_error(f"❌ Ошибка обработки {response_file.name}: {e}")
    
    log_info(f"✅ Извлечено {extracted_count} чистых JSON файлов")

def extract_all_sessions_raw_responses():
    """Извлечение raw_response из всех сессий"""
    responses_base = Path("reports/chunked_analysis/responses")
    
    if not responses_base.exists():
        log_info("📁 Нет сессий для обработки")
        return
    
    sessions = [d for d in responses_base.iterdir() if d.is_dir()]
    log_info(f"🔍 Найдено сессий: {len(sessions)}")
    
    for session_dir in sessions:
        extract_raw_responses_from_session(session_dir.name)
