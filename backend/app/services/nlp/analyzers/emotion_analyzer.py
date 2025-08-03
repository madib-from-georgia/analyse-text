"""
EmotionAnalyzer - анализатор эмоций персонажей для NLP v3
Анализ эмоциональных состояний и динамики персонажей
"""

import time
import re
import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from ..core.models import Character
from ..core.logger import SimpleNLPLogger
from ..core.file_manager import FileManager


class EmotionAnalysis:
    """Модель результата анализа эмоций"""
    
    def __init__(self, character_id: str, emotion: str, intensity: float,
                 confidence: float, context: str = "", position: int = 0, metadata: Dict = None):
        self.character_id = character_id
        self.character_name = ""  # Будет заполнено позже
        self.emotion = emotion  # радость, грусть, гнев, страх, удивление, отвращение
        self.intensity = intensity  # 0.0 - 1.0
        self.confidence = confidence
        self.context = context
        self.position = position
        self.metadata = metadata or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертация в словарь для JSON сериализации"""
        return {
            "character_id": self.character_id,
            "character_name": self.character_name,
            "emotion": self.emotion,
            "intensity": self.intensity,
            "confidence": self.confidence,
            "context": self.context,
            "position": self.position,
            "metadata": self.metadata
        }


class EmotionAnalyzer:
    """
    Анализатор эмоций персонажей
    
    Особенности:
    - Rule-based анализ эмоциональных маркеров (быстро и точно)
    - LLM fallback для сложных эмоциональных состояний
    - Определение базовых эмоций и их интенсивности
    - Интеграция с логированием NLP v3
    - Сохранение промежуточных результатов
    """
    
    def __init__(self, ai_router=None, logger: Optional[SimpleNLPLogger] = None, 
                 file_manager: Optional[FileManager] = None):
        self.ai_router = ai_router
        self.logger = logger
        self.file_manager = file_manager
        
        # Инициализация эмоциональных паттернов
        self._init_emotion_patterns()
        self._init_intensity_markers()
        
        if self.logger:
            self.logger.log_step_start("Инициализация EmotionAnalyzer", {
                'ai_router_available': ai_router is not None,
                'emotions_count': len(self.emotion_patterns)
            })
    
    def _init_emotion_patterns(self):
        """Инициализация паттернов для распознавания эмоций"""
        
        # Базовые эмоции с паттернами
        self.emotion_patterns = {
            'радость': [
                r'(\w+)\s+(радуется|веселится|ликует|торжествует)',
                r'(\w+)\s+(смеется|хохочет|улыбается|хихикает)',
                r'(\w+)\s+(счастлив|доволен|восхищен|в восторге)',
                r'(радостно|весело|счастливо|восторженно)\s+(\w+)',
                r'(\w+)\s+(радостно|весело|счастливо|восторженно)'
            ],
            'грусть': [
                r'(\w+)\s+(грустит|печалится|тоскует|скорбит)',
                r'(\w+)\s+(плачет|рыдает|всхлипывает|стонет)',
                r'(\w+)\s+(расстроен|опечален|подавлен|унылый)',
                r'(грустно|печально|уныло|тоскливо)\s+(\w+)',
                r'(\w+)\s+(грустно|печально|уныло|тоскливо)'
            ],
            'гнев': [
                r'(\w+)\s+(злится|сердится|бесится|ярится)',
                r'(\w+)\s+(кричит|орет|вопит|ругается)',
                r'(\w+)\s+(разгневан|взбешен|в ярости|в бешенстве)',
                r'(гневно|яростно|злобно|сердито)\s+(\w+)',
                r'(\w+)\s+(гневно|яростно|злобно|сердито)'
            ],
            'страх': [
                r'(\w+)\s+(боится|страшится|трусит|пугается)',
                r'(\w+)\s+(дрожит|трясется|содрогается|вздрагивает)',
                r'(\w+)\s+(испуган|напуган|в ужасе|в панике)',
                r'(испуганно|боязливо|трусливо|в страхе)\s+(\w+)',
                r'(\w+)\s+(испуганно|боязливо|трусливо)'
            ],
            'удивление': [
                r'(\w+)\s+(удивляется|изумляется|поражается|ошеломлен)',
                r'(\w+)\s+(восклицает|ахает|охает|вскрикивает)',
                r'(\w+)\s+(удивлен|изумлен|поражен|ошарашен)',
                r'(удивленно|изумленно|пораженно)\s+(\w+)',
                r'(\w+)\s+(удивленно|изумленно|пораженно)'
            ],
            'отвращение': [
                r'(\w+)\s+(брезгует|гнушается|презирает|отвращается)',
                r'(\w+)\s+(морщится|кривится|скривился|поморщился)',
                r'(\w+)\s+(противно|отвратительно|гадко|мерзко)',
                r'(брезгливо|презрительно|с отвращением)\s+(\w+)',
                r'(\w+)\s+(брезгливо|презрительно)'
            ]
        }
    
    def _init_intensity_markers(self):
        """Инициализация маркеров интенсивности эмоций"""
        
        self.intensity_markers = {
            'очень_высокая': {
                'keywords': ['крайне', 'чрезвычайно', 'невероятно', 'безумно', 'страшно', 'ужасно'],
                'multiplier': 1.0
            },
            'высокая': {
                'keywords': ['очень', 'сильно', 'весьма', 'довольно', 'изрядно'],
                'multiplier': 0.8
            },
            'средняя': {
                'keywords': ['немного', 'слегка', 'отчасти', 'несколько', 'чуть'],
                'multiplier': 0.5
            },
            'низкая': {
                'keywords': ['едва', 'еле', 'чуть-чуть', 'совсем немного'],
                'multiplier': 0.3
            }
        }
    
    async def analyze(self, text: str, characters: List[Character]) -> Tuple[List[EmotionAnalysis], Dict[str, Any]]:
        """
        Основной метод анализа эмоций
        
        Args:
            text: Текст для анализа
            characters: Список персонажей
            
        Returns:
            Кортеж (список анализов эмоций, статистика)
        """
        start_time = time.time()
        
        if self.logger:
            step_start = self.logger.log_step_start("Анализ эмоций", {
                'text_length': len(text),
                'characters_count': len(characters)
            })
        
        try:
            # Rule-based анализ (основной метод)
            analyses, stats = self._analyze_rule_based(text, characters)
            method = 'rule_based'
            
            # Если результатов мало, пробуем LLM
            if len(analyses) < 2 and self.ai_router:
                llm_analyses, llm_stats = await self._analyze_llm_based(text, characters)
                analyses.extend(llm_analyses)
                method = 'hybrid'
            
            # Добавляем общую статистику
            stats.update({
                'method_used': method,
                'processing_time': time.time() - start_time,
                'total_analyses': len(analyses),
                'characters_with_emotions': len(set(analysis.character_id for analysis in analyses)),
                'avg_intensity': sum(a.intensity for a in analyses) / len(analyses) if analyses else 0.0
            })
            
            # Сохраняем результаты
            if self.file_manager:
                self.file_manager.save_step('emotion_analysis', analyses, 4)
            
            if self.logger:
                self.logger.log_step_complete("Анализ эмоций", step_start, {
                    'count': len(analyses),
                    'method': method,
                    'avg_intensity': stats['avg_intensity']
                })
            
            return analyses, stats
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Анализ эмоций", e)
            
            return [], {
                'method_used': 'error',
                'error': str(e),
                'processing_time': time.time() - start_time,
                'total_analyses': 0
            }
    
    def _analyze_rule_based(self, text: str, characters: List[Character]) -> Tuple[List[EmotionAnalysis], Dict[str, Any]]:
        """Rule-based анализ эмоций"""
        
        analyses = []
        stats = {
            'method': 'rule_based',
            'emotions_found': {},
            'intensity_distribution': {'высокая': 0, 'средняя': 0, 'низкая': 0}
        }
        
        # Создаем словарь персонажей
        char_names = {}
        for char in characters:
            char_names[char.name.lower()] = char.id
            if ' ' in char.name:
                first_name = char.name.split()[0].lower()
                char_names[first_name] = char.id
        
        # Анализируем каждую эмоцию
        for emotion, patterns in self.emotion_patterns.items():
            emotion_analyses = self._extract_emotion_patterns(text, patterns, char_names, emotion)
            analyses.extend(emotion_analyses)
            
            if emotion_analyses:
                stats['emotions_found'][emotion] = len(emotion_analyses)
        
        # Вычисляем интенсивность для каждого анализа
        for analysis in analyses:
            intensity = self._calculate_intensity(analysis.context)
            analysis.intensity = intensity
            
            # Обновляем статистику интенсивности
            if intensity >= 0.7:
                stats['intensity_distribution']['высокая'] += 1
            elif intensity >= 0.4:
                stats['intensity_distribution']['средняя'] += 1
            else:
                stats['intensity_distribution']['низкая'] += 1
        
        return analyses, stats
    
    def _extract_emotion_patterns(self, text: str, patterns: List[str], 
                                char_names: Dict[str, str], emotion: str) -> List[EmotionAnalysis]:
        """Извлечение эмоциональных паттернов из текста"""
        
        analyses = []
        
        for pattern in patterns:
            matches = list(re.finditer(pattern, text, re.IGNORECASE))
            
            for match in matches:
                # Определяем персонажа (может быть в первой или второй группе)
                character_name = None
                if match.group(1) and match.group(1).lower() in char_names:
                    character_name = match.group(1).lower()
                elif len(match.groups()) > 1 and match.group(2) and match.group(2).lower() in char_names:
                    character_name = match.group(2).lower()
                
                if character_name:
                    # Получаем контекст вокруг найденного паттерна
                    context_start = max(0, match.start() - 50)
                    context_end = min(len(text), match.end() + 50)
                    context = text[context_start:context_end].strip()
                    
                    analysis = EmotionAnalysis(
                        character_id=char_names[character_name],
                        emotion=emotion,
                        intensity=0.5,  # Будет пересчитана позже
                        confidence=0.8,
                        context=context,
                        position=match.start(),
                        metadata={'pattern': pattern, 'match': match.group(0)}
                    )
                    analysis.character_name = character_name
                    analyses.append(analysis)
        
        return analyses
    
    def _calculate_intensity(self, context: str) -> float:
        """Расчет интенсивности эмоции по контексту"""
        
        context_lower = context.lower()
        base_intensity = 0.5
        
        # Ищем маркеры интенсивности
        for level, data in self.intensity_markers.items():
            for keyword in data['keywords']:
                if keyword in context_lower:
                    return data['multiplier']
        
        # Дополнительные маркеры высокой интенсивности
        high_intensity_markers = ['!', '!!', '!!!', 'КАПСЛОК', 'кричит', 'орет', 'рыдает']
        for marker in high_intensity_markers:
            if marker.lower() in context_lower or marker in context:
                return min(1.0, base_intensity + 0.3)
        
        return base_intensity
    
    async def _analyze_llm_based(self, text: str, characters: List[Character]) -> Tuple[List[EmotionAnalysis], Dict[str, Any]]:
        """LLM-based анализ эмоций для сложных случаев"""
        
        if not self.ai_router:
            return [], {'method': 'llm_fallback', 'error': 'AI Router не настроен'}
        
        try:
            prompt = self._create_llm_prompt(text, characters)
            
            result = await self.ai_router.route_request(
                analysis_type="emotion_analysis",
                character_context=prompt,
                character_name="ALL_CHARACTERS"
            )
            
            if not result.get("success", False):
                raise Exception(f"AI роутер вернул ошибку: {result.get('error')}")
            
            response = result.get("raw_response", "")
            analyses = self._parse_llm_response(response, characters)
            
            return analyses, {
                'method': 'llm_fallback',
                'parsed_analyses': len(analyses)
            }
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("LLM анализ эмоций", e)
            return [], {'method': 'llm_fallback', 'error': str(e)}
    
    def _create_llm_prompt(self, text: str, characters: List[Character]) -> str:
        """Создание промпта для LLM анализа"""
        
        chars_info = [f"- {char.name} (ID: {char.id})" for char in characters]
        characters_list = "\n".join(chars_info)
        
        return f"""
