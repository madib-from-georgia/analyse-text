"""
Модуль конфигурации NLP анализов
"""

from .nlp_config import (
    LayerConfig,
    NLPAnalysisConfig,
    NLPConfigManager,
    get_nlp_config_manager,
    get_nlp_config
)

__all__ = [
    'LayerConfig',
    'NLPAnalysisConfig', 
    'NLPConfigManager',
    'get_nlp_config_manager',
    'get_nlp_config'
]
