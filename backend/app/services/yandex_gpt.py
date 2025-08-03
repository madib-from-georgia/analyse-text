"""
Интеграция с Yandex GPT API
Для анализа персонажей художественных произведений
"""

import httpx
import json
import logging
import os
from typing import Dict, Any, Optional
from tenacity import retry, stop_after_attempt, wait_exponential
from dotenv import load_dotenv
from .ai_client_interface import AIClientInterface
import time
from datetime import datetime
import json

load_dotenv()
from .llm_nlp.monitoring.log_formatter import (
    start_analysis_block,
    end_analysis_block,
    log_step,
    log_error,
    log_warning,
    log_success,
    log_info,
    save_llm_interaction
)
logger = logging.getLogger(__name__)

class YandexGPTClient(AIClientInterface):
    """Клиент для работы с Yandex GPT API"""
    
    def __init__(self):
        self.api_key = os.getenv("YANDEX_GPT_API_KEY")
        self.endpoint = os.getenv("YANDEX_GPT_ENDPOINT", "https://llm.api.cloud.yandex.net/foundationModels/v1/completion")
        self.folder_id = os.getenv("YANDEX_FOLDER_ID", "b1gu0e7fr43brk2ujdud")
        self.model = os.getenv("YANDEX_GPT_MODEL", "yandexgpt-lite")
        self.max_tokens = int(os.getenv("YANDEX_GPT_MAX_TOKENS", "8000"))
        # Настройка SSL проверки (по умолчанию отключена для корпоративных сетей)
        self.verify_ssl = os.getenv("YANDEX_GPT_VERIFY_SSL", "false").lower() == "true"
        
        if not self.api_key:
            log_error(logger, "YANDEX_GPT_API_KEY не установлен в переменных окружения")
            raise ValueError("Yandex GPT API ключ не найден")
        
        self.headers = {
            "Authorization": f"Api-Key {self.api_key}",
            "Content-Type": "application/json"
        }
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def _make_request(self, payload: Dict[str, Any], analysis_type: str = "unknown", character_name: str = "unknown") -> Dict[str, Any]:
        """Выполнение запроса к API с повторными попытками"""
        start_analysis_block(logger, "HTTP запрос к Yandex GPT API")
        log_info(logger, f"📍 URL: {self.endpoint}")
        # Настраиваем проверку SSL сертификатов через переменную окружения
        async with httpx.AsyncClient(timeout=30.0, verify=self.verify_ssl) as client:
            try:
                response = await client.post(
                    self.endpoint,
                    headers=self.headers,
                    json=payload
                )
                response.raise_for_status()
                response_data = response.json()
                
                # Сохраняем промпт и ответ в файлы
                # Извлекаем промпт из payload
                prompt_text = ""
                if "messages" in payload and len(payload["messages"]) > 0:
                    # Объединяем все сообщения в один текст
                    prompt_parts = []
                    for msg in payload["messages"]:
                        if "text" in msg:
                            prompt_parts.append(msg["text"])
                        elif "content" in msg:
                            prompt_parts.append(msg["content"])
                    prompt_text = "\n\n".join(prompt_parts)
                
                save_llm_interaction(prompt_text, response_data, analysis_type, character_name)
                
                log_success(logger, "✅ HTTP запрос выполнен успешно")
                end_analysis_block(logger, "HTTP запрос к Yandex GPT API")
                return response_data
                
            except httpx.HTTPStatusError as e:
                log_error(logger, f"HTTP ошибка при запросе к Yandex GPT: {e.response.status_code} - {e.response.text}")
                raise
            except httpx.RequestError as e:
                log_error(logger, f"Ошибка сети при запросе к Yandex GPT: {e}")
                raise
            except Exception as e:
                log_error(logger, f"Неожиданная ошибка при запросе к Yandex GPT: {e}")
                raise
    
    def _create_payload(self, prompt: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """Создание payload для запроса"""
        messages = []
        
        if system_prompt:
            messages.append({
                "role": "system",
                "text": system_prompt
            })
        
        messages.append({
            "role": "user",
            "text": prompt
        })
        
        return {
            "modelUri": f"gpt://{self.folder_id}/{self.model}",
            "completionOptions": {
                "stream": False,
                "temperature": 0.3,
                "maxTokens": self.max_tokens
            },
            "messages": messages
        }
    
    async def analyze_character(self, character_name: str, character_context: str, analysis_type: str) -> Dict[str, Any]:
        """Анализ персонажа с помощью Yandex GPT"""
        
        system_prompts = {
            "physical_portrait": """Ты - эксперт по анализу литературных персонажей. 
            Проанализируй физический портрет персонажа на основе предоставленного текста.
            Верни результат в формате JSON со следующими полями:
            - height: рост (если указан)
            - build: телосложение
            - hair: волосы
            - eyes: глаза
            - age: возраст (если указан)
            - distinctive_features: особые приметы (массив)
            - clothing_style: стиль одежды
            - posture: осанка
            - gestures: жесты (массив)
            - confidence_score: уверенность в анализе (0-1)
            
            Если информация не найдена, используй null. Будь точным и основывайся только на тексте.""",
            
            "emotional_profile": """Ты - психолог, специализирующийся на анализе литературных персонажей.
            Проанализируй эмоциональный профиль персонажа на основе его речи и поведения.
            Верни результат в формате JSON со следующими полями:
            - dominant_emotions: доминирующие эмоции (массив)
            - emotional_range: эмоциональный диапазон
            - emotional_stability: эмоциональная стабильность
            - triggers: триггеры эмоций (массив)
            - coping_mechanisms: механизмы совладания (массив)
            - emotional_intelligence_level: уровень эмоционального интеллекта
            - confidence_score: уверенность в анализе (0-1)
            
            Основывайся на речевых паттернах и поведении персонажа.""",
            
            "speech_characteristics": """Ты - лингвист, анализирующий речевые характеристики литературных персонажей.
            Проанализируй особенности речи персонажа на основе его диалогов.
            Верни результат в формате JSON со следующими полями:
            - vocabulary_level: уровень словарного запаса
            - speech_patterns: речевые паттерны (массив)
            - favorite_expressions: любимые выражения (массив)
            - speech_tempo: темп речи
            - intonation_patterns: интонационные паттерны (массив)
            - dialect_accent: диалект/акцент (если есть)
            - formality_level: уровень формальности
            - confidence_score: уверенность в анализе (0-1)
            
            Анализируй только прямую речь персонажа."""
        }
        
        system_prompt = system_prompts.get(analysis_type, "Проанализируй персонажа и верни результат в формате JSON.")
        
        prompt = f"""
        Персонаж: {character_name}
        
        Контекст из произведения:
        {character_context}
        
        Проведи анализ согласно инструкциям и верни результат строго в формате JSON.
        """
        
        try:
            start_analysis_block(logger, f"Анализ персонажа {character_name} ({analysis_type})")
            payload = self._create_payload(prompt, system_prompt)
            response = await self._make_request(payload, analysis_type, character_name)
            
            # Извлекаем текст ответа
            if "result" in response and "alternatives" in response["result"]:
                alternatives = response["result"]["alternatives"]
                if alternatives and len(alternatives) > 0:
                    text_response = alternatives[0]["message"]["text"]
                    
                    # Пытаемся парсить JSON из ответа
                    try:
                        # Ищем JSON в ответе
                        import re
                        json_match = re.search(r'\{.*\}', text_response, re.DOTALL)
                        if json_match:
                            json_str = json_match.group()
                            result = json.loads(json_str)
                            
                            # Добавляем метаданные
                            result["ai_service"] = "yandex_gpt"
                            result["model"] = self.model
                            result["analysis_type"] = analysis_type
                            
                            log_success(logger, "✅ Анализ персонажа завершен успешно")
                            end_analysis_block(logger, f"Анализ персонажа {character_name} ({analysis_type})")
                            return {
                                "success": True,
                                "data": result,
                                "raw_response": text_response
                            }
                        else:
                            log_warning(logger, "JSON не найден в ответе Yandex GPT")
                            return {
                                "success": False,
                                "error": "JSON не найден в ответе",
                                "raw_response": text_response
                            }
                            
                    except json.JSONDecodeError as e:
                        log_error(logger, f"Ошибка парсинга JSON от Yandex GPT: {e}")
                        return {
                            "success": False,
                            "error": f"Ошибка парсинга JSON: {e}",
                            "raw_response": text_response
                        }
                else:
                    log_error(logger, "Пустой ответ от Yandex GPT")
                    return {
                        "success": False,
                        "error": "Пустой ответ от API"
                    }
            else:
                log_error(logger, f"Неожиданный формат ответа от Yandex GPT: {response}")
                return {
                    "success": False,
                    "error": "Неожиданный формат ответа",
                    "raw_response": str(response)
                }
                
        except Exception as e:
            log_error(logger, f"Ошибка при анализе персонажа {character_name}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def test_connection(self) -> Dict[str, Any]:
        """Тестирование подключения к API"""
        start_analysis_block(logger, "Тестирование подключения к Yandex GPT API")
        test_prompt = "Привет! Это тестовый запрос."
        log_info(logger, f"📍 Тестовый запрос: {test_prompt}")
        
        try:
            payload = self._create_payload(test_prompt)
            response = await self._make_request(payload, "test_connection", "test")
            
            log_success(logger, "✅ Подключение к Yandex GPT успешно")
            end_analysis_block(logger, "Тестирование подключения к Yandex GPT API")
            return {
                "success": True,
                "message": "Подключение к Yandex GPT успешно",
                "response": response
            }
            
        except Exception as e:
            log_error(logger, f"❌ Ошибка подключения к Yandex GPT: {e}")
            end_analysis_block(logger, "Тестирование подключения к Yandex GPT API")
            return {
                "success": False,
                "error": str(e),
                "message": "Ошибка подключения к Yandex GPT"
            }

# Глобальный экземпляр клиента
yandex_gpt_client = YandexGPTClient()

async def analyze_character_with_yandex(character_name: str, character_context: str, analysis_type: str) -> Dict[str, Any]:
    """Функция-обертка для анализа персонажа"""
    start_analysis_block(logger, f"Анализ персонажа {character_name} через Yandex GPT")
    log_info(logger, f"🎭 Персонаж: {character_name}, Тип анализа: {analysis_type}")
    log_info(logger, f"📄 Длина контекста: {len(character_context)} символов")
    
    result = await yandex_gpt_client.analyze_character(character_name, character_context, analysis_type)
    
    if result.get("success"):
        log_success(logger, "✅ Анализ персонажа через Yandex GPT завершен успешно")
    else:
        log_error(logger, f"❌ Ошибка анализа персонажа через Yandex GPT: {result.get('error')}")
    
    end_analysis_block(logger, f"Анализ персонажа {character_name} через Yandex GPT")
    return result

async def test_yandex_gpt_connection() -> Dict[str, Any]:
    """Функция-обертка для тестирования подключения"""
    start_analysis_block(logger, "Тестирование подключения к Yandex GPT через обертку")
    
    result = await yandex_gpt_client.test_connection()
    
    if result.get("success"):
        log_success(logger, "✅ Тестирование подключения к Yandex GPT завершено успешно")
    else:
        log_error(logger, f"❌ Ошибка тестирования подключения к Yandex GPT: {result.get('error')}")
    
    end_analysis_block(logger, "Тестирование подключения к Yandex GPT через обертку")
    return result
