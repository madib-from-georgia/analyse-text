"""
Исключения для LLM-основанного NLP модуля
"""


class LLMNLPError(Exception):
    """Базовое исключение для LLM NLP модуля"""
    pass


class ValidationError(LLMNLPError):
    """Ошибка валидации результатов"""
    
    def __init__(self, message: str, layer: str = None, score: float = None):
        super().__init__(message)
        self.layer = layer
        self.score = score


class ProcessingError(LLMNLPError):
    """Ошибка обработки слоя"""
    
    def __init__(self, message: str, layer: str = None, attempt: int = None):
        super().__init__(message)
        self.layer = layer
        self.attempt = attempt


class OptimizationError(LLMNLPError):
    """Ошибка оптимизации запросов"""
    
    def __init__(self, message: str, pipeline_type: str = None):
        super().__init__(message)
        self.pipeline_type = pipeline_type


class LLMConnectionError(LLMNLPError):
    """Ошибка подключения к LLM"""
    
    def __init__(self, message: str, provider: str = None, retry_count: int = None):
        super().__init__(message)
        self.provider = provider
        self.retry_count = retry_count


class QualityThresholdError(ValidationError):
    """Ошибка недостижения порога качества"""
    
    def __init__(self, message: str, required_threshold: float, actual_score: float, layer: str = None):
        super().__init__(message, layer, actual_score)
        self.required_threshold = required_threshold
        self.actual_score = actual_score


class SpeechAttributionError(ProcessingError):
    """Критическая ошибка атрибуции речи"""
    
    def __init__(self, message: str, accuracy: float = None, coverage: float = None):
        super().__init__(message, "character")
        self.accuracy = accuracy
        self.coverage = coverage