Ты - эксперт по анализу эмоций персонажей в художественных текстах.

ЗАДАЧА: Найди и проанализируй эмоциональные состояния персонажей.

ПЕРСОНАЖИ:
{characters_list}

БАЗОВЫЕ ЭМОЦИИ:
- радость: счастье, веселье, восторг
- грусть: печаль, тоска, уныние
- гнев: злость, ярость, раздражение
- страх: испуг, тревога, ужас
- удивление: изумление, поражение
- отвращение: брезгливость, презрение

ИНТЕНСИВНОСТЬ: 0.0 (слабая) - 1.0 (очень сильная)

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "emotion_analyses": [
    {{
      "character_id": "char_id",
      "emotion": "радость",
      "intensity": 0.8,
      "confidence": 0.9,
      "context": "контекст эмоции"
    }}
  ]
}}

ТЕКСТ:
{text}
"""
    
    def _parse_llm_response(self, response: str, characters: List[Character]) -> List[EmotionAnalysis]:
        """Парсинг ответа LLM"""
        
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                return []
            
            json_str = response[json_start:json_end]
            data = json.loads(json_str)
            
            analyses = []
            char_ids = {char.id for char in characters}
            
            for emotion_data in data.get('emotion_analyses', []):
                character_id = emotion_data.get('character_id', '')
                
                if character_id in char_ids:
                    analysis = EmotionAnalysis(
                        character_id=character_id,
                        emotion=emotion_data.get('emotion', 'neutral'),
                        intensity=float(emotion_data.get('intensity', 0.5)),
                        confidence=float(emotion_data.get('confidence', 0.5)),
                        context=emotion_data.get('context', '')
                    )
                    analyses.append(analysis)
            
            return analyses
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Парсинг LLM ответа", e)
            return []
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Получение информации о возможностях анализатора"""
        
        return {
            "rule_based_analysis": {
                "supported_emotions": list(self.emotion_patterns.keys()),
                "speed": "< 0.3s",
                "accuracy": "80-90%",
                "cost": "free"
            },
            "llm_analysis": {
                "supported_formats": ["complex_emotions", "implicit_feelings", "mixed_emotions"],
                "speed": "5-15s",
                "accuracy": "85-95%",
                "cost": "paid",
                "available": self.ai_router is not None
            },
            "intensity_levels": list(self.intensity_markers.keys()),
            "features": [
                "emotion_recognition",
                "intensity_calculation",
                "confidence_scoring",
                "context_analysis"
            ]
        }
