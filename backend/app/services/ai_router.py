"""
Система маршрутизации AI запросов
"""

import logging
import os
from enum import Enum
from typing import Dict, List, Optional, Any
from .ai_client_factory import AIClientFactory
from .ai_client_interface import AIClientInterface

# from .llm_nlp.monitoring.log_formatter import (  # DEPRECATED - убрано
#     start_analysis_block,
#     end_analysis_block,
#     log_step,
#     log_error,
#     log_warning,
#     log_success,
#     log_info
# )

# Простое логирование
def log_info(logger, message):
    logger.info(message)

def log_success(logger, message):
    logger.info(f"✅ {message}")

def log_error(logger, message):
    logger.error(f"❌ {message}")

def log_warning(logger, message):
    logger.warning(f"⚠️ {message}")

def start_analysis_block(logger, message):
    logger.info(f"🚀 {message}")

def end_analysis_block(logger, message):
    logger.info(f"✅ {message} завершен")

def log_step(logger, message):
    logger.info(message)
logger = logging.getLogger(__name__)

class AIProvider(str, Enum):
    """Перечисление доступных AI провайдеров"""
    YANDEX_GPT = "yandex_gpt"
    CLAUDE = "claude"
    GPT4 = "gpt4"
    SPECIALIZED = "specialized"

class AnalysisType(str, Enum):
    """Перечисление типов анализа"""
    PHYSICAL_PORTRAIT = "physical_portrait"
    EMOTIONAL_PROFILE = "emotional_profile"
    SPEECH_CHARACTERISTICS = "speech_characteristics"
    INTERNAL_CONFLICTS = "internal_conflicts"
    MOTIVATION_GOALS = "motivation_goals"
    CHARACTER_RELATIONSHIPS = "character_relationships"
    BIOGRAPHY_BACKSTORY = "biography_backstory"
    SOCIAL_STATUS = "social_status"
    KEY_SCENES = "key_scenes"
    ACTING_TASKS = "acting_tasks"
    PRACTICAL_EXERCISES = "practical_exercises"
    SUBTEXT_ANALYSIS = "subtext_analysis"
    TEMPO_RHYTHM = "tempo_rhythm"
    PERSONALITY_TYPE = "personality_type"
    DEFENSE_MECHANISMS = "defense_mechanisms"
    TRAUMA_PTSD = "trauma_ptsd"
    ARCHETYPES = "archetypes"
    EMOTIONAL_INTELLIGENCE = "emotional_intelligence"
    COGNITIVE_DISTORTIONS = "cognitive_distortions"
    ATTACHMENT_STYLES = "attachment_styles"
    CHARACTER_VALIDATION = "character_validation"
    CHARACTER_EXTRACTION = "character_extraction"
    NLP_LAYER_PROCESSING = "nlp_layer_processing"

class AIRouterConfig:
    """Конфигурация маршрутизатора AI запросов"""
    
    def __init__(self):
        self.routing_strategy = os.getenv("ROUTING_STRATEGY", "module_based")
        self.load_balancing_enabled = os.getenv("AI_LOAD_BALANCING", "enabled") == "enabled"
        self.deployment_stage = os.getenv("DEPLOYMENT_STAGE", "mvp")
        
        # Универсальная настройка провайдера для всех модулей
        self.default_ai_provider = os.getenv("DEFAULT_AI_PROVIDER", None)
        
        # Приоритеты провайдеров (меньше = выше приоритет)
        self.provider_priorities = {
            "yandex_gpt": int(os.getenv("YANDEX_GPT_PRIORITY", "1")),
            "claude": int(os.getenv("CLAUDE_PRIORITY", "2")),
            "gpt4": int(os.getenv("GPT4_PRIORITY", "3")),
        }

