"""
ResultsMerger - объединение результатов анализа со всех чанков
"""

import logging
from typing import List, Dict, Set
from collections import defaultdict
from ..enhanced_character_analysis.models import (
    EnhancedCharacter,
    BehaviorAnalysis,
    EmotionAnalysis,
    SpeechAttribution,
    CharacterInteraction
)
from .models import UnifiedAnalysisResult, ChunkedAnalysisResult
from .utils import log_info, log_debug, log_error

logger = logging.getLogger(__name__)

class ResultsMerger:
    """Объединение и дедупликация результатов анализа с множественных чанков"""
    
    def __init__(self, deduplication_enabled: bool = True):
        """
        Инициализация мерджера
        
        Args:
            deduplication_enabled: Включить дедупликацию схожих элементов
        """
        self.deduplication_enabled = deduplication_enabled
        log_info(f"🔗 ResultsMerger инициализирован (дедупликация: {'ВКЛ' if deduplication_enabled else 'ВЫКЛ'})")
    
    def merge_chunk_results(self, characters: List[EnhancedCharacter], 
                           chunk_results: List[UnifiedAnalysisResult],
                           text_length: int, chunk_size: int, overlap_size: int) -> ChunkedAnalysisResult:
        """
        Основной метод объединения результатов со всех чанков
        
        Args:
            characters: Список персонажей (из первого этапа)
            chunk_results: Результаты анализа всех чанков
            text_length: Длина исходного текста
            chunk_size: Размер чанка
            overlap_size: Размер перекрытия
            
        Returns:
            ChunkedAnalysisResult с объединенными данными
        """
        log_info("🔗 Начинаем объединение результатов чанков")
        log_info(f"  📊 Чанков для объединения: {len(chunk_results)}")
        log_info(f"  👥 Персонажей: {len(characters)}")
        
        # Фильтруем успешные результаты
        successful_results = [r for r in chunk_results if r.success]
        failed_results = [r for r in chunk_results if not r.success]
        
        log_info(f"  ✅ Успешных чанков: {len(successful_results)}")
        log_info(f"  ❌ Неудачных чанков: {len(failed_results)}")
        
        if not successful_results:
            log_error("❌ Нет успешных результатов для объединения")
            return self._create_failed_result(characters, chunk_results, text_length, chunk_size, overlap_size)
        
        # Собираем все данные
        all_behaviors = []
        all_emotions = []
        all_speech = []
        all_interactions = []
        
        for result in successful_results:
            all_behaviors.extend(result.behaviors)
            all_emotions.extend(result.emotions)
            all_speech.extend(result.speech_attributions)
            all_interactions.extend(result.interactions)
        
        log_info(f"  📈 Собрано элементов перед дедупликацией:")
        log_info(f"    🎭 Поведений: {len(all_behaviors)}")
        log_info(f"    😊 Эмоций: {len(all_emotions)}")
        log_info(f"    🗣️ Реплик: {len(all_speech)}")
        log_info(f"    🤝 Взаимодействий: {len(all_interactions)}")
        
        # Дедупликация если включена
        if self.deduplication_enabled:
            all_behaviors = self._deduplicate_behaviors(all_behaviors)
            all_emotions = self._deduplicate_emotions(all_emotions) 
            all_speech = self._deduplicate_speech(all_speech)
            all_interactions = self._deduplicate_interactions(all_interactions)
            
            log_info(f"  📉 После дедупликации:")
            log_info(f"    🎭 Поведений: {len(all_behaviors)}")
            log_info(f"    😊 Эмоций: {len(all_emotions)}")
            log_info(f"    🗣️ Реплик: {len(all_speech)}")
            log_info(f"    🤝 Взаимодействий: {len(all_interactions)}")
        
        # Присваиваем данные персонажам
        self._assign_data_to_characters(characters, all_behaviors, all_emotions, all_speech, all_interactions)
        
        # Вычисляем общее время обработки
        total_processing_time = sum(r.processing_time for r in chunk_results)
        
        # Создаем итоговый результат
        result = ChunkedAnalysisResult(
            characters=characters,
            success=len(successful_results) > 0,
            processing_time=total_processing_time,
            total_chunks=len(chunk_results),
            successful_chunks=len(successful_results),
            failed_chunks=len(failed_results),
            chunk_results=chunk_results,
            total_behaviors=len(all_behaviors),
            total_emotions=len(all_emotions),
            total_speech_attributions=len(all_speech),
            total_interactions=len(all_interactions),
            text_length=text_length,
            chunk_size_used=chunk_size,
            overlap_size_used=overlap_size
        )
        
        log_info("✅ Объединение результатов завершено")
        log_info(f"  🎯 Итого найдено: {result.total_behaviors + result.total_emotions + result.total_speech_attributions + result.total_interactions} элементов")
        
        return result
    
    def _create_failed_result(self, characters: List[EnhancedCharacter], 
                             chunk_results: List[UnifiedAnalysisResult],
                             text_length: int, chunk_size: int, overlap_size: int) -> ChunkedAnalysisResult:
        """Создание результата при полном провале анализа"""
        total_processing_time = sum(r.processing_time for r in chunk_results)
        
        return ChunkedAnalysisResult(
            characters=characters,
            success=False,
            processing_time=total_processing_time,
            total_chunks=len(chunk_results),
            successful_chunks=0,
            failed_chunks=len(chunk_results),
            chunk_results=chunk_results,
            text_length=text_length,
            chunk_size_used=chunk_size,
            overlap_size_used=overlap_size,
            error_message="Все чанки завершились с ошибками"
        )
    
    def _deduplicate_behaviors(self, behaviors: List[BehaviorAnalysis]) -> List[BehaviorAnalysis]:
        """Дедупликация поведенческих элементов"""
        if not behaviors:
            return []
        
        # Группируем по персонажам
        by_character = defaultdict(list)
        for behavior in behaviors:
            by_character[behavior.character_id].append(behavior)
        
        deduplicated = []
        
        for character_id, char_behaviors in by_character.items():
            # Сортируем по позиции
            char_behaviors.sort(key=lambda x: x.position)
            
            # Используем простую дедупликацию по описанию и типу
            seen_combinations = set()
            
            for behavior in char_behaviors:
                key = (behavior.action_type, behavior.description.strip().lower()[:50])
                
                if key not in seen_combinations:
                    seen_combinations.add(key)
                    deduplicated.append(behavior)
                else:
                    log_debug(f"🗑️ Удален дубликат поведения: {behavior.description[:30]}...")
        
        removed_count = len(behaviors) - len(deduplicated)
        if removed_count > 0:
            log_debug(f"🧹 Удалено дубликатов поведений: {removed_count}")
        
        return deduplicated
    
    def _deduplicate_emotions(self, emotions: List[EmotionAnalysis]) -> List[EmotionAnalysis]:
        """Дедупликация эмоциональных элементов"""
        if not emotions:
            return []
        
        # Группируем по персонажам
        by_character = defaultdict(list)
        for emotion in emotions:
            by_character[emotion.character_id].append(emotion)
        
        deduplicated = []
        
        for character_id, char_emotions in by_character.items():
            # Сортируем по позиции
            char_emotions.sort(key=lambda x: x.position)
            
            # Используем дедупликацию по типу эмоции и триггеру
            seen_combinations = set()
            
            for emotion in char_emotions:
                key = (emotion.emotion_type, emotion.trigger.strip().lower()[:50])
                
                if key not in seen_combinations:
                    seen_combinations.add(key)
                    deduplicated.append(emotion)
                else:
                    log_debug(f"🗑️ Удален дубликат эмоции: {emotion.emotion_type} - {emotion.trigger[:30]}...")
        
        removed_count = len(emotions) - len(deduplicated)
        if removed_count > 0:
            log_debug(f"🧹 Удалено дубликатов эмоций: {removed_count}")
        
        return deduplicated
    
    def _deduplicate_speech(self, speech_attributions: List[SpeechAttribution]) -> List[SpeechAttribution]:
        """Дедупликация реплик"""
        if not speech_attributions:
            return []
        
        # Группируем по персонажам
        by_character = defaultdict(list)
        for speech in speech_attributions:
            by_character[speech.character_id].append(speech)
        
        deduplicated = []
        
        for character_id, char_speech in by_character.items():
            # Сортируем по позиции
            char_speech.sort(key=lambda x: x.start_position)
            
            # Дедупликация по тексту реплики
            seen_texts = set()
            
            for speech in char_speech:
                text_key = speech.text.strip().lower()
                
                if text_key not in seen_texts and text_key:
                    seen_texts.add(text_key)
                    deduplicated.append(speech)
                else:
                    log_debug(f"🗑️ Удален дубликат реплики: '{speech.text[:30]}...'")
        
        removed_count = len(speech_attributions) - len(deduplicated)
        if removed_count > 0:
            log_debug(f"🧹 Удалено дубликатов реплик: {removed_count}")
        
        return deduplicated
    
    def _deduplicate_interactions(self, interactions: List[CharacterInteraction]) -> List[CharacterInteraction]:
        """Дедупликация взаимодействий"""
        if not interactions:
            return []
        
        # Сортируем по позиции
        interactions.sort(key=lambda x: x.position)
        
        # Дедупликация по участникам и типу
        seen_combinations = set()
        deduplicated = []
        
        for interaction in interactions:
            # Нормализуем порядок персонажей для консистентности
            char1, char2 = sorted([interaction.character1_id, interaction.character2_id])
            key = (char1, char2, interaction.interaction_type, interaction.description.strip().lower()[:50])
            
            if key not in seen_combinations:
                seen_combinations.add(key)
                deduplicated.append(interaction)
            else:
                log_debug(f"🗑️ Удален дубликат взаимодействия: {char1} <-> {char2} ({interaction.interaction_type})")
        
        removed_count = len(interactions) - len(deduplicated)
        if removed_count > 0:
            log_debug(f"🧹 Удалено дубликатов взаимодействий: {removed_count}")
        
        return deduplicated
    
    def _assign_data_to_characters(self, characters: List[EnhancedCharacter],
                                  behaviors: List[BehaviorAnalysis],
                                  emotions: List[EmotionAnalysis],
                                  speech_attributions: List[SpeechAttribution],
                                  interactions: List[CharacterInteraction]):
        """Присвоение данных персонажам"""
        
        log_debug("🔗 Присваиваем данные персонажам")
        
        # Очищаем существующие данные
        for char in characters:
            char.behaviors.clear()
            char.emotions.clear()
            char.speech_attributions.clear()
            char.interactions.clear()
        
        # Создаем индекс персонажей
        char_index = {char.character_id: char for char in characters}
        
        # Присваиваем поведения
        for behavior in behaviors:
            if behavior.character_id in char_index:
                char_index[behavior.character_id].behaviors.append(behavior)
        
        # Присваиваем эмоции
        for emotion in emotions:
            if emotion.character_id in char_index:
                char_index[emotion.character_id].emotions.append(emotion)
        
        # Присваиваем речь
        for speech in speech_attributions:
            if speech.character_id in char_index:
                char_index[speech.character_id].speech_attributions.append(speech)
        
        # Присваиваем взаимодействия (добавляем к обоим участникам)
        for interaction in interactions:
            if interaction.character1_id in char_index:
                char_index[interaction.character1_id].interactions.append(interaction)
            if interaction.character2_id in char_index:
                char_index[interaction.character2_id].interactions.append(interaction)
        
        # Логируем результаты
        for char in characters:
            if (char.behaviors or char.emotions or char.speech_attributions or char.interactions):
                log_debug(f"👤 {char.name}: "
                         f"{len(char.behaviors)} поведений, "
                         f"{len(char.emotions)} эмоций, "
                         f"{len(char.speech_attributions)} реплик, "
                         f"{len(char.interactions)} взаимодействий")
    
    def get_merge_statistics(self, chunk_results: List[UnifiedAnalysisResult]) -> Dict[str, any]:
        """Получение статистики объединения"""
        if not chunk_results:
            return {}
        
        successful_chunks = [r for r in chunk_results if r.success]
        
        # Статистика по чанкам
        chunk_stats = {
            'total_chunks': len(chunk_results),
            'successful_chunks': len(successful_chunks),
            'failed_chunks': len(chunk_results) - len(successful_chunks),
            'success_rate': len(successful_chunks) / len(chunk_results) * 100 if chunk_results else 0
        }
        
        # Статистика по находкам
        findings_stats = {
            'total_behaviors': sum(len(r.behaviors) for r in successful_chunks),
            'total_emotions': sum(len(r.emotions) for r in successful_chunks),
            'total_speech': sum(len(r.speech_attributions) for r in successful_chunks),
            'total_interactions': sum(len(r.interactions) for r in successful_chunks)
        }
        
        # Статистика по времени
        time_stats = {
            'total_processing_time': sum(r.processing_time for r in chunk_results),
            'average_chunk_time': sum(r.processing_time for r in successful_chunks) / len(successful_chunks) if successful_chunks else 0,
            'min_chunk_time': min(r.processing_time for r in successful_chunks) if successful_chunks else 0,
            'max_chunk_time': max(r.processing_time for r in successful_chunks) if successful_chunks else 0
        }
        
        return {
            **chunk_stats,
            **findings_stats,
            **time_stats
        }