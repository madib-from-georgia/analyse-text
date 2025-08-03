"""
Конфигурация NLP анализов для управления активными слоями обработки
"""

from typing import Dict, List, Optional
from dataclasses import dataclass
import os
import json
import logging

logger = logging.getLogger(__name__)


@dataclass
class LayerConfig:
    """Конфигурация отдельного слоя анализа"""
    enabled: bool = True
    max_requests: int = 3
    quality_threshold: float = 0.95
    description: str = ""


@dataclass
class NLPAnalysisConfig:
    """Основная конфигурация NLP анализов"""
    
    # Конфигурация слоев
    structural: LayerConfig
    semantic: LayerConfig
    character: LayerConfig
    contextual: LayerConfig
    relational: LayerConfig
    
    # Общие настройки
    enable_optimization: bool = True
    enable_validation: bool = True
    enable_quality_monitoring: bool = False
    
    # Требования качества
    quality_requirements: Dict[str, float] = None
    
    def __post_init__(self):
        if self.quality_requirements is None:
            self.quality_requirements = {
                'speech_attribution_accuracy': 1.0,
                'character_extraction_accuracy': 1.0,
                'dialogue_coverage': 1.0,
                'structural_completeness': 1.0,
                'semantic_completeness': 1.0,
                'contextual_completeness': 1.0,
                'relational_completeness': 1.0
            }
    
    def get_enabled_layers(self) -> List[str]:
        """Получить список активных слоев"""
        enabled_layers = []
        
        if self.structural.enabled:
            enabled_layers.append('structural')
        if self.semantic.enabled:
            enabled_layers.append('semantic')
        if self.character.enabled:
            enabled_layers.append('character')
        if self.contextual.enabled:
            enabled_layers.append('contextual')
        if self.relational.enabled:
            enabled_layers.append('relational')
            
        return enabled_layers
    
    def get_layer_config(self, layer_name: str) -> Optional[LayerConfig]:
        """Получить конфигурацию конкретного слоя"""
        return getattr(self, layer_name, None)
    
    def is_layer_enabled(self, layer_name: str) -> bool:
        """Проверить, активен ли слой"""
        layer_config = self.get_layer_config(layer_name)
        return layer_config.enabled if layer_config else False