class AIRouter:
    """Маршрутизатор AI запросов"""
    
    def __init__(self):
        self.config = AIRouterConfig()
        self.routing_rules = self._load_routing_rules()
        self.providers = {}  # Кэш провайдеров
        self.provider_status = {}  # Статус доступности провайдеров
    
    def _load_routing_rules(self) -> Dict[AnalysisType, List[AIProvider]]:
        """Загрузка правил маршрутизации из конфигурации"""
        
        # Если установлен универсальный провайдер - используем его для всех модулей
        if self.config.default_ai_provider:
            try:
                default_provider = AIProvider(self.config.default_ai_provider)
                log_info(logger, f"🔧 Использую универсального провайдера для всех модулей: {default_provider.value}")
                
                # Создаем маппинг всех типов анализа на один провайдер
                all_analysis_types = [
                    AnalysisType.PHYSICAL_PORTRAIT, AnalysisType.EMOTIONAL_PROFILE,
                    AnalysisType.SPEECH_CHARACTERISTICS, AnalysisType.INTERNAL_CONFLICTS,
                    AnalysisType.MOTIVATION_GOALS, AnalysisType.CHARACTER_RELATIONSHIPS,
                    AnalysisType.BIOGRAPHY_BACKSTORY, AnalysisType.SOCIAL_STATUS,
                    AnalysisType.KEY_SCENES, AnalysisType.ACTING_TASKS,
                    AnalysisType.PRACTICAL_EXERCISES, AnalysisType.SUBTEXT_ANALYSIS,
                    AnalysisType.TEMPO_RHYTHM, AnalysisType.PERSONALITY_TYPE,
                    AnalysisType.DEFENSE_MECHANISMS, AnalysisType.TRAUMA_PTSD,
                    AnalysisType.ARCHETYPES, AnalysisType.EMOTIONAL_INTELLIGENCE,
                    AnalysisType.COGNITIVE_DISTORTIONS, AnalysisType.ATTACHMENT_STYLES,
                    AnalysisType.CHARACTER_VALIDATION, AnalysisType.CHARACTER_EXTRACTION,
                    AnalysisType.NLP_LAYER_PROCESSING
                ]
                
                return {analysis_type: [default_provider] for analysis_type in all_analysis_types}
                
            except ValueError as e:
                log_warning(logger, f"⚠️ Неверное значение DEFAULT_AI_PROVIDER: {self.config.default_ai_provider}. Использую стандартные правила.")
        
        # Базовые правила маршрутизации по этапам развертывания
        stage_rules = {
            "mvp": {
                AnalysisType.PHYSICAL_PORTRAIT: [AIProvider.YANDEX_GPT],
                AnalysisType.SPEECH_CHARACTERISTICS: [AIProvider.YANDEX_GPT],
                AnalysisType.MOTIVATION_GOALS: [AIProvider.YANDEX_GPT],
                AnalysisType.BIOGRAPHY_BACKSTORY: [AIProvider.YANDEX_GPT],
                AnalysisType.SOCIAL_STATUS: [AIProvider.YANDEX_GPT],
                AnalysisType.EMOTIONAL_PROFILE: [AIProvider.YANDEX_GPT],
                AnalysisType.INTERNAL_CONFLICTS: [AIProvider.YANDEX_GPT],
                AnalysisType.CHARACTER_RELATIONSHIPS: [AIProvider.YANDEX_GPT],
                AnalysisType.SUBTEXT_ANALYSIS: [AIProvider.YANDEX_GPT],
                AnalysisType.CHARACTER_VALIDATION: [AIProvider.YANDEX_GPT],
                AnalysisType.CHARACTER_EXTRACTION: [AIProvider.YANDEX_GPT],
                AnalysisType.NLP_LAYER_PROCESSING: [AIProvider.YANDEX_GPT],
            },
            "extended": {
                AnalysisType.PHYSICAL_PORTRAIT: [AIProvider.YANDEX_GPT],
                AnalysisType.SPEECH_CHARACTERISTICS: [AIProvider.YANDEX_GPT],
                AnalysisType.MOTIVATION_GOALS: [AIProvider.YANDEX_GPT],
                AnalysisType.BIOGRAPHY_BACKSTORY: [AIProvider.YANDEX_GPT],
                AnalysisType.SOCIAL_STATUS: [AIProvider.YANDEX_GPT],
                AnalysisType.EMOTIONAL_PROFILE: [AIProvider.YANDEX_GPT],
                AnalysisType.INTERNAL_CONFLICTS: [AIProvider.YANDEX_GPT],
                AnalysisType.CHARACTER_RELATIONSHIPS: [AIProvider.YANDEX_GPT],
                AnalysisType.SUBTEXT_ANALYSIS: [AIProvider.YANDEX_GPT],
                AnalysisType.PERSONALITY_TYPE: [AIProvider.GPT4, AIProvider.YANDEX_GPT],
                AnalysisType.EMOTIONAL_INTELLIGENCE: [AIProvider.GPT4],
                AnalysisType.COGNITIVE_DISTORTIONS: [AIProvider.GPT4],
                AnalysisType.ATTACHMENT_STYLES: [AIProvider.GPT4],
                AnalysisType.CHARACTER_VALIDATION: [AIProvider.YANDEX_GPT],
                AnalysisType.CHARACTER_EXTRACTION: [AIProvider.YANDEX_GPT],
                AnalysisType.NLP_LAYER_PROCESSING: [AIProvider.YANDEX_GPT],
            },
            "full": {
                AnalysisType.PHYSICAL_PORTRAIT: [AIProvider.YANDEX_GPT],
                AnalysisType.SPEECH_CHARACTERISTICS: [AIProvider.YANDEX_GPT],
                AnalysisType.MOTIVATION_GOALS: [AIProvider.YANDEX_GPT],
                AnalysisType.BIOGRAPHY_BACKSTORY: [AIProvider.YANDEX_GPT],
                AnalysisType.SOCIAL_STATUS: [AIProvider.YANDEX_GPT],
                AnalysisType.EMOTIONAL_PROFILE: [AIProvider.YANDEX_GPT],
                AnalysisType.INTERNAL_CONFLICTS: [AIProvider.YANDEX_GPT],
                AnalysisType.CHARACTER_RELATIONSHIPS: [AIProvider.YANDEX_GPT],
                AnalysisType.SUBTEXT_ANALYSIS: [AIProvider.YANDEX_GPT],
                AnalysisType.TRAUMA_PTSD: [AIProvider.YANDEX_GPT, AIProvider.SPECIALIZED],
                AnalysisType.ARCHETYPES: [AIProvider.YANDEX_GPT, AIProvider.SPECIALIZED],
                AnalysisType.DEFENSE_MECHANISMS: [AIProvider.YANDEX_GPT],
                AnalysisType.PERSONALITY_TYPE: [AIProvider.GPT4, AIProvider.SPECIALIZED],
                AnalysisType.EMOTIONAL_INTELLIGENCE: [AIProvider.GPT4],
                AnalysisType.COGNITIVE_DISTORTIONS: [AIProvider.GPT4],
                AnalysisType.ATTACHMENT_STYLES: [AIProvider.GPT4],
                AnalysisType.CHARACTER_VALIDATION: [AIProvider.YANDEX_GPT],
                AnalysisType.CHARACTER_EXTRACTION: [AIProvider.YANDEX_GPT],
                AnalysisType.NLP_LAYER_PROCESSING: [AIProvider.YANDEX_GPT],
            }
        }
        
        return stage_rules.get(self.config.deployment_stage, stage_rules["mvp"])
    
    def _get_client(self, provider: AIProvider) -> Optional[AIClientInterface]:
        """Получение клиента для провайдера с кэшированием"""
        start_analysis_block(logger, f"Получение клиента для провайдера {provider.value}")
        
        if provider not in self.providers:
            try:
                self.providers[provider] = AIClientFactory.create_client(provider.value)
                self.provider_status[provider] = True
                log_success(logger, f"✅ Создан клиент для провайдера: {provider}")
            except Exception as e:
                log_error(logger, f"❌ Ошибка создания клиента для {provider}: {e}")
                self.provider_status[provider] = False
                end_analysis_block(logger, f"Получение клиента для провайдера {provider.value}")
                return None
        
        client_status = "доступен" if self.provider_status[provider] else "недоступен"
        log_info(logger, f"📊 Статус клиента: {client_status}")
        end_analysis_block(logger, f"Получение клиента для провайдера {provider.value}")
        return self.providers[provider] if self.provider_status[provider] else None
    
    async def _check_provider_availability(self, provider: AIProvider) -> bool:
        """Проверка доступности провайдера"""
        start_analysis_block(logger, f"Проверка доступности провайдера {provider.value}")
        
        if provider not in self.provider_status:
            log_info(logger, f"🔍 Выполняем первичную проверку провайдера {provider}")
            # Первичная проверка
            client = self._get_client(provider)
            if client is None:
                log_warning(logger, f"⚠️ Клиент для провайдера {provider} недоступен")
                end_analysis_block(logger, f"Проверка доступности провайдера {provider.value}")
                return False
            
            try:
                result = await client.test_connection()
                self.provider_status[provider] = result.get("success", False)
                if not self.provider_status[provider]:
                    log_warning(logger, f"⚠️ Провайдер {provider} недоступен: {result.get('error', 'Неизвестная ошибка')}")
            except Exception as e:
                log_error(logger, f"❌ Ошибка проверки доступности {provider}: {e}")
                self.provider_status[provider] = False
        
        status = "доступен" if self.provider_status[provider] else "недоступен"
        log_info(logger, f"📊 Статус провайдера {provider}: {status}")
        end_analysis_block(logger, f"Проверка доступности провайдера {provider.value}")
        return self.provider_status[provider]
    
    async def _select_optimal_provider(self, providers: List[AIProvider]) -> Optional[AIProvider]:
        """Выбор оптимального провайдера на основе приоритетов и доступности"""
        start_analysis_block(logger, "Выбор оптимального провайдера")
        log_info(logger, f"📋 Список провайдеров: {[p.value for p in providers]}")
        
        # Сортируем провайдеры по приоритету
        sorted_providers = sorted(providers, key=lambda p: self.config.provider_priorities.get(p.value, 999))
        log_info(logger, f"📊 Провайдеры по приоритету: {[p.value for p in sorted_providers]}")
        
        # Проверяем доступность провайдеров в порядке приоритета
        for provider in sorted_providers:
            log_info(logger, f"🔍 Проверяем доступность провайдера {provider.value}")
            if await self._check_provider_availability(provider):
                log_success(logger, f"✅ Выбран провайдер: {provider.value}")
                end_analysis_block(logger, "Выбор оптимального провайдера")
                return provider
        
        log_warning(logger, "⚠️ Не удалось выбрать доступного провайдера")
        end_analysis_block(logger, "Выбор оптимального провайдера")
        return None
    
    async def route_request(self, analysis_type: str, character_context: str, 
                          character_name: str, **kwargs) -> Dict[str, Any]:
        """
        Маршрутизация запроса к подходящей AI модели
        
        Args:
            analysis_type: Тип анализа
            character_context: Контекст персонажа
            character_name: Имя персонажа
            **kwargs: Дополнительные параметры
            
        Returns:
            Результат анализа от AI модели
        """
        try:
            # Преобразуем строковый тип анализа в enum
            try:
                analysis_type_enum = AnalysisType(analysis_type)
            except ValueError:
                log_warning(logger, f"Неизвестный тип анализа: {analysis_type}, используем физический портрет по умолчанию")
                analysis_type_enum = AnalysisType.PHYSICAL_PORTRAIT
            
            # Получаем список провайдеров для типа анализа
            providers = self.routing_rules.get(analysis_type_enum, [AIProvider.YANDEX_GPT])
            start_analysis_block(logger, f"Маршрутизация запроса {analysis_type} для персонажа {character_name}")
            log_info(logger, f"Провайдеры: {[p.value for p in providers]}")
            
            # Выбираем оптимального провайдера
            selected_provider = await self._select_optimal_provider(providers)
            
            if selected_provider is None:
                log_error(logger, "Все провайдеры недоступны")
                return {
                    "success": False,
                    "error": "Все AI провайдеры недоступны",
                    "character_name": character_name,
                    "analysis_type": analysis_type
                }
            
            logger.info(f"Выбран провайдер: {selected_provider.value}")
            
            # Получаем клиента и выполняем запрос
            client = self._get_client(selected_provider)
            if client is None:
                log_error(logger, f"Не удалось получить клиента для провайдера {selected_provider}")
                return {
                    "success": False,
                    "error": f"Не удалось получить клиента для провайдера {selected_provider}",
                    "character_name": character_name,
                    "analysis_type": analysis_type
                }
            
            # Выполняем анализ
            result = await client.analyze_character(character_name, character_context, analysis_type)
            
            # Добавляем информацию о провайдере в результат
            if result.get("success") and "data" in result:
                result["data"]["provider"] = selected_provider.value
            
            log_success(logger, f"Анализ завершен успешно для {character_name} с использованием {selected_provider.value}")
            end_analysis_block(logger, f"Маршрутизация запроса {analysis_type} для персонажа {character_name}")
            return result
            
        except Exception as e:
            log_error(logger, f"Ошибка при маршрутизации запроса для {character_name}: {e}")
            return {
                "success": False,
                "error": str(e),
                "character_name": character_name,
                "analysis_type": analysis_type
            }

# Глобальный экземпляр маршрутизатора
ai_router = AIRouter()

async def route_ai_request(analysis_type: str, character_context: str,
                          character_name: str, **kwargs) -> Dict[str, Any]:
    """
    Функция-обертка для маршрутизации AI запросов
    
    Args:
        analysis_type: Тип анализа
        character_context: Контекст персонажа
        character_name: Имя персонажа
        **kwargs: Дополнительные параметры
        
    Returns:
        Результат анализа от AI модели
    """
    start_analysis_block(logger, f"Маршрутизация AI запроса для персонажа {character_name}")
    log_info(logger, f"🎭 Персонаж: {character_name}, Тип анализа: {analysis_type}")
    log_info(logger, f"📄 Длина контекста: {len(character_context)} символов")
    
    result = await ai_router.route_request(analysis_type, character_context, character_name, **kwargs)
    
    if result.get("success"):
        log_success(logger, "✅ Маршрутизация AI запроса завершена успешно")
    else:
        log_error(logger, f"❌ Ошибка маршрутизации AI запроса: {result.get('error')}")
    
    end_analysis_block(logger, f"Маршрутизация AI запроса для персонажа {character_name}")
    return result
