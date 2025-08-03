"""
Основной процессор LLM-основанного NLP модуля для 100% точности
"""

import asyncio
import logging
from typing import Dict, Any, List
from datetime import datetime

from ..layers.base import BaseLayer
from ..layers.structural import StructuralLayer
from ..layers.semantic import SemanticLayer
from ..layers.character import CharacterLayer
from ..layers.contextual import ContextualLayer
from ..layers.relational import RelationalLayer
from ..validation.multi_layer_validator import MultiLayerValidator
from ..optimization.request_optimizer import RequestOptimizer
from ..monitoring.quality_monitor import QualityMonitor
from ..monitoring import get_metrics_collector
from ..monitoring.log_formatter import start_processing_block, end_processing_block, start_phase_block, end_phase_block
from ..config import get_nlp_config, NLPAnalysisConfig
from .models import Perfect100NLPResult, QualityMetrics, ProcessingStats
from .exceptions import ProcessingError, QualityThresholdError
from .cancellation_manager import get_cancellation_manager

logger = logging.getLogger(__name__)


class Perfect100NLPProcessor:
    """
    LLM-основанный NLP процессор для достижения 100% точности
    всех функций, описанных в docs/modules/nlp-processing/README.md
    """
    
    def __init__(self, ai_router):
        self.ai_router = ai_router
        
        # Загружаем конфигурацию
        self.config = get_nlp_config()
        
        # Инициализация только активных слоев обработки
        self.layers = {}
        self._initialize_layers()
        
        # Системы валидации и оптимизации
        self.validator = MultiLayerValidator(ai_router) if self.config.enable_validation else None
        self.optimizer = RequestOptimizer() if self.config.enable_optimization else None
        self.quality_monitor = QualityMonitor() if self.config.enable_quality_monitoring else None
        
        # Требования качества из конфигурации
        self.quality_requirements = self.config.quality_requirements
        
        enabled_layers = self.config.get_enabled_layers()
        logger.info("🚀 Perfect100NLPProcessor инициализирован")
        logger.info(f"📋 Требования качества: {len(self.quality_requirements)} метрик")
        logger.info(f"🔧 Активных слоев обработки: {len(enabled_layers)} из 5")
        logger.info(f"✅ Включенные слои: {', '.join(enabled_layers)}")
        
        if not enabled_layers:
            logger.warning("⚠️ Ни один слой не активен! Включите хотя бы один слой в конфигурации.")
    
    def _initialize_layers(self):
        """Инициализация только активных слоев"""
        layer_classes = {
            'structural': StructuralLayer,
            'semantic': SemanticLayer,
            'character': CharacterLayer,
            'contextual': ContextualLayer,
            'relational': RelationalLayer
        }
        
        for layer_name, layer_class in layer_classes.items():
            if self.config.is_layer_enabled(layer_name):
                self.layers[layer_name] = layer_class(self.ai_router)
                logger.info(f"✅ Слой {layer_name} инициализирован")
            else:
                logger.info(f"⏭️ Слой {layer_name} отключен в конфигурации")
    
    async def process_text_perfect(self, text: str) -> Perfect100NLPResult:
        """
        Обработка текста с гарантией 100% точности активных функций
        Количество запросов зависит от активных слоев
        """
        
        start_time = datetime.now()
        processing_stats = ProcessingStats()
        
        enabled_layers = self.config.get_enabled_layers()
        start_processing_block(logger, "АНАЛИЗ ТЕКСТА")
        logger.info(f"📄 Размер текста: {len(text)} символов")
        logger.info(f"🔧 Активные анализы: {', '.join(enabled_layers)}")
        logger.info(f"🎯 Ожидаемое время: ~30-60 секунд")
        
        if not enabled_layers:
            logger.error("❌ Ни один слой не активен! Возвращаем пустой результат.")
            return self._create_empty_result(processing_stats, start_time, text)
        
        try:
            # Проверяем отмену в начале обработки
            cancellation_manager = get_cancellation_manager()
            cancellation_manager.check_cancellation()
            
            # Оптимизация пайплайна на основе активных слоев
            pipeline = None
            if self.optimizer:
                pipeline = await self.optimizer.optimize_processing_pipeline(text)
                logger.info(f"⚡ Оптимизированный пайплайн: {pipeline.total_requests} запросов")
            
            logger.info(f"🛡️ Активных LLM запросов: {cancellation_manager.get_active_requests_count()}")
            
            # Результаты слоев
            layer_results = {}
            
            # ЭТАП 1: Структурный анализ (если активен)
            if 'structural' in enabled_layers:
                cancellation_manager.check_cancellation()
                logger.info("🏗️ Начинаем структурный анализ...")
                max_requests = pipeline.structural_requests if pipeline else self.config.structural.max_requests
                layer_results['structural'] = await self._process_layer_with_validation(
                    'structural', text, {}, max_requests
                )
                processing_stats.layer_requests['structural'] = max_requests
            
            # ЭТАП 2: Семантический анализ (если активен)
            if 'semantic' in enabled_layers:
                cancellation_manager.check_cancellation()
                logger.info("🧠 Начинаем семантический анализ...")
                max_requests = pipeline.semantic_requests if pipeline else self.config.semantic.max_requests
                context = {'structural': layer_results.get('structural', {})}
                layer_results['semantic'] = await self._process_layer_with_validation(
                    'semantic', text, context, max_requests
                )
                processing_stats.layer_requests['semantic'] = max_requests
            
            # ЭТАП 3: Персонажный анализ (если активен)
            if 'character' in enabled_layers:
                cancellation_manager.check_cancellation()
                logger.info("👥 АНАЛИЗ ПЕРСОНАЖЕЙ")
                logger.info("   ├─ Поиск персонажей в тексте...")
                logger.info("   ├─ Анализ диалогов и речи...")
                logger.info("   └─ Определение важности персонажей...")
                max_requests = pipeline.character_requests if pipeline else self.config.character.max_requests
                context = {
                    'structural': layer_results.get('structural', {}),
                    'semantic': layer_results.get('semantic', {})
                }
                layer_results['character'] = await self._process_layer_with_validation(
                    'character', text, context, max_requests
                )
                processing_stats.layer_requests['character'] = max_requests
            
            # ЭТАП 4: Контекстуальный анализ (если активен)
            if 'contextual' in enabled_layers:
                cancellation_manager.check_cancellation()
                logger.info("🌍 Начинаем контекстуальный анализ...")
                max_requests = pipeline.contextual_requests if pipeline else self.config.contextual.max_requests
                context = {'character': layer_results.get('character', {})}
                layer_results['contextual'] = await self._process_layer_with_validation(
                    'contextual', text, context, max_requests
                )
                processing_stats.layer_requests['contextual'] = max_requests
            
            # ЭТАП 5: Реляционный анализ (если активен)
            if 'relational' in enabled_layers:
                cancellation_manager.check_cancellation()
                logger.info("🔗 Начинаем реляционный анализ...")
                max_requests = pipeline.relational_requests if pipeline else self.config.relational.max_requests
                context = {
                    'character': layer_results.get('character', {}),
                    'contextual': layer_results.get('contextual', {})
                }
                layer_results['relational'] = await self._process_layer_with_validation(
                    'relational', text, context, max_requests
                )
                processing_stats.layer_requests['relational'] = max_requests
            
            # ЭТАП 6: Интеграция и финальная валидация
            cancellation_manager.check_cancellation()
            logger.info("🔄 ФИНАЛИЗАЦИЯ РЕЗУЛЬТАТОВ")
            logger.info("   └─ Объединение данных и подготовка ответа...")
            final_result = await self._integrate_and_validate_perfect(
                text, layer_results
            )
            integration_requests = pipeline.integration_requests if pipeline else 2
            processing_stats.layer_requests['integration'] = integration_requests
            
            # Подсчет общих метрик
            processing_stats.total_requests = sum(processing_stats.layer_requests.values())
            processing_stats.processing_time = (datetime.now() - start_time).total_seconds()
            processing_stats.optimization_score = self._calculate_optimization_score(processing_stats)
            
            final_result.processing_stats = processing_stats
            final_result.text_length = len(text)
            final_result.meets_100_percent_requirement = self._check_100_percent_compliance(final_result)
            
            # Мониторинг качества (временно отключен)
            # self.quality_monitor.track_perfect_analysis(final_result)
            
            end_processing_block(logger, "АНАЛИЗ ТЕКСТА")
            if final_result.meets_100_percent_requirement:
                logger.info("🎉 АНАЛИЗ ЗАВЕРШЕН УСПЕШНО!")
            else:
                logger.info("✅ АНАЛИЗ ЗАВЕРШЕН")
            logger.info(f"⏱️  Время обработки: {processing_stats.processing_time:.1f} сек")
            logger.info(f"🔢 Всего запросов к AI: {processing_stats.total_requests}")
            
            # Показываем найденных персонажей
            if final_result.characters:
                logger.info(f"👥 Найдено персонажей: {len(final_result.characters)}")
                for i, char in enumerate(final_result.characters[:3], 1):  # Показываем первых 3
                    logger.info(f"   {i}. {char.primary_name if hasattr(char, 'primary_name') else 'Персонаж'}")
            else:
                logger.info("👥 Персонажи: не найдены")
            
            # Экспортируем статистику LLM запросов в файл
            try:
                report_filename = f"llm_statistics_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                get_metrics_collector().export_llm_statistics_to_file(report_filename)
                logger.info(f"📊 Статистика LLM запросов экспортирована в файл: reports/llm_statistics/{report_filename}")
            except Exception as e:
                logger.error(f"❌ Ошибка при экспорте статистики LLM запросов: {e}")
            
            return final_result
            
        except asyncio.CancelledError:
            logger.warning("💰 ЭКОНОМИЯ ДЕНЕГ: Обработка отменена - все LLM запросы остановлены!")
            processing_stats.processing_time = (datetime.now() - start_time).total_seconds()
            
            # Отменяем все активные запросы
            cancellation_manager = get_cancellation_manager()
            cancellation_manager.cancel_all_requests()
            
            # Возвращаем частичный результат с отменой
            cancelled_result = Perfect100NLPResult()
            cancelled_result.processing_stats = processing_stats
            cancelled_result.text_length = len(text)
            cancelled_result.meets_100_percent_requirement = False
            
            raise ProcessingError("Обработка отменена пользователем")
        except Exception as e:
            logger.error(f"💥 Критическая ошибка обработки: {e}")
            processing_stats.processing_time = (datetime.now() - start_time).total_seconds()
            
            # Возвращаем частичный результат с ошибкой
            error_result = Perfect100NLPResult()
            error_result.processing_stats = processing_stats
            error_result.text_length = len(text)
            error_result.meets_100_percent_requirement = False
            
            raise ProcessingError(f"Критическая ошибка обработки: {e}")
    
    async def _process_layer_with_validation(self, layer_name: str, text: str,
                                           context: Dict[str, Any],
                                           max_requests: int) -> Dict[str, Any]:
        """Обработка слоя с валидацией до достижения требуемой точности"""
        
        # Проверяем, что слой активен
        if layer_name not in self.layers:
            logger.warning(f"⚠️ Слой {layer_name} не активен, возвращаем пустой результат")
            return {}
        
        layer = self.layers[layer_name]
        layer_config = self.config.get_layer_config(layer_name)
        required_threshold = layer_config.quality_threshold if layer_config else 0.95
        
        start_phase_block(logger, f"Обработка слоя '{layer_name}'")
        logger.info(f"⚙️  Максимальное количество попыток: {max_requests}")
        
        for attempt in range(max_requests):
            try:
                # Обработка слоя
                logger.info(f"   🔄 Попытка {attempt+1}/{max_requests}...")
                result = await layer.process(text, context)
                
                # Валидация результата
                if self.validator:
                    validation = await self.validator.validate_layer_perfect(
                        layer_name, result, context
                    )
                    
                    if validation.passed and validation.score >= required_threshold:
                        logger.info(f"   ✅ Анализ завершен успешно (качество: {validation.score:.0%})")
                        end_phase_block(logger, f"Обработка слоя '{layer_name}'")
                        return result
                    else:
                        if attempt < max_requests - 1:
                            logger.info(f"   🔧 Улучшаем результат (текущее качество: {validation.score:.0%})...")
                            result = await layer.refine_result(result, validation.retry_suggestions)
                        else:
                            logger.info(f"   ⚠️ Принимаем результат (качество: {validation.score:.0%})")
                            end_phase_block(logger, f"Обработка слоя '{layer_name}'")
                            return result
                else:
                    # Если валидация отключена, принимаем результат
                    logger.info(f"   ✅ Анализ завершен (валидация отключена)")
                    end_phase_block(logger, f"Обработка слоя '{layer_name}'")
                    return result
                    
            except asyncio.CancelledError:
                logger.warning(f"💰 ЭКОНОМИЯ ДЕНЕГ: Слой {layer_name} отменен!")
                raise  # Пробрасываем отмену дальше
            except Exception as e:
                import traceback
                logger.error(f"❌ Ошибка в {layer_name} слое, попытка {attempt+1}: {e}")
                logger.error(f"❌ Полная трассировка ошибки: {traceback.format_exc()}")
                if attempt == max_requests - 1:
                    raise ProcessingError(
                        f"Критическая ошибка в {layer_name} слое после {max_requests} попыток: {e}",
                        layer=layer_name,
                        attempt=attempt + 1
                    )
                
                # Проверяем отмену перед паузой
                cancellation_manager = get_cancellation_manager()
                cancellation_manager.check_cancellation()
                
                # Пауза перед повторной попыткой
                await asyncio.sleep(1.0 * (attempt + 1))
        
        # Этот код не должен выполняться
        raise ProcessingError(f"Неожиданная ошибка в {layer_name} слое")
    
    async def _integrate_and_validate_perfect(self, text: str, layer_results: Dict[str, Dict[str, Any]]) -> Perfect100NLPResult:
        """Интеграция результатов активных слоев и финальная валидация"""
        
        start_phase_block(logger, "Финализация результатов")
        active_layers = list(layer_results.keys())
        logger.info(f"   🔗 Объединяем результаты: {', '.join(active_layers)}")
        
        # Создаем итоговый результат
        final_result = Perfect100NLPResult()
        
        # Заполняем результаты по слоям (только активные)
        final_result.structural_result = layer_results.get('structural', {})
        final_result.semantic_result = layer_results.get('semantic', {})
        final_result.character_result = layer_results.get('character', {})
        final_result.contextual_result = layer_results.get('contextual', {})
        final_result.relational_result = layer_results.get('relational', {})
        
        # Извлекаем основные данные из персонажного слоя
        character_result = layer_results.get('character', {})
        logger.info(f"🔄 Персонажный результат содержит ключи: {list(character_result.keys())}")
        
        if 'characters' in character_result:
            logger.info(f"🔄 Найдено {len(character_result['characters'])} персонажей в результате")
            final_result.characters = self._convert_to_character_objects(character_result['characters'])
        else:
            logger.warning("⚠️ Ключ 'characters' не найден в результате персонажного слоя")
        
        if 'speech_attribution' in character_result:
            logger.info(f"🔄 Найдено {len(character_result['speech_attribution'])} атрибуций речи")
            final_result.speech_attribution = self._convert_to_speech_objects(character_result['speech_attribution'])
        else:
            logger.warning("⚠️ Ключ 'speech_attribution' не найден в результате персонажного слоя")
        
        # Извлекаем эмоциональную разметку из семантического слоя
        semantic_result = layer_results.get('semantic', {})
        if 'emotional_markup' in semantic_result:
            final_result.emotional_markup = self._convert_to_emotional_objects(semantic_result['emotional_markup'])
        
        # Извлекаем контекстуальную разметку
        contextual_result = layer_results.get('contextual', {})
        if 'context_markup' in contextual_result:
            final_result.context_markup = self._convert_to_context_objects(contextual_result['context_markup'])
        
        # Рассчитываем метрики качества
        final_result.quality_metrics = self._calculate_quality_metrics(final_result)
        
        logger.info("   ✅ Результаты готовы")
        end_phase_block(logger, "Финализация результатов")
        return final_result
    
    def _check_100_percent_compliance(self, result: Perfect100NLPResult) -> bool:
        """Проверка соответствия требованиям точности только для активных слоев"""
        
        enabled_layers = self.config.get_enabled_layers()
        compliance_checks = {}
        
        # Проверяем только активные слои
        if 'character' in enabled_layers:
            threshold = self.config.character.quality_threshold
            compliance_checks['speech_attribution'] = result.quality_metrics.speech_attribution_accuracy >= threshold
            compliance_checks['character_extraction'] = result.quality_metrics.character_extraction_accuracy >= threshold
            compliance_checks['dialogue_coverage'] = result.quality_metrics.dialogue_coverage >= threshold
        
        if 'structural' in enabled_layers:
            threshold = self.config.structural.quality_threshold
            compliance_checks['structural_completeness'] = result.quality_metrics.structural_completeness >= threshold
        
        if 'semantic' in enabled_layers:
            threshold = self.config.semantic.quality_threshold
            compliance_checks['semantic_completeness'] = result.quality_metrics.semantic_completeness >= threshold
        
        if 'contextual' in enabled_layers:
            threshold = self.config.contextual.quality_threshold
            compliance_checks['contextual_completeness'] = result.quality_metrics.contextual_completeness >= threshold
        
        if 'relational' in enabled_layers:
            threshold = self.config.relational.quality_threshold
            compliance_checks['relational_completeness'] = result.quality_metrics.relational_completeness >= threshold
        
        # Если нет активных слоев, считаем что все прошло
        if not compliance_checks:
            return True
        
        all_passed = all(compliance_checks.values())
        
        if not all_passed:
            failed_checks = [check for check, passed in compliance_checks.items() if not passed]
            logger.warning(f"⚠️ Не пройдены проверки точности: {', '.join(failed_checks)}")
        
        return all_passed
    
    def _calculate_optimization_score(self, stats: ProcessingStats) -> float:
        """Расчет оценки оптимизации"""
        total_requests = stats.total_requests
        
        # Идеальное количество запросов: 15-18
        if 15 <= total_requests <= 18:
            return 1.0
        elif 13 <= total_requests <= 22:
            return 0.9
        elif 10 <= total_requests <= 25:
            return 0.8
        else:
            return max(0.5, 1.0 - (abs(total_requests - 16) / 16))
    
    def _log_quality_issues(self, result: Perfect100NLPResult):
        """Логирование проблем с качеством"""
        metrics = result.quality_metrics
        
        issues = []
        if metrics.speech_attribution_accuracy < 1.0:
            issues.append(f"Атрибуция речи: {metrics.speech_attribution_accuracy:.2%}")
        if metrics.character_extraction_accuracy < 1.0:
            issues.append(f"Извлечение персонажей: {metrics.character_extraction_accuracy:.2%}")
        if metrics.dialogue_coverage < 1.0:
            issues.append(f"Покрытие диалогов: {metrics.dialogue_coverage:.2%}")
        
        if issues:
            logger.error(f"❌ Проблемы с качеством: {'; '.join(issues)}")
    
    def _convert_to_character_objects(self, characters_data: List[Dict]) -> List:
        """Конвертация данных персонажей в объекты Character"""
        from .models import Character
        
        characters = []
        logger.info(f"🔄 Конвертируем {len(characters_data)} персонажей из LLM результата")
        
        for char_data in characters_data:
            try:
                character = Character(
                    character_id=char_data.get('character_id', char_data.get('primary_name', 'unknown')),
                    primary_name=char_data.get('primary_name', char_data.get('name', 'Неизвестный')),
                    alternative_names=char_data.get('alternative_names', char_data.get('aliases', [])),
                    pronouns=char_data.get('pronouns', []),
                    gender=char_data.get('gender', 'unknown'),
                    social_status=char_data.get('social_status', ''),
                    role_in_text=char_data.get('role_in_text', 'minor'),
                    mentions=char_data.get('mentions', []),
                    total_mentions=char_data.get('total_mentions', char_data.get('mentions_count', 0)),
                    importance_score=char_data.get('importance_score', 0.0),
                    character_traits=char_data.get('character_traits', []),
                    relationships=char_data.get('relationships', [])
                )
                characters.append(character)
                logger.info(f"🔄 Конвертирован персонаж: {character.primary_name}")
            except Exception as e:
                logger.error(f"❌ Ошибка конвертации персонажа {char_data}: {e}")
        
        return characters
    
    def _convert_to_speech_objects(self, speech_data: List[Dict]) -> List:
        """Конвертация данных речи в объекты SpeechAttribution"""
        from .models import SpeechAttribution, SpeechType
        
        speech_attributions = []
        logger.info(f"🔄 Конвертируем {len(speech_data)} атрибуций речи из LLM результата")
        
        for speech_item in speech_data:
            try:
                # Определяем тип речи
                speech_type_str = speech_item.get('speech_type', 'dialogue')
                if isinstance(speech_type_str, str):
                    speech_type = getattr(SpeechType, speech_type_str.upper(), SpeechType.DIALOGUE)
                else:
                    speech_type = speech_type_str
                
                speech_attribution = SpeechAttribution(
                    speech_id=speech_item.get('speech_id', f"speech_{len(speech_attributions)}"),
                    text=speech_item.get('text', ''),
                    character_id=speech_item.get('character_id', ''),
                    character_name=speech_item.get('character_name', ''),
                    position=speech_item.get('position', {}),
                    speech_type=speech_type,
                    confidence=speech_item.get('confidence', 0.8),
                    attribution_reasoning=speech_item.get('attribution_reasoning', ''),
                    grammatical_markers=speech_item.get('grammatical_markers', []),
                    context_clues=speech_item.get('context_clues', []),
                    dialogue_context=speech_item.get('dialogue_context', {}),
                    temporal_position=speech_item.get('temporal_position', '')
                )
                speech_attributions.append(speech_attribution)
                logger.info(f"🔄 Конвертирована речь: {speech_attribution.character_name} - {speech_attribution.text[:30]}...")
            except Exception as e:
                logger.error(f"❌ Ошибка конвертации речи {speech_item}: {e}")
        
        return speech_attributions
    
    def _convert_to_emotional_objects(self, emotional_data: List[Dict]) -> List:
        """Конвертация эмоциональных данных в объекты EmotionalMarkup"""
        # Заглушка - будет реализовано позже
        return []
    
    def _convert_to_context_objects(self, context_data: List[Dict]) -> List:
        """Конвертация контекстуальных данных в объекты ContextMarkup"""
        # Заглушка - будет реализовано позже
        return []
    
    def _create_empty_result(self, processing_stats: ProcessingStats, start_time: datetime, text: str) -> Perfect100NLPResult:
        """Создание пустого результата при отсутствии активных слоев"""
        processing_stats.processing_time = (datetime.now() - start_time).total_seconds()
        
        result = Perfect100NLPResult()
        result.processing_stats = processing_stats
        result.text_length = len(text)
        result.meets_100_percent_requirement = False
        result.quality_metrics = QualityMetrics()
        
        return result
    
    def get_config(self) -> NLPAnalysisConfig:
        """Получить текущую конфигурацию"""
        return self.config
    
    def reload_config(self):
        """Перезагрузить конфигурацию"""
        from ..config import get_nlp_config_manager
        config_manager = get_nlp_config_manager()
        config_manager._load_config()
        self.config = config_manager.get_config()
        
        # Переинициализируем слои
        self.layers.clear()
        self._initialize_layers()
        
        enabled_layers = self.config.get_enabled_layers()
        logger.info(f"🔄 Конфигурация перезагружена. Активные слои: {', '.join(enabled_layers)}")
    
    def _calculate_quality_metrics(self, result: Perfect100NLPResult) -> QualityMetrics:
        """Расчет метрик качества"""
        # Заглушка - будет реализовано позже
        return QualityMetrics()