class NLPConfigManager:
    """Менеджер конфигурации NLP анализов"""
    
    def __init__(self, config_file: Optional[str] = None):
        self.config_file = config_file or os.path.join(
            os.path.dirname(__file__), 'nlp_analysis_config.json'
        )
        self._config = None
        self._load_config()
    
    def _get_default_config(self) -> NLPAnalysisConfig:
        """Получить конфигурацию по умолчанию (только анализ персонажей)"""
        return NLPAnalysisConfig(
            structural=LayerConfig(
                enabled=False,
                max_requests=2,
                quality_threshold=0.95,
                description="Структурный анализ текста (отключен по умолчанию)"
            ),
            semantic=LayerConfig(
                enabled=False,
                max_requests=2,
                quality_threshold=0.95,
                description="Семантический анализ текста (отключен по умолчанию)"
            ),
            character=LayerConfig(
                enabled=True,
                max_requests=6,
                quality_threshold=1.0,
                description="Анализ персонажей (активен по умолчанию)"
            ),
            contextual=LayerConfig(
                enabled=False,
                max_requests=2,
                quality_threshold=0.95,
                description="Контекстуальный анализ (отключен по умолчанию)"
            ),
            relational=LayerConfig(
                enabled=False,
                max_requests=2,
                quality_threshold=0.95,
                description="Реляционный анализ (отключен по умолчанию)"
            ),
            enable_optimization=True,
            enable_validation=True,
            enable_quality_monitoring=False
        )
    
    def _load_config(self):
        """Загрузить конфигурацию из файла"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                
                # Создаем конфигурацию слоев
                layers = {}
                for layer_name in ['structural', 'semantic', 'character', 'contextual', 'relational']:
                    layer_data = config_data.get('layers', {}).get(layer_name, {})
                    layers[layer_name] = LayerConfig(
                        enabled=layer_data.get('enabled', layer_name == 'character'),
                        max_requests=layer_data.get('max_requests', 6 if layer_name == 'character' else 2),
                        quality_threshold=layer_data.get('quality_threshold', 1.0 if layer_name == 'character' else 0.95),
                        description=layer_data.get('description', f"{layer_name.title()} анализ")
                    )
                
                self._config = NLPAnalysisConfig(
                    **layers,
                    enable_optimization=config_data.get('enable_optimization', True),
                    enable_validation=config_data.get('enable_validation', True),
                    enable_quality_monitoring=config_data.get('enable_quality_monitoring', False),
                    quality_requirements=config_data.get('quality_requirements')
                )
                
                logger.info(f"✅ Конфигурация NLP загружена из {self.config_file}")
                logger.info(f"🔧 Активные слои: {', '.join(self._config.get_enabled_layers())}")
            else:
                logger.info("📝 Файл конфигурации не найден, используем настройки по умолчанию")
                self._config = self._get_default_config()
                self._save_config()
                
        except Exception as e:
            logger.error(f"❌ Ошибка загрузки конфигурации: {e}")
            logger.info("📝 Используем настройки по умолчанию")
            self._config = self._get_default_config()
    
    def _save_config(self):
        """Сохранить конфигурацию в файл"""
        try:
            # Создаем директорию если не существует
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            
            config_data = {
                'layers': {
                    'structural': {
                        'enabled': self._config.structural.enabled,
                        'max_requests': self._config.structural.max_requests,
                        'quality_threshold': self._config.structural.quality_threshold,
                        'description': self._config.structural.description
                    },
                    'semantic': {
                        'enabled': self._config.semantic.enabled,
                        'max_requests': self._config.semantic.max_requests,
                        'quality_threshold': self._config.semantic.quality_threshold,
                        'description': self._config.semantic.description
                    },
                    'character': {
                        'enabled': self._config.character.enabled,
                        'max_requests': self._config.character.max_requests,
                        'quality_threshold': self._config.character.quality_threshold,
                        'description': self._config.character.description
                    },
                    'contextual': {
                        'enabled': self._config.contextual.enabled,
                        'max_requests': self._config.contextual.max_requests,
                        'quality_threshold': self._config.contextual.quality_threshold,
                        'description': self._config.contextual.description
                    },
                    'relational': {
                        'enabled': self._config.relational.enabled,
                        'max_requests': self._config.relational.max_requests,
                        'quality_threshold': self._config.relational.quality_threshold,
                        'description': self._config.relational.description
                    }
                },
                'enable_optimization': self._config.enable_optimization,
                'enable_validation': self._config.enable_validation,
                'enable_quality_monitoring': self._config.enable_quality_monitoring,
                'quality_requirements': self._config.quality_requirements
            }
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"✅ Конфигурация сохранена в {self.config_file}")
            
        except Exception as e:
            logger.error(f"❌ Ошибка сохранения конфигурации: {e}")
    
    def get_config(self) -> NLPAnalysisConfig:
        """Получить текущую конфигурацию"""
        return self._config
    
    def update_layer_config(self, layer_name: str, enabled: Optional[bool] = None, 
                           max_requests: Optional[int] = None, 
                           quality_threshold: Optional[float] = None):
        """Обновить конфигурацию слоя"""
        layer_config = self._config.get_layer_config(layer_name)
        if not layer_config:
            logger.error(f"❌ Неизвестный слой: {layer_name}")
            return
        
        if enabled is not None:
            layer_config.enabled = enabled
        if max_requests is not None:
            layer_config.max_requests = max_requests
        if quality_threshold is not None:
            layer_config.quality_threshold = quality_threshold
        
        self._save_config()
        logger.info(f"✅ Конфигурация слоя {layer_name} обновлена")
    
    def enable_layer(self, layer_name: str):
        """Включить слой"""
        self.update_layer_config(layer_name, enabled=True)
    
    def disable_layer(self, layer_name: str):
        """Отключить слой"""
        self.update_layer_config(layer_name, enabled=False)
    
    def enable_only_character_analysis(self):
        """Включить только анализ персонажей (режим по умолчанию)"""
        self.update_layer_config('structural', enabled=False)
        self.update_layer_config('semantic', enabled=False)
        self.update_layer_config('character', enabled=True)
        self.update_layer_config('contextual', enabled=False)
        self.update_layer_config('relational', enabled=False)
        logger.info("✅ Включен только анализ персонажей")
    
    def enable_all_layers(self):
        """Включить все слои анализа"""
        for layer_name in ['structural', 'semantic', 'character', 'contextual', 'relational']:
            self.update_layer_config(layer_name, enabled=True)
        logger.info("✅ Включены все слои анализа")


# Глобальный экземпляр менеджера конфигурации
_config_manager = None

def get_nlp_config_manager() -> NLPConfigManager:
    """Получить глобальный экземпляр менеджера конфигурации"""
    global _config_manager
    if _config_manager is None:
        _config_manager = NLPConfigManager()
    return _config_manager

def get_nlp_config() -> NLPAnalysisConfig:
    """Получить текущую конфигурацию NLP"""
    return get_nlp_config_manager().get_config()
