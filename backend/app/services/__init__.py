from .nlp_processing import get_nlp_processor, process_text_for_analysis, process_text_for_analysis_async, deserialize_nlp_result

# Для обратной совместимости
def nlp_processor():
    """Получение глобального экземпляра NLP процессора"""
    return get_nlp_processor()
# from .yandex_gpt import yandex_gpt_client, analyze_character_with_yandex, test_yandex_gpt_connection  # ВРЕМЕННО ОТКЛЮЧЕНО

__all__ = [
    "nlp_processor",
    "get_nlp_processor",
    "process_text_for_analysis",
    "process_text_for_analysis_async",
    "deserialize_nlp_result",
    "yandex_gpt_client",
    "analyze_character_with_yandex",
    "test_yandex_gpt_connection"
]
