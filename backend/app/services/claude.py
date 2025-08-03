"""
Интеграция с Claude API (Anthropic)
Для анализа персонажей художественных произведений
"""

import httpx
import json
import logging
import os
from typing import Dict, Any, Optional
from tenacity import retry, stop_after_attempt, wait_exponential
from dotenv import load_dotenv
import time
from datetime import datetime
import json

load_dotenv()
# from .llm_nlp.monitoring.log_formatter import save_llm_interaction  # DEPRECATED - убрано

def save_llm_interaction(session_id, request_data, response_data, metadata=None):
    """Заглушка для save_llm_interaction"""
    pass
logger = logging.getLogger(__name__)

class ClaudeClient:
    """Клиент для работы с Claude API (Anthropic)"""
    
    def __init__(self):
        self.api_key = os.getenv("CLAUDE_API_KEY")
        self.endpoint = os.getenv("CLAUDE_ENDPOINT", "https://api.anthropic.com/v1/messages")
        self.model = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-20241022")
        self.max_tokens = int(os.getenv("CLAUDE_MAX_TOKENS", "200000"))
        # Настройка SSL проверки (по умолчанию отключена для корпоративных сетей)
        self.verify_ssl = os.getenv("CLAUDE_VERIFY_SSL", "false").lower() == "true"
        
        if not self.api_key:
            logger.error("CLAUDE_API_KEY не установлен в переменных окружения")
            raise ValueError("Claude API ключ не найден")
        
        # Заголовки для запросов к Claude API
        self.headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def _make_request(self, payload: Dict[str, Any], analysis_type: str = "unknown", character_name: str = "unknown") -> Dict[str, Any]:
        """Выполнение запроса к API с повторными попытками"""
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
                
                return response_data
                
            except httpx.HTTPStatusError as e:
                logger.error(f"HTTP ошибка при запросе к Claude API: {e.response.status_code} - {e.response.text}")
                raise
            except httpx.RequestError as e:
                logger.error(f"Ошибка сети при запросе к Claude API: {e}")
                raise
            except Exception as e:
                logger.error(f"Неожиданная ошибка при запросе к Claude API: {e}")
                raise
    
    def _create_payload(self, prompt: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """Создание payload для запроса к Claude API"""
        messages = []
        
        # Добавляем пользовательский запрос
        messages.append({
            "role": "user",
            "content": prompt
        })
        
        payload = {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "messages": messages
        }
        
        # Добавляем системный промпт если он есть
        if system_prompt:
            payload["system"] = system_prompt
            
        return payload
    
    async def analyze_character(self, character_name: str, character_context: str, analysis_type: str) -> Dict[str, Any]:
        """Анализ персонажа с помощью Claude API"""
        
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
            payload = self._create_payload(prompt, system_prompt)
            response = await self._make_request(payload, analysis_type, character_name)
            
            # Извлекаем текст ответа
            if "content" in response and len(response["content"]) > 0:
                text_response = response["content"][0]["text"]
                
                # Пытаемся парсить JSON из ответа
                try:
                    # Ищем JSON в ответе
                    import re
                    json_match = re.search(r'\{.*\}', text_response, re.DOTALL)
                    if json_match:
                        json_str = json_match.group()
                        result = json.loads(json_str)
                        
                        # Добавляем метаданные
                        result["ai_service"] = "claude"
                        result["model"] = self.model
                        result["analysis_type"] = analysis_type
                        
                        return {
                            "success": True,
                            "data": result,
                            "raw_response": text_response
                        }
                    else:
                        logger.warning("JSON не найден в ответе Claude API")
                        return {
                            "success": False,
                            "error": "JSON не найден в ответе",
                            "raw_response": text_response
                        }
                        
                except json.JSONDecodeError as e:
                    logger.error(f"Ошибка парсинга JSON от Claude API: {e}")
                    return {
                        "success": False,
                        "error": f"Ошибка парсинга JSON: {e}",
                        "raw_response": text_response
                    }
            else:
                logger.error("Пустой ответ от Claude API")
                return {
                    "success": False,
                    "error": "Пустой ответ от API"
                }
                
        except Exception as e:
            logger.error(f"Ошибка при анализе персонажа {character_name}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def test_connection(self) -> Dict[str, Any]:
        """Тестирование подключения к API"""
        test_prompt = "Привет! Это тестовый запрос."
        
        try:
            payload = self._create_payload(test_prompt)
            response = await self._make_request(payload, "test_connection", "test")
            
            return {
                "success": True,
                "message": "Подключение к Claude API успешно",
                "response": response
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Ошибка подключения к Claude API"
            }

# Глобальный экземпляр клиента
claude_client = ClaudeClient()

async def analyze_character_with_claude(character_name: str, character_context: str, analysis_type: str) -> Dict[str, Any]:
    """Функция-обертка для анализа персонажа"""
    return await claude_client.analyze_character(character_name, character_context, analysis_type)

async def test_claude_connection() -> Dict[str, Any]:
    """Функция-обертка для тестирования подключения"""
    return await claude_client.test_connection()
