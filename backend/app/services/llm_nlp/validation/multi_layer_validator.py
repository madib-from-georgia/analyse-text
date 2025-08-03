"""
Многослойный валидатор - координация всех типов валидации
Обеспечение 100% качества через комплексную проверку
"""

import logging
from typing import Dict, Any, List
from ..core.models import QualityMetrics, Perfect100NLPResult
from ..core.exceptions import QualityThresholdError
from .local_validator import LocalValidator
from .llm_validator import LLMValidator
from .cross_validator import CrossValidator

logger = logging.getLogger(__name__)


class LayerValidationResult:
    """Результат валидации слоя"""
    def __init__(self, passed: bool, score: float, retry_suggestions: List[str] = None):
        self.passed = passed
        self.score = score
        self.retry_suggestions = retry_suggestions or []


class MultiLayerValidator:
    """
    Многослойный валидатор для комплексной проверки качества
    Координирует локальную, LLM и кросс-валидацию
    """
    
    def __init__(self, ai_router):
        # Инициализация всех типов валидаторов
        self.ai_router = ai_router
        self.local_validator = LocalValidator()
        self.llm_validator = LLMValidator(ai_router)
        self.cross_validator = CrossValidator(ai_router)
        
        # Загружаем пороги качества из конфигурации
        from ..config import get_nlp_config
        config = get_nlp_config()
        
        self.quality_thresholds = {
            'character': config.character.quality_threshold,
            'speech_attribution': config.character.quality_threshold,  # Используем тот же порог
            'structural': config.structural.quality_threshold,
            'semantic': config.semantic.quality_threshold,
            'contextual': config.contextual.quality_threshold,
            'relational': config.relational.quality_threshold,
            'overall': config.character.quality_threshold  # Используем порог персонажей как общий
        }
        
        # Веса для различных типов валидации
        self.validation_weights = {
            'local': 0.3,      # Быстрая локальная проверка
            'llm': 0.5,        # Глубокая LLM валидация
            'cross': 0.2       # Кросс-валидация между слоями
        }
        
        logger.info("🔍 MultiLayerValidator инициализирован со всеми компонентами")
        logger.info(f"🎯 Критические пороги: персонажи={self.quality_thresholds['character']}, "
                   f"речь={self.quality_thresholds['speech_attribution']}")
    
    async def validate_layer_result(self, layer_name: str, result: Dict[str, Any], 
                                  text: str, context: Dict[str, Any] = None) -> QualityMetrics:
        """
        Комплексная валидация результата слоя
        """
        
        logger.info(f"🔍 Многослойная валидация слоя {layer_name}")
        
        # 1. Локальная валидация (быстрая)
        local_metrics = await self.local_validator.validate_layer_result(layer_name, result, text)
        
        # 2. LLM валидация (глубокая) - только для критических слоев
        if layer_name in ['character', 'semantic', 'contextual', 'relational']:
            if layer_name == 'character':
                llm_metrics = await self.llm_validator.validate_character_layer(result, text)
            elif layer_name == 'semantic':
                llm_metrics = await self.llm_validator.validate_semantic_layer(result, text)
            elif layer_name == 'contextual':
                llm_metrics = await self.llm_validator.validate_contextual_layer(result, text)
            elif layer_name == 'relational':
                llm_metrics = await self.llm_validator.validate_relational_layer(result, text)
            else:
                llm_metrics = local_metrics
        else:
            llm_metrics = local_metrics  # Используем локальные метрики
        
        # 3. Комбинирование результатов
        combined_metrics = self._combine_validation_metrics(
            local_metrics, llm_metrics, layer_name
        )
        
        # 4. Проверка критических порогов
        await self._check_critical_thresholds(layer_name, combined_metrics)
        
        logger.info(f"🔍 Валидация {layer_name} завершена: {combined_metrics.overall_score:.3f}")
        
        return combined_metrics
    
    async def validate_layer_perfect(self, layer_name: str, result: Dict[str, Any],
                                   context: Dict[str, Any]) -> LayerValidationResult:
        """
        Валидация слоя для достижения 100% точности
        Возвращает объект LayerValidationResult с полями passed, score, retry_suggestions
        """
        
        logger.info(f"🔍 Валидация слоя {layer_name} для 100% точности")
        
        try:
            # Используем существующий метод валидации
            quality_metrics = await self.validate_layer_result(layer_name, result, "", context)
            
            threshold = self.quality_thresholds.get(layer_name, 0.95)
            # Используем overall_score как основную метрику
            score = quality_metrics.overall_score
            passed = score >= threshold
            
            retry_suggestions = []
            if not passed:
                retry_suggestions = [
                    f"Улучшить качество {layer_name} слоя",
                    f"Достичь порога {threshold:.2%}",
                    "Проверить входные данные"
                ]
            
            return LayerValidationResult(
                passed=passed,
                score=score,
                retry_suggestions=retry_suggestions
            )
            
        except Exception as e:
            logger.error(f"🔍 Ошибка валидации слоя {layer_name}: {e}")
            return LayerValidationResult(
                passed=False,
                score=0.0,
                retry_suggestions=[f"Исправить ошибку валидации: {str(e)}"]
            )
    
    async def validate_final_result(self, result: Perfect100NLPResult, text: str,
                                  layer_results: Dict[str, Dict[str, Any]]) -> QualityMetrics:
        """
        Финальная комплексная валидация всего результата
        """
        
        logger.info("🔍 Финальная многослойная валидация")
        
        # 1. Локальная валидация финального результата
        local_final_metrics = await self.local_validator.validate_final_result(result, text)
        
        # 2. LLM валидация финального результата
        llm_final_metrics = await self.llm_validator.validate_final_result(result, text)
        
        # 3. Кросс-валидация между слоями
        cross_validation_metrics = await self.cross_validator.validate_cross_layer_consistency(
            layer_results, text
        )
        
        # 4. Комбинирование всех типов валидации
        final_metrics = self._combine_all_validation_metrics(
            local_final_metrics, llm_final_metrics, cross_validation_metrics
        )
        
        # 5. Критическая проверка 100% требований
        await self._critical_final_validation(result, final_metrics)
        
        # 6. Проверка критических несоответствий
        critical_issues = await self.cross_validator.detect_critical_inconsistencies(layer_results)
        if critical_issues:
            logger.warning(f"🔍 Обнаружены критические несоответствия: {critical_issues}")
        
        logger.info(f"🔍 Финальная валидация завершена: {final_metrics.overall_score:.3f}")
        
        return final_metrics
    
    def _combine_validation_metrics(self, local_metrics: QualityMetrics,
                                  llm_metrics: QualityMetrics,
                                  layer_name: str) -> QualityMetrics:
        """Комбинирование метрик локальной и LLM валидации"""
        
        # Веса зависят от критичности слоя
        if layer_name == 'character':
            local_weight = 0.2
            llm_weight = 0.8  # Больший вес LLM для критического слоя
        else:
            local_weight = 0.4
            llm_weight = 0.6
        
        return QualityMetrics(
            character_accuracy=(local_metrics.character_accuracy * local_weight + 
                              llm_metrics.character_accuracy * llm_weight),
            speech_attribution_accuracy=(local_metrics.speech_attribution_accuracy * local_weight + 
                                       llm_metrics.speech_attribution_accuracy * llm_weight),
            structural_accuracy=(local_metrics.structural_accuracy * local_weight + 
                               llm_metrics.structural_accuracy * llm_weight),
            semantic_accuracy=(local_metrics.semantic_accuracy * local_weight + 
                             llm_metrics.semantic_accuracy * llm_weight),
            contextual_accuracy=(local_metrics.contextual_accuracy * local_weight + 
                               llm_metrics.contextual_accuracy * llm_weight),
            relational_accuracy=(local_metrics.relational_accuracy * local_weight + 
                               llm_metrics.relational_accuracy * llm_weight),
            overall_score=(local_metrics.overall_score * local_weight + 
                         llm_metrics.overall_score * llm_weight)
        )
    
    def _combine_all_validation_metrics(self, local_metrics: QualityMetrics,
                                      llm_metrics: QualityMetrics,
                                      cross_metrics: QualityMetrics) -> QualityMetrics:
        """Комбинирование всех типов валидации"""
        
        weights = self.validation_weights
        
        return QualityMetrics(
            character_accuracy=(
                local_metrics.character_accuracy * weights['local'] +
                llm_metrics.character_accuracy * weights['llm'] +
                cross_metrics.character_accuracy * weights['cross']
            ),
            speech_attribution_accuracy=(
                local_metrics.speech_attribution_accuracy * weights['local'] +
                llm_metrics.speech_attribution_accuracy * weights['llm'] +
                cross_metrics.speech_attribution_accuracy * weights['cross']
            ),
            structural_accuracy=(
                local_metrics.structural_accuracy * weights['local'] +
                llm_metrics.structural_accuracy * weights['llm'] +
                cross_metrics.structural_accuracy * weights['cross']
            ),
            semantic_accuracy=(
                local_metrics.semantic_accuracy * weights['local'] +
                llm_metrics.semantic_accuracy * weights['llm'] +
                cross_metrics.semantic_accuracy * weights['cross']
            ),
            contextual_accuracy=(
                local_metrics.contextual_accuracy * weights['local'] +
                llm_metrics.contextual_accuracy * weights['llm'] +
                cross_metrics.contextual_accuracy * weights['cross']
            ),
            relational_accuracy=(
                local_metrics.relational_accuracy * weights['local'] +
                llm_metrics.relational_accuracy * weights['llm'] +
                cross_metrics.relational_accuracy * weights['cross']
            ),
            overall_score=(
                local_metrics.overall_score * weights['local'] +
                llm_metrics.overall_score * weights['llm'] +
                cross_metrics.overall_score * weights['cross']
            )
        )
    
    async def _check_critical_thresholds(self, layer_name: str, 
                                       metrics: QualityMetrics):
        """Проверка критических порогов качества"""
        
        if layer_name == 'character':
            if metrics.character_accuracy < self.quality_thresholds['character']:
                raise QualityThresholdError(
                    f"Персонажный слой не достиг 100% точности: "
                    f"{metrics.character_accuracy:.3f} < {self.quality_thresholds['character']}",
                    required_threshold=self.quality_thresholds['character'],
                    actual_score=metrics.character_accuracy,
                    layer=layer_name
                )
            
            if metrics.speech_attribution_accuracy < self.quality_thresholds['speech_attribution']:
                raise QualityThresholdError(
                    f"Атрибуция речи не достигла 100% точности: "
                    f"{metrics.speech_attribution_accuracy:.3f} < {self.quality_thresholds['speech_attribution']}",
                    required_threshold=self.quality_thresholds['speech_attribution'],
                    actual_score=metrics.speech_attribution_accuracy,
                    layer=layer_name
                )
    
    async def _critical_final_validation(self, result: Perfect100NLPResult,
                                       metrics: QualityMetrics):
        """Критическая финальная проверка 100% требований"""
        
        # Проверка персонажей
        if metrics.character_accuracy < self.quality_thresholds['character']:
            raise QualityThresholdError(
                f"КРИТИЧЕСКАЯ ОШИБКА: Анализ персонажей не достиг 100% точности: "
                f"{metrics.character_accuracy:.3f}",
                required_threshold=self.quality_thresholds['character'],
                actual_score=metrics.character_accuracy,
                layer="character"
            )
        
        # Проверка атрибуции речи
        if metrics.speech_attribution_accuracy < self.quality_thresholds['speech_attribution']:
            raise QualityThresholdError(
                f"КРИТИЧЕСКАЯ ОШИБКА: Атрибуция речи не достигла 100% точности: "
                f"{metrics.speech_attribution_accuracy:.3f}",
                required_threshold=self.quality_thresholds['speech_attribution'],
                actual_score=metrics.speech_attribution_accuracy,
                layer="speech_attribution"
            )
        
        # Проверка общего качества
        if metrics.overall_score < self.quality_thresholds['overall']:
            raise QualityThresholdError(
                f"КРИТИЧЕСКАЯ ОШИБКА: Общее качество не достигло требуемого уровня: "
                f"{metrics.overall_score:.3f} < {self.quality_thresholds['overall']}",
                required_threshold=self.quality_thresholds['overall'],
                actual_score=metrics.overall_score,
                layer="overall"
            )
        
        logger.info("✅ Все критические требования выполнены")
    
    def get_validation_report(self, metrics: QualityMetrics) -> Dict[str, Any]:
        """Получение детального отчета о валидации"""
        
        return {
            'validation_summary': {
                'character_accuracy': {
                    'score': metrics.character_accuracy,
                    'threshold': self.quality_thresholds['character'],
                    'status': 'PASS' if metrics.character_accuracy >= self.quality_thresholds['character'] else 'FAIL'
                },
                'speech_attribution_accuracy': {
                    'score': metrics.speech_attribution_accuracy,
                    'threshold': self.quality_thresholds['speech_attribution'],
                    'status': 'PASS' if metrics.speech_attribution_accuracy >= self.quality_thresholds['speech_attribution'] else 'FAIL'
                },
                'overall_score': {
                    'score': metrics.overall_score,
                    'threshold': self.quality_thresholds['overall'],
                    'status': 'PASS' if metrics.overall_score >= self.quality_thresholds['overall'] else 'FAIL'
                }
            },
            'validation_components': {
                'local_validator': 'LocalValidator - эвристические проверки',
                'llm_validator': 'LLMValidator - экспертная LLM валидация',
                'cross_validator': 'CrossValidator - перекрестная проверка слоев'
            },
            'validation_weights': self.validation_weights,
            'quality_thresholds': self.quality_thresholds
        }
    
    async def validate_optimization_effectiveness(self, 
                                                expected_requests: int,
                                                actual_requests: int,
                                                processing_time: float) -> Dict[str, Any]:
        """Валидация эффективности оптимизации"""
        
        logger.info("🔍 Валидация эффективности оптимизации")
        
        # Проверка количества запросов
        request_efficiency = min(1.0, expected_requests / max(actual_requests, 1))
        
        # Проверка времени обработки (целевое время: до 30 секунд)
        target_time = 30.0
        time_efficiency = min(1.0, target_time / max(processing_time, 1))
        
        # Общая оценка оптимизации
        optimization_score = (request_efficiency * 0.6 + time_efficiency * 0.4)
        
        optimization_report = {
            'request_optimization': {
                'expected_requests': expected_requests,
                'actual_requests': actual_requests,
                'efficiency': request_efficiency,
                'status': 'OPTIMAL' if request_efficiency >= 0.9 else 'SUBOPTIMAL'
            },
            'time_optimization': {
                'processing_time': processing_time,
                'target_time': target_time,
                'efficiency': time_efficiency,
                'status': 'FAST' if time_efficiency >= 0.8 else 'SLOW'
            },
            'overall_optimization': {
                'score': optimization_score,
                'status': 'EXCELLENT' if optimization_score >= 0.9 else 
                         'GOOD' if optimization_score >= 0.8 else 'NEEDS_IMPROVEMENT'
            }
        }
        
        logger.info(f"🔍 Оптимизация: запросы {request_efficiency:.3f}, "
                   f"время {time_efficiency:.3f}, общее {optimization_score:.3f}")
        
        return optimization_report
