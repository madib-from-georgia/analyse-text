"""
BehaviorAnalyzer - анализатор поведения персонажей для NLP v3
Анализ поведенческих паттернов и действий персонажей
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

# KeyBERT для извлечения ключевых слов поведения
try:
    from keybert import KeyBERT
    from sentence_transformers import SentenceTransformer
    KEYBERT_AVAILABLE = True
except ImportError as e:
    KEYBERT_AVAILABLE = False

# Natasha для морфологического анализа русского языка
try:
    from natasha import (
        Segmenter,
        MorphVocab,
        NewsEmbedding,
        NewsMorphTagger,
        NewsSyntaxParser,
        NewsNERTagger,
        PER,
        NamesExtractor,
        Doc
    )
    NATASHA_AVAILABLE = True
except ImportError as e:
    NATASHA_AVAILABLE = False


class BehaviorAnalysis:
    """Модель результата анализа поведения"""
    
    def __init__(self, character_id: str, behavior_type: str, action: str,
                 confidence: float, context: str = "", position: int = 0, metadata: Dict = None):
        self.character_id = character_id
        self.character_name = ""  # Будет заполнено позже
        self.behavior_type = behavior_type  # aggressive, passive, dominant, etc.
        self.action = action  # конкретное действие
        self.confidence = confidence
        self.context = context
        self.position = position
        self.metadata = metadata or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертация в словарь для JSON сериализации"""
        return {
            "character_id": self.character_id,
            "character_name": self.character_name,
            "behavior_type": self.behavior_type,
            "action": self.action,
            "confidence": self.confidence,
            "context": self.context,
            "position": self.position,
            "metadata": self.metadata
        }


class BehaviorAnalyzer:
    """
    Анализатор поведения персонажей
    
    Особенности:
    - Rule-based анализ поведенческих паттернов (быстро и точно)
    - LLM fallback для сложных случаев
    - Классификация типов поведения
    - Интеграция с логированием NLP v3
    - Сохранение промежуточных результатов
    """
    
    def __init__(self, ai_router=None, logger: Optional[SimpleNLPLogger] = None,
                 file_manager: Optional[FileManager] = None):
        self.ai_router = ai_router
        self.logger = logger
        self.file_manager = file_manager
        
        # Инициализация KeyBERT для извлечения ключевых слов поведения
        self.keybert_model = None
        
        if KEYBERT_AVAILABLE:
            try:
                # Пробуем модели в порядке приоритета (согласно MODELS_LOCATION_REPORT.md)
                models_to_try = [
                    # Русскоязычные модели (работающие)
                    'cointegrated/rubert-tiny2',                                    # ✅ 115 MB - Легкая русская модель
                    'sismetanin/rubert-toxic-pikabu-2ch',                          # ✅ 680 MB - Специализированная для токсичности
                    
                    # Многоязычные модели (загруженные и работающие)
                    'sentence-transformers/distiluse-base-multilingual-cased',      # ✅ 518 MB - Многоязычные эмбеддинги
                    'sentence-transformers/all-MiniLM-L6-v2',                       # ✅ 87 MB - Компактные эмбеддинги
                    'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2', # ✅ 458 MB - Текущая рабочая модель
                    
                    # Дополнительные модели для fallback
                    'sentence-transformers/paraphrase-multilingual-mpnet-base-v2',  # Лучшая многоязычная (если доступна)
                    'sentence-transformers/all-MiniLM-L12-v2',                      # Общая модель
                ]
                
                self.keybert_model = None
                self.current_model_name = None
                
                for model_name in models_to_try:
                    try:
                        if self.logger:
                            self.logger.log_step_start(f"Попытка загрузки модели {model_name}", {})
                        
                        sentence_model = SentenceTransformer(model_name)
                        self.keybert_model = KeyBERT(model=sentence_model)
                        self.current_model_name = model_name
                        
                        if self.logger:
                            self.logger.log_step_complete(f"Модель {model_name} успешно загружена", {}, {})
                        break
                        
                    except Exception as model_error:
                        if self.logger:
                            self.logger.log_error(f"Не удалось загрузить модель {model_name}", model_error)
                        continue
                
                if not self.keybert_model:
                    raise Exception("Не удалось загрузить ни одну из моделей")
                    
            except Exception as e:
                if self.logger:
                    self.logger.log_error("Инициализация KeyBERT", e)
        
        # Инициализация Natasha для морфологического анализа
        self.natasha_components = None
        
        if NATASHA_AVAILABLE:
            try:
                self.natasha_components = {
                    'segmenter': Segmenter(),
                    'morph_vocab': MorphVocab(),
                    'emb': NewsEmbedding(),
                    'morph_tagger': NewsMorphTagger(NewsEmbedding()),
                    'syntax_parser': NewsSyntaxParser(NewsEmbedding()),
                    'ner_tagger': NewsNERTagger(NewsEmbedding()),
                    'names_extractor': NamesExtractor(MorphVocab())
                }
            except Exception as e:
                if self.logger:
                    self.logger.log_error("Инициализация Natasha", e)
        
        # Инициализация паттернов поведения
        self._init_behavior_patterns()
        self._init_behavior_classifiers()
        
        if self.logger:
            self.logger.log_step_start("Инициализация BehaviorAnalyzer", {
                'ai_router_available': ai_router is not None,
                'keybert_available': self.keybert_model is not None,
                'natasha_available': self.natasha_components is not None,
                'patterns_count': len(self.physical_actions) + len(self.emotional_behaviors)
            })
    
    def _init_behavior_patterns(self):
        """Инициализация паттернов для распознавания поведения"""
        
        # Физические действия
        self.physical_actions = [
            r'(\w+)\s+(идет|бежит|садится|встает|поднимается|ложится)',
            r'(\w+)\s+(берет|кладет|бросает|держит|ставит|открывает|закрывает)',
            r'(\w+)\s+(бьет|толкает|хватает|тянет|дергает|трясет)',
            r'(\w+)\s+(обнимает|целует|гладит|касается|прижимает)',
            r'(\w+)\s+(поворачивается|наклоняется|кивает|качает|машет)',
            
            # Движения
            r'(\w+(?:\s+\w+)?)\s*(?:медленно|быстро|резко|тихо|громко)?\s*(идет|идёт|шел|шла|идут|пошел|пошла|побежал|побежала|бежит|бегут)',
            r'(\w+(?:\s+\w+)?)\s*(?:аккуратно|резко|медленно)?\s*(садится|села|сел|встает|встаёт|встал|встала|поднимается|ложится|лег|легла)',
            
            # Взаимодействие с объектами
            r'(\w+(?:\s+\w+)?)\s*(?:осторожно|быстро|грубо)?\s*(берет|берёт|взял|взяла|кладет|кладёт|положил|положила|бросает|бросил|бросила)',
            r'(\w+(?:\s+\w+)?)\s*(?:крепко|слабо|нежно)?\s*(держит|держал|держала|схватил|схватила|хватает)',
            
            # Физический контакт
            r'(\w+(?:\s+\w+)?)\s*(?:нежно|грубо|сильно)?\s*(обнимает|обнял|обняла|целует|поцеловал|поцеловала|гладит|погладил|погладила)',
            r'(\w+(?:\s+\w+)?)\s*(?:сильно|слабо|резко)?\s*(бьет|бьёт|ударил|ударила|толкает|толкнул|толкнула)',
            
            # Жесты и мимика
            r'(\w+(?:\s+\w+)?)\s*(?:медленно|быстро|утвердительно|отрицательно)?\s*(кивает|кивнул|кивнула|качает|покачал|покачала|машет|помахал|помахала)',
            r'(\w+(?:\s+\w+)?)\s*(?:резко|медленно|грациозно)?\s*(поворачивается|повернулся|повернулась|наклоняется|наклонился|наклонилась)'        
        ]
        
        # Эмоциональные проявления
        self.emotional_behaviors = [
            r'(\w+)\s+(плачет|рыдает|всхлипывает|стонет)',
            r'(\w+)\s+(смеется|хохочет|улыбается|ухмыляется)',
            r'(\w+)\s+(кричит|орет|вопит|визжит)',
            r'(\w+)\s+(злится|сердится|бесится|ярится)',
            r'(\w+)\s+(дрожит|трясется|содрогается|вздрагивает)',
            r'(\w+)\s+(краснеет|бледнеет|потеет|дышит)',

            # Плач и грусть
            r'(\w+(?:\s+\w+)?)\s*(?:горько|тихо|навзрыд|безудержно)?\s*(плачет|плакал|плакала|рыдает|рыдал|рыдала|всхлипывает|всхлипнул|всхлипнула)',
            
            # Смех и радость
            r'(\w+(?:\s+\w+)?)\s*(?:громко|тихо|весело|злобно|истерично)?\s*(смеется|смеётся|смеялся|смеялась|хохочет|хохотал|хохотала|улыбается|улыбнулся|улыбнулась)',
            
            # Крик и злость
            r'(\w+(?:\s+\w+)?)\s*(?:громко|тихо|яростно|отчаянно)?\s*(кричит|кричал|кричала|орет|орёт|орал|орала|вопит|вопил|вопила)',
            
            # Физические проявления эмоций
            r'(\w+(?:\s+\w+)?)\s*(?:сильно|слегка|заметно)?\s*(дрожит|дрожал|дрожала|трясется|трясётся|трясся|тряслась|вздрагивает|вздрогнул|вздрогнула)',
            r'(\w+(?:\s+\w+)?)\s*(?:сильно|слегка|заметно)?\s*(краснеет|покраснел|покраснела|бледнеет|побледнел|побледнела|потеет|вспотел|вспотела)'            
        ]
        
        # Социальные взаимодействия
        self.social_behaviors = [
            r'(\w+)\s+(командует|приказывает|требует|настаивает)',
            r'(\w+)\s+(просит|умоляет|молит|упрашивает)',
            r'(\w+)\s+(угрожает|пугает|запугивает|шантажирует)',
            r'(\w+)\s+(защищает|оберегает|прикрывает|заступается)',
            r'(\w+)\s+(избегает|прячется|убегает|скрывается)',
            r'(\w+)\s+(подчиняется|слушается|покоряется|соглашается)',
            
            # Доминирование
            r'(\w+(?:\s+\w+)?)\s*(?:строго|резко|властно|мягко)?\s*(командует|скомандовал|скомандовала|приказывает|приказал|приказала|требует|потребовал|потребовала)',
            
            # Подчинение
            r'(\w+(?:\s+\w+)?)\s*(?:покорно|униженно|тихо|отчаянно)?\s*(просит|попросил|попросила|умоляет|умолял|умоляла|молит|молил|молила)',
            
            # Защита и помощь
            r'(\w+(?:\s+\w+)?)\s*(?:отчаянно|храбро|решительно)?\s*(защищает|защитил|защитила|оберегает|оберег|оберегла|заступается|заступился|заступилась)',
            
            # Избегание
            r'(\w+(?:\s+\w+)?)\s*(?:быстро|тихо|осторожно)?\s*(избегает|избежал|избежала|прячется|спрятался|спряталась|убегает|убежал|убежала)'            
        ]
    
    def _init_behavior_classifiers(self):
        """Инициализация классификаторов поведения"""
        
        # Классификация по типам поведения
        self.behavior_categories = {
            'aggressive': [ 'бьет', 'бьёт', 'ударил', 'ударила', 'толкает', 'толкнул', 'толкнула', 'хватает', 'схватил', 'схватила', 'кричит', 'кричал', 'кричала', 'орет', 'орёт', 'орал', 'орала', 'злится', 'разозлился', 'разозлилась', 'угрожает', 'пригрозил', 'пригрозила', 'нападает', 'напал', 'напала' ],
            'passive': ['скрывается', 'молчит', 'молчал', 'молчала', 'избегает', 'избежал', 'избежала', 'прячется', 'спрятался', 'спряталась', 'убегает', 'убежал', 'убежала', 'отворачивается', 'отвернулся', 'отвернулась', 'отступает', 'отступил', 'отступила'],
            'dominant': ['командует', 'скомандовал', 'скомандовала', 'приказывает', 'приказал', 'приказала', 'требует', 'потребовал', 'потребовала', 'настаивает', 'настоял', 'настояла', 'контролирует', 'проконтролировал', 'проконтролировала'],
            'submissive': ['упрашивает', 'просит', 'попросил', 'попросила', 'умоляет', 'умолял', 'умоляла', 'молит', 'молил', 'молила', 'подчиняется', 'подчинился', 'подчинилась', 'слушается', 'послушался', 'послушалась'],
            'protective': ['защищает', 'защитил', 'защитила', 'оберегает', 'оберег', 'оберегла', 'прикрывает', 'прикрыл', 'прикрыла', 'заступается', 'заступился', 'заступилась', 'обнимает', 'обнял', 'обняла', 'прижимает', 'прижал', 'прижала'],
            'emotional': ['плачет', 'плакал', 'плакала', 'рыдает', 'рыдал', 'рыдала', 'смеется', 'смеётся', 'смеялся', 'смеялась', 'дрожит', 'дрожал', 'дрожала', 'краснеет', 'покраснел', 'покраснела', 'бледнеет', 'побледнел', 'побледнела']
        }
    
    async def analyze(self, text: str, characters: List[Character]) -> Tuple[List[BehaviorAnalysis], Dict[str, Any]]:
        """
        Основной метод анализа поведения
        
        Args:
            text: Текст для анализа
            characters: Список персонажей
            
        Returns:
            Кортеж (список анализов поведения, статистика)
        """
        start_time = time.time()
        
        if self.logger:
            step_start = self.logger.log_step_start("Анализ поведения", {
                'text_length': len(text),
                'characters_count': len(characters)
            })
        
        try:
            # Rule-based анализ (основной метод)
            analyses, stats = self._analyze_rule_based(text, characters)
            method = 'rule_based'
            
            # KeyBERT анализ для извлечения ключевых слов поведения
            if self.keybert_model:
                keybert_analyses, keybert_stats = self._analyze_keybert_based(text, characters)
                analyses.extend(keybert_analyses)
                stats.update(keybert_stats)
                method = 'rule_based_keybert' if method == 'rule_based' else 'hybrid_keybert'
            
            # Natasha анализ для морфологического анализа
            if self.natasha_components:
                natasha_analyses, natasha_stats = self._analyze_natasha_based(text, characters)
                analyses.extend(natasha_analyses)
                stats.update(natasha_stats)
                method = method + '_natasha' if 'natasha' not in method else method
            
            # Если результатов мало, пробуем LLM
            if len(analyses) < 3 and self.ai_router:
                llm_analyses, llm_stats = await self._analyze_llm_based(text, characters)
                analyses.extend(llm_analyses)
                method = 'hybrid'
            
            # Добавляем общую статистику
            stats.update({
                'method_used': method,
                'processing_time': time.time() - start_time,
                'total_analyses': len(analyses),
                'characters_with_behavior': len(set(analysis.character_id for analysis in analyses))
            })
            
            # Сохраняем результаты
            if self.file_manager:
                self.file_manager.save_step('behavior_analysis', analyses, 3)
            
            if self.logger:
                self.logger.log_step_complete("Анализ поведения", step_start, {
                    'count': len(analyses),
                    'method': method
                })
            
            return analyses, stats
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Анализ поведения", e)
            
            return [], {
                'method_used': 'error',
                'error': str(e),
                'processing_time': time.time() - start_time,
                'total_analyses': 0
            }
    
    def _analyze_rule_based(self, text: str, characters: List[Character]) -> Tuple[List[BehaviorAnalysis], Dict[str, Any]]:
        """Rule-based анализ поведения"""
        
        analyses = []
        stats = {
            'method': 'rule_based',
            'physical_actions_found': 0,
            'emotional_behaviors_found': 0,
            'social_behaviors_found': 0,
            'behavior_classifications': {}
        }
        
        # Создаем словарь персонажей
        char_names = {}
        for char in characters:
            char_names[char.name.lower()] = char.id
            if ' ' in char.name:
                first_name = char.name.split()[0].lower()
                char_names[first_name] = char.id
        
        # Анализируем все типы поведения
        all_patterns = [
            (self.physical_actions, 'physical', 'physical_actions_found'),
            (self.emotional_behaviors, 'emotional', 'emotional_behaviors_found'),
            (self.social_behaviors, 'social', 'social_behaviors_found')
        ]
        
        for patterns, category, stats_key in all_patterns:
            category_analyses = self._extract_behavior_patterns(text, patterns, char_names, category)
            analyses.extend(category_analyses)
            stats[stats_key] = len(category_analyses)
        
        # Классифицируем поведение (только если еще не классифицировано контекстно)
        for analysis in analyses:
            # Если поведение уже переклассифицировано на основе контекста, не меняем его
            if not analysis.metadata.get('reclassified', False):
                behavior_type = self._classify_behavior(analysis.action)
                analysis.behavior_type = behavior_type
            
            # Обновляем статистику
            current_type = analysis.behavior_type
            if current_type not in stats['behavior_classifications']:
                stats['behavior_classifications'][current_type] = 0
            stats['behavior_classifications'][current_type] += 1
        
        return analyses, stats
    
    def _extract_behavior_patterns(self, text: str, patterns: List[str],
                                 char_names: Dict[str, str], category: str) -> List[BehaviorAnalysis]:
        """Извлечение поведенческих паттернов из текста"""
        
        analyses = []
        
        for pattern in patterns:
            matches = list(re.finditer(pattern, text, re.IGNORECASE))
            
            for match in matches:
                character_name = match.group(1).lower()
                action = match.group(2).lower()
                
                if character_name in char_names:
                    # Получаем расширенный контекст для проверки
                    extended_context = self._get_extended_context(text, match.start(), match.end())
                    
                    # Проверяем, не является ли это музыкальным или другим неагрессивным действием
                    if self._is_musical_or_positive_context(action, extended_context):
                        # Переклассифицируем как нейтральное или позитивное поведение
                        actual_category = self._reclassify_positive_action(action, extended_context)
                        actual_behavior_type = self._classify_behavior_with_context(action, extended_context)
                        reclassified = True
                    else:
                        actual_category = category
                        actual_behavior_type = category
                        reclassified = False
                    
                    analysis = BehaviorAnalysis(
                        character_id=char_names[character_name],
                        behavior_type=actual_behavior_type,
                        action=action,
                        confidence=0.85,
                        context=extended_context,
                        position=match.start(),
                        metadata={
                            'pattern': pattern,
                            'category': actual_category,
                            'original_category': category,
                            'reclassified': reclassified,
                            'context_check': True,
                            'musical_context': self._is_musical_or_positive_context(action, extended_context)
                        }
                    )
                    analysis.character_name = character_name
                    analyses.append(analysis)
        
        return analyses
    
    def _analyze_keybert_based(self, text: str, characters: List[Character]) -> Tuple[List[BehaviorAnalysis], Dict[str, Any]]:
        """KeyBERT анализ для извлечения ключевых слов поведения"""
        
        analyses = []
        stats = {
            'method': 'keybert',
            'behavior_keywords_found': 0,
            'keybert_confidence_avg': 0.0
        }
        
        if not self.keybert_model:
            return analyses, stats
        
        try:
            # Создаем seed keywords для направленного поиска поведенческих терминов
            seed_keywords = [
                'действие', 'поведение', 'движение', 'жест', 'реакция',
                'агрессия', 'злость', 'гнев', 'ярость', 'нападение',
                'защита', 'охрана', 'забота', 'опека', 'поддержка',
                'эмоция', 'чувство', 'переживание', 'волнение',
                'доминирование', 'власть', 'контроль', 'командование',
                'подчинение', 'покорность', 'послушание',
                'пассивность', 'молчание', 'избегание', 'уход'
            ]
            
            # Извлекаем ключевые слова с использованием seed keywords
            behavior_keywords = self.keybert_model.extract_keywords(
                text,
                keyphrase_ngram_range=(1, 3),
                stop_words=None,
                nr_candidates=50,
                use_mmr=True,
                diversity=0.2,  # Еще больше фокусируемся на релевантности
                seed_keywords=seed_keywords  # Направляем поиск на поведенческие термины
            )
            
            # Дополнительно извлекаем ключевые слова без seed для полноты
            additional_keywords = self.keybert_model.extract_keywords(
                text,
                keyphrase_ngram_range=(1, 2),
                stop_words=None,
                nr_candidates=30,
                use_mmr=True,
                diversity=0.4
            )
            
            # Объединяем результаты
            all_keywords = list(behavior_keywords) + list(additional_keywords)
            # Удаляем дубликаты, сохраняя лучшие confidence scores
            unique_keywords = {}
            for keyword, confidence in all_keywords:
                if keyword not in unique_keywords or confidence > unique_keywords[keyword]:
                    unique_keywords[keyword] = confidence
            
            behavior_keywords = list(unique_keywords.items())
            
            # Фильтруем ключевые слова, связанные с поведением
            behavior_related_keywords = []
            
            # Расширенный список поведенческих терминов
            behavior_terms = [
                # Основные термины поведения и их синонимы
                'действие', 'деяние', 'акт', 'активность', 'операция', 'манипуляция', 'процедура',
                'поведение', 'поступок', 'повадка', 'манера', 'образ', 'стиль', 'характер', 'нрав',
                'поступок', 'деяние', 'акция', 'шаг', 'ход', 'выходка', 'затея', 'начинание',
                'реакция', 'отклик', 'отзыв', 'ответ', 'отражение', 'рефлекс', 'резонанс',
                'движение', 'перемещение', 'ход', 'шаг', 'передвижение', 'локомоция', 'моция',
                
                # Жесты и их синонимы
                'жест', 'жестикуляция', 'сигнал', 'знак', 'телодвижение', 'пас', 'движок',
                'мимика', 'выражение', 'гримаса', 'физиономия', 'лицо', 'личико', 'мина',
                'взгляд', 'взор', 'глаза', 'очи', 'зрение', 'воззрение', 'созерцание', 'обзор',
                'голос', 'речь', 'говор', 'тон', 'звук', 'произношение', 'дикция', 'артикуляция',
                'тон', 'интонация', 'звучание', 'акцент', 'модуляция', 'темп', 'ритм', 'мелодика',
                'манера', 'стиль', 'способ', 'метод', 'подход', 'прием', 'техника', 'мода',
                
                # Дополнительные поведенческие характеристики
                'поза', 'позиция', 'положение', 'стойка', 'осанка', 'выправка', 'статность',
                'походка', 'шаг', 'поступь', 'ход', 'аллюр', 'темп', 'ритм', 'такт',
                'ухватка', 'хватка', 'прием', 'захват', 'касание', 'прикосновение', 'контакт',
                'повторение', 'привычка', 'обычай', 'традиция', 'ритуал', 'церемония', 'обряд',
                
                # Эмоциональные состояния и их проявления
                'эмоция', 'чувство', 'переживание', 'настроение', 'состояние', 'душа', 'сердце',
                'агрессия', 'злость', 'гнев', 'ярость', 'бешенство', 'остервенение', 'неистовство',
                'пассивность', 'безразличие', 'апатия', 'вялость', 'инертность', 'флегматичность',
                'доминирование', 'превосходство', 'господство', 'власть', 'контроль', 'управление',
                'подчинение', 'покорность', 'послушание', 'смирение', 'повиновение', 'уступчивость',
                'защита', 'охрана', 'оборона', 'прикрытие', 'щит', 'барьер', 'заслон',
                'грусть', 'печаль', 'тоска', 'уныние', 'меланхолия', 'скорбь', 'горе',
                'радость', 'веселье', 'ликование', 'восторг', 'эйфория', 'блаженство', 'счастье',
                'страх', 'боязнь', 'опасение', 'тревога', 'паника', 'ужас', 'трепет',
                'удивление', 'изумление', 'поражение', 'ошеломление', 'недоумение', 'растерянность',
                'отвращение', 'омерзение', 'брезгливость', 'неприязнь', 'антипатия', 'отторжение',
                
                # Физические действия - базовые глаголы
                'идет', 'идёт', 'шел', 'шла', 'ходит', 'прогуливается', 'шагает', 'топает',
                'бежит', 'мчится', 'несется', 'несётся', 'спешит', 'торопится', 'летит', 'стремится',
                'садится', 'усаживается', 'располагается', 'размещается', 'пристраивается',
                'встает', 'встаёт', 'поднимается', 'вскакивает', 'выпрямляется', 'возвышается',
                'ложится', 'укладывается', 'простирается', 'располагается', 'валится', 'падает',
                'берет', 'берёт', 'хватает', 'захватывает', 'подхватывает', 'цепляет', 'ловит',
                'кладет', 'кладёт', 'помещает', 'устанавливает', 'располагает', 'размещает',
                'бросает', 'швыряет', 'метает', 'кидает', 'отбрасывает', 'отшвыривает',
                'держит', 'удерживает', 'сжимает', 'стискивает', 'обхватывает', 'охватывает',
                'открывает', 'раскрывает', 'распахивает', 'отворяет', 'вскрывает', 'обнажает',
                'закрывает', 'захлопывает', 'затворяет', 'прикрывает', 'заслоняет', 'загораживает',
                
                # Агрессивные действия
                'бьет', 'бьёт', 'ударяет', 'колотит', 'лупит', 'молотит', 'хлещет', 'бичует',
                'толкает', 'пихает', 'отталкивает', 'отпихивает', 'отшвыривает', 'отбрасывает',
                'хватает', 'цапает', 'драпает', 'тащит', 'волочет', 'волочёт', 'дергает', 'рвет', 'рвёт',
                'тянет', 'притягивает', 'подтягивает', 'втягивает', 'затягивает', 'натягивает',
                'дергает', 'рывками', 'судорожно', 'конвульсивно', 'спазматически',
                'трясет', 'трясёт', 'встряхивает', 'болтает', 'колышет', 'качает', 'раскачивает',
                
                # Нежные действия
                'обнимает', 'объемлет', 'охватывает', 'прижимает', 'прильнул', 'прильнула',
                'целует', 'лобызает', 'чмокает', 'прикасается', 'соприкасается',
                'гладит', 'поглаживает', 'ласкает', 'нежит', 'милует', 'лелеет',
                'касается', 'дотрагивается', 'притрагивается', 'трогает', 'щупает', 'ощупывает',
                'прижимает', 'прикладывает', 'припечатывает', 'придавливает',
                
                # Движения головы и тела
                'поворачивается', 'оборачивается', 'разворачивается', 'вертится', 'крутится',
                'наклоняется', 'склоняется', 'пригибается', 'сгибается', 'изгибается',
                'кивает', 'покивывает', 'потакивает', 'соглашается', 'одобряет',
                'качает', 'покачивает', 'отрицает', 'возражает', 'протестует',
                'машет', 'размахивает', 'взмахивает', 'помахивает', 'махает', 'веет',
                
                # Эмоциональные проявления - плач и грусть
                'плачет', 'рыдает', 'всхлипывает', 'хнычет', 'скулит', 'воет', 'завывает',
                'льет', 'льёт', 'проливает', 'капает', 'течет', 'течёт', 'струится',
                'стонет', 'ахает', 'охает', 'вздыхает', 'вопит', 'причитает', 'сетует',
                
                # Смех и радость
                'смеется', 'смеётся', 'хохочет', 'гогочет', 'ржет', 'ржёт', 'прыскает',
                'хихикает', 'хмыкает', 'фыркает', 'посмеивается', 'похихикивает',
                'улыбается', 'усмехается', 'ухмыляется', 'скалится', 'оскаливается',
                'веселится', 'радуется', 'ликует', 'торжествует', 'празднует', 'забавляется',
                
                # Крик и злость
                'кричит', 'орет', 'орёт', 'вопит', 'визжит', 'завывает', 'воет',
                'рычит', 'рявкает', 'гавкает', 'лает', 'тявкает', 'скрежещет',
                'злится', 'сердится', 'беситься', 'бесится', 'ярится', 'свирепеет',
                'бурчит', 'ворчит', 'брюзжит', 'гундосит', 'хрипит', 'сипит',
                
                # Физические проявления эмоций
                'дрожит', 'трясется', 'трясётся', 'содрогается', 'сотрясается', 'колотится',
                'вздрагивает', 'вскакивает', 'подскакивает', 'подпрыгивает', 'встрепенулся',
                'краснеет', 'багровеет', 'пунцовеет', 'алеет', 'румянится', 'пылает',
                'бледнеет', 'белеет', 'сереет', 'желтеет', 'зеленеет', 'синеет',
                'потеет', 'испаряется', 'парит', 'пышет', 'дымится', 'курится',
                'дышит', 'пыхтит', 'сопит', 'храпит', 'хрипит', 'свистит',
                
                # Социальные взаимодействия - доминирование
                'командует', 'повелевает', 'властвует', 'господствует', 'главенствует',
                'приказывает', 'велит', 'предписывает', 'диктует', 'навязывает',
                'требует', 'принуждает', 'заставляет', 'вынуждает', 'понуждает',
                'настаивает', 'упорствует', 'упрямится', 'стоит', 'держится',
                'контролирует', 'надзирает', 'следит', 'наблюдает', 'смотрит',
                
                # Подчинение и просьбы
                'просит', 'молит', 'умоляет', 'заклинает', 'взывает', 'воззвает',
                'упрашивает', 'уговаривает', 'склоняет', 'убеждает', 'принуждает',
                'подчиняется', 'покоряется', 'повинуется', 'слушается', 'внимает',
                'соглашается', 'кивает', 'поддакивает', 'одобряет', 'принимает',
                
                # Угрозы и запугивание
                'угрожает', 'грозит', 'пугает', 'устрашает', 'запугивает', 'терроризирует',
                'шантажирует', 'вымогает', 'принуждает', 'давит', 'прессует', 'нажимает',
                
                # Защита и помощь
                'защищает', 'оберегает', 'охраняет', 'бережет', 'бережёт', 'хранит',
                'прикрывает', 'заслоняет', 'загораживает', 'отгораживает', 'ограждает',
                'заступается', 'вступается', 'вмешивается', 'встревает', 'вклинивается',
                'помогает', 'содействует', 'способствует', 'поддерживает', 'подспуривает',
                
                # Избегание и скрытность
                'избегает', 'сторонится', 'чурается', 'бежит', 'удаляется', 'отдаляется',
                'прячется', 'скрывается', 'таится', 'укрывается', 'затаивается', 'прячется',
                'убегает', 'удирает', 'драпает', 'смывается', 'исчезает', 'растворяется',
                'скрывается', 'маскируется', 'камуфлируется', 'затемняется', 'темнит',
                
                # Дополнительные глаголы поведения
                'говорит', 'произносит', 'изрекает', 'вещает', 'молвит', 'вымолвит',
                'шепчет', 'шепчется', 'нашёптывает', 'бормочет', 'мямлит', 'бубнит',
                'слушает', 'внимает', 'прислушивается', 'подслушивает', 'слышит',
                'смотрит', 'глядит', 'взирает', 'созерцает', 'рассматривает', 'всматривается',
                'думает', 'размышляет', 'раздумывает', 'мыслит', 'соображает', 'кумекает',
                'чувствует', 'ощущает', 'переживает', 'испытывает', 'претерпевает'
            ]
            
            for keyword, confidence in behavior_keywords:
                keyword_lower = keyword.lower()
                # Проверяем, связано ли ключевое слово с поведением
                is_behavior_related = False
                
                # Проверка по терминам поведения
                if any(term in keyword_lower for term in behavior_terms):
                    is_behavior_related = True
                
                # Проверка по категориям поведения
                for cat in self.behavior_categories:
                    if any(behavior_word in keyword_lower for behavior_word in self.behavior_categories[cat]):
                        is_behavior_related = True
                        break
                
                # Проверка на глаголы действия (расширенная эвристика)
                verb_endings = ['ет', 'ит', 'ает', 'ует', 'ят', 'ат', 'ал', 'ала', 'али', 'ил', 'ила', 'или', 'ся']
                if any(keyword_lower.endswith(suffix) for suffix in verb_endings):
                    is_behavior_related = True
                
                # Проверка на причастия и деепричастия
                participle_endings = ['ший', 'щий', 'вший', 'ющий', 'ащий', 'ящий', 'ущий', 'ющий']
                if any(keyword_lower.endswith(suffix) for suffix in participle_endings):
                    is_behavior_related = True
                
                # Проверка на наречия поведения
                behavior_adverbs = ['агрессивно', 'пассивно', 'активно', 'эмоционально', 'грубо', 'нежно', 'резко', 'медленно', 'быстро']
                if any(adverb in keyword_lower for adverb in behavior_adverbs):
                    is_behavior_related = True
                
                if is_behavior_related:
                    behavior_related_keywords.append((keyword, confidence))
            
            # Создаем анализы на основе найденных ключевых слов
            char_names = {}
            for char in characters:
                char_names[char.name.lower()] = char.id
                # Добавляем также первое имя для лучшего поиска
                if ' ' in char.name:
                    first_name = char.name.split()[0].lower()
                    char_names[first_name] = char.id
            
            # Улучшенный анализ: разбиваем текст на предложения для лучшего контекста
            sentences = re.split(r'[.!?]+', text)
            
            for keyword, confidence in behavior_related_keywords:
                # Ищем ключевое слово в каждом предложении
                keyword_lower = keyword.lower()
                
                for i, sentence in enumerate(sentences):
                    sentence = sentence.strip()
                    if not sentence:
                        continue
                        
                    sentence_lower = sentence.lower()
                    
                    # Проверяем, есть ли ключевое слово в предложении
                    if keyword_lower in sentence_lower:
                        # Ищем персонажей в этом предложении
                        found_characters = []
                        
                        for char_name, char_id in char_names.items():
                            if char_name in sentence_lower:
                                found_characters.append((char_name, char_id))
                        
                        # Если нашли персонажей, создаем анализы
                        for char_name, char_id in found_characters:
                            # Улучшенная классификация поведения
                            behavior_type = self._classify_behavior_by_keyword_improved(keyword, sentence)
                            
                            # Извлекаем конкретное действие из предложения
                            action = self._extract_action_from_sentence(keyword, sentence)
                            
                            analysis = BehaviorAnalysis(
                                character_id=char_id,
                                behavior_type=behavior_type,
                                action=action,
                                confidence=float(confidence) * 0.9,  # Немного снижаем уверенность для KeyBERT
                                context=sentence,
                                position=text.find(sentence),
                                metadata={
                                    'method': 'keybert',
                                    'keyword': keyword,
                                    'sentence_index': i,
                                    'original_confidence': float(confidence)
                                }
                            )
                            analysis.character_name = char_name
                            analyses.append(analysis)
            
            stats['behavior_keywords_found'] = len(behavior_related_keywords)
            if behavior_related_keywords:
                stats['keybert_confidence_avg'] = sum(conf for _, conf in behavior_related_keywords) / len(behavior_related_keywords)
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("KeyBERT анализ поведения", e)
            stats['keybert_error'] = str(e)
        
        return analyses, stats
    
    def _analyze_natasha_based(self, text: str, characters: List[Character]) -> Tuple[List[BehaviorAnalysis], Dict[str, Any]]:
        """Natasha анализ для морфологического анализа поведения"""
        
        analyses = []
        stats = {
            'method': 'natasha',
            'verbs_found': 0,
            'behavior_verbs_found': 0,
            'persons_found': 0,
            'natasha_processing_time': 0.0
        }
        
        if not self.natasha_components:
            return analyses, stats
        
        try:
            start_time = time.time()
            
            # Создаем документ для анализа
            doc = Doc(text)
            
            # Сегментация
            doc.segment(self.natasha_components['segmenter'])
            
            # Морфологический анализ
            doc.tag_morph(self.natasha_components['morph_tagger'])
            
            # Синтаксический анализ
            doc.parse_syntax(self.natasha_components['syntax_parser'])
            
            # NER анализ для поиска персон
            doc.tag_ner(self.natasha_components['ner_tagger'])
            
            # Создаем словарь персонажей для поиска
            char_names = {}
            for char in characters:
                char_names[char.name.lower()] = char.id
                # Добавляем также первое имя
                if ' ' in char.name:
                    first_name = char.name.split()[0].lower()
                    char_names[first_name] = char.id
            
            # Поведенческие глаголы для анализа (расширенный список с вариантами лемм)
            behavior_verbs = {
                # Физические действия
                'идти', 'ехать', 'бежать', 'бегать', 'сидеть', 'стоять', 'лежать', 'брать', 'взять',
                'класть', 'положить', 'бросать', 'бросить', 'держать', 'открывать', 'открыть',
                'закрывать', 'закрыть', 'бить', 'ударить', 'толкать', 'толкнуть', 'хватать', 'схватить',
                'тянуть', 'потянуть', 'обнимать', 'обнять', 'целовать', 'поцеловать', 'гладить',
                'погладить', 'касаться', 'коснуться', 'поворачиваться', 'повернуться', 'наклоняться', 'наклониться',
                
                # Эмоциональные проявления
                'плакать', 'заплакать', 'рыдать', 'зарыдать', 'смеяться', 'засмеяться', 'хохотать',
                'захохотать', 'улыбаться', 'улыбнуться', 'кричать', 'закричать', 'орать', 'заорать',
                'злиться', 'разозлиться', 'сердиться', 'рассердиться', 'дрожать', 'задрожать',
                'трястись', 'затрястись', 'краснеть', 'покраснеть', 'бледнеть', 'побледнеть',
                
                # Социальные взаимодействия
                'командовать', 'скомандовать', 'приказывать', 'приказать', 'требовать', 'потребовать',
                'просить', 'попросить', 'умолять', 'умолить', 'угрожать', 'пригрозить', 'защищать',
                'защитить', 'избегать', 'избежать', 'прятаться', 'спрятаться', 'убегать', 'убежать',
                'подчиняться', 'подчиниться', 'слушаться', 'послушаться'
            }
            
            # Анализируем токены
            verbs_count = 0
            behavior_verbs_count = 0
            found_verbs = []  # Для отладки
            
            for sent in doc.sents:
                for token in sent.tokens:
                    # Проверяем, является ли токен глаголом
                    if token.pos == 'VERB':
                        verbs_count += 1
                        
                        # Получаем лемму через морфологический словарь
                        lemma = None
                        if token.lemma:
                            lemma = token.lemma.lower()
                        else:
                            # Пытаемся получить лемму через морфологический словарь
                            try:
                                parsed = self.natasha_components['morph_vocab'].parse(token.text.lower())
                                if parsed:
                                    lemma = parsed[0].normal_form
                            except:
                                lemma = token.text.lower()  # Fallback к исходному тексту
                        
                        if lemma:
                            found_verbs.append(lemma)  # Для отладки
                            
                            # Проверяем, является ли глагол поведенческим
                            if lemma in behavior_verbs:
                                behavior_verbs_count += 1
                            
                            # Ищем ближайшего персонажа в предложении
                            found_character = None
                            sentence_text = sent.text.lower()
                            
                            for char_name, char_id in char_names.items():
                                if char_name in sentence_text:
                                    found_character = (char_name, char_id)
                                    break
                            
                            # Если нашли персонажа, создаем анализ
                            if found_character:
                                char_name, char_id = found_character
                                
                                # Определяем тип поведения на основе глагола
                                behavior_type = self._classify_behavior_by_verb_lemma(lemma)
                                
                                analysis = BehaviorAnalysis(
                                    character_id=char_id,
                                    behavior_type=behavior_type,
                                    action=lemma,
                                    confidence=0.9,  # Высокая уверенность для морфологического анализа
                                    context=sent.text,
                                    position=token.start,
                                    metadata={
                                        'method': 'natasha',
                                        'pos': token.pos,
                                        'lemma': lemma,
                                        'morph_features': str(token.feats) if token.feats else None
                                    }
                                )
                                analysis.character_name = char_name
                                analyses.append(analysis)
            
            # Анализ именованных сущностей (персон)
            persons_found = 0
            for span in doc.spans:
                if span.type == PER:
                    persons_found += 1
            
            stats.update({
                'verbs_found': verbs_count,
                'behavior_verbs_found': behavior_verbs_count,
                'persons_found': persons_found,
                'natasha_processing_time': time.time() - start_time,
                'found_verbs': found_verbs[:10]  # Первые 10 найденных глаголов для отладки
            })
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Natasha анализ поведения", e)
            stats['natasha_error'] = str(e)
        
        return analyses, stats
    
    def _classify_behavior_by_verb_lemma(self, lemma: str) -> str:
        """Классификация типа поведения по лемме глагола"""
        
        # Расширенная классификация для лемм глаголов
        verb_categories = {
            'aggressive': ['бить', 'толкать', 'хватать', 'кричать', 'орать', 'злиться', 'сердиться', 'угрожать'],
            'passive': ['избегать', 'прятаться', 'убегать', 'молчать', 'подчиняться', 'слушаться'],
            'dominant': ['командовать', 'приказывать', 'требовать', 'настаивать', 'контролировать'],
            'submissive': ['просить', 'умолять', 'молить', 'упрашивать', 'подчиняться', 'слушаться'],
            'protective': ['защищать', 'оберегать', 'прикрывать', 'заступаться', 'обнимать'],
            'emotional': ['плакать', 'рыдать', 'смеяться', 'хохотать', 'улыбаться', 'дрожать', 'краснеть', 'бледнеть'],
            'physical': ['идти', 'бежать', 'сидеть', 'стоять', 'лежать', 'брать', 'класть', 'бросать', 'держать']
        }
        
        for behavior_type, verbs in verb_categories.items():
            if lemma in verbs:
                return behavior_type
        
        return 'neutral'
    
    def _classify_behavior_by_keyword(self, keyword: str) -> str:
        """Классификация типа поведения по ключевому слову"""
        
        keyword_lower = keyword.lower()
        
        # Расширенная классификация для ключевых слов
        keyword_categories = {
            'aggressive': ['агрессия', 'злость', 'гнев', 'ярость', 'нападение', 'атака', 'бьет', 'бьёт', 'ударил', 'ударила', 'толкает', 'толкнул', 'толкнула', 'кричит', 'кричал', 'кричала', 'орет', 'орёт', 'орал', 'орала', 'злится', 'разозлился', 'разозлилась', 'угрожает', 'пригрозил', 'пригрозила'],
            'passive': ['пассивность', 'молчание', 'избегание', 'уход', 'отстранение', 'молчит', 'молчал', 'молчала', 'избегает', 'избежал', 'избежала', 'прячется', 'спрятался', 'спряталась', 'убегает', 'убежал', 'убежала'],
            'dominant': ['доминирование', 'власть', 'контроль', 'командование', 'лидерство', 'командует', 'скомандовал', 'скомандовала', 'приказывает', 'приказал', 'приказала', 'требует', 'потребовал', 'потребовала'],
            'submissive': ['подчинение', 'покорность', 'послушание', 'зависимость', 'просит', 'попросил', 'попросила', 'умоляет', 'умолял', 'умоляла', 'молит', 'молил', 'молила', 'подчиняется', 'подчинился', 'подчинилась'],
            'protective': ['защита', 'охрана', 'забота', 'опека', 'поддержка', 'защищает', 'защитил', 'защитила', 'оберегает', 'оберег', 'оберегла', 'обнимает', 'обнял', 'обняла'],
            'emotional': ['эмоция', 'чувство', 'переживание', 'волнение', 'настроение', 'плачет', 'плакал', 'плакала', 'рыдает', 'рыдал', 'рыдала', 'смеется', 'смеётся', 'смеялся', 'смеялась', 'дрожит', 'дрожал', 'дрожала']
        }
        
        for behavior_type, keywords in keyword_categories.items():
            if any(kw in keyword_lower for kw in keywords):
                return behavior_type
        
        return 'neutral'
    
    def _classify_behavior_by_keyword_improved(self, keyword: str, sentence: str) -> str:
        """Улучшенная классификация поведения по ключевому слову с учетом контекста"""
        
        keyword_lower = keyword.lower()
        sentence_lower = sentence.lower()
        
        # Сначала пробуем базовую классификацию
        base_type = self._classify_behavior_by_keyword(keyword)
        if base_type != 'neutral':
            return base_type
        
        # Контекстуальная классификация на основе окружающих слов
        aggressive_context = ['сильно', 'грубо', 'яростно', 'злобно', 'резко', 'жестко', 'агрессивно']
        passive_context = ['тихо', 'слабо', 'покорно', 'робко', 'осторожно', 'незаметно']
        emotional_context = ['эмоционально', 'взволнованно', 'страстно', 'горячо', 'чувственно']
        dominant_context = ['властно', 'строго', 'решительно', 'уверенно', 'командным']
        
        if any(word in sentence_lower for word in aggressive_context):
            return 'aggressive'
        elif any(word in sentence_lower for word in passive_context):
            return 'passive'
        elif any(word in sentence_lower for word in emotional_context):
            return 'emotional'
        elif any(word in sentence_lower for word in dominant_context):
            return 'dominant'
        
        # Анализ по типу глагола в ключевом слове
        if any(verb in keyword_lower for verb in ['бьет', 'ударил', 'толкает', 'кричит', 'орет', 'злится']):
            return 'aggressive'
        elif any(verb in keyword_lower for verb in ['плачет', 'рыдает', 'смеется', 'дрожит', 'краснеет']):
            return 'emotional'
        elif any(verb in keyword_lower for verb in ['командует', 'приказывает', 'требует']):
            return 'dominant'
        elif any(verb in keyword_lower for verb in ['просит', 'умоляет', 'подчиняется']):
            return 'submissive'
        elif any(verb in keyword_lower for verb in ['защищает', 'оберегает', 'обнимает']):
            return 'protective'
        elif any(verb in keyword_lower for verb in ['избегает', 'прячется', 'убегает']):
            return 'passive'
        
        return 'neutral'
    
    def _extract_action_from_sentence(self, keyword: str, sentence: str) -> str:
        """Извлекает конкретное действие из предложения на основе ключевого слова"""
        
        sentence_lower = sentence.lower()
        keyword_lower = keyword.lower()
        
        # Ищем глаголы в предложении
        verb_patterns = [
            r'\b(\w+(?:ет|ит|ает|ует|ят|ат|ал|ала|али|ил|ила|или))\b',
            r'\b(\w+(?:ся|сь))\b'  # возвратные глаголы
        ]
        
        found_verbs = []
        for pattern in verb_patterns:
            matches = re.findall(pattern, sentence_lower)
            found_verbs.extend(matches)
        
        # Если ключевое слово содержит глагол, используем его
        for verb in found_verbs:
            if verb in keyword_lower or keyword_lower in verb:
                return verb
        
        # Если нашли другие поведенческие глаголы в предложении
        behavior_verbs = [
            'идет', 'бежит', 'садится', 'встает', 'берет', 'кладет', 'бросает', 'держит',
            'бьет', 'толкает', 'хватает', 'обнимает', 'целует', 'гладит', 'касается',
            'плачет', 'рыдает', 'смеется', 'хохочет', 'улыбается', 'кричит', 'орет',
            'злится', 'сердится', 'дрожит', 'краснеет', 'бледнеет', 'командует',
            'приказывает', 'требует', 'просит', 'умоляет', 'угрожает', 'защищает',
            'избегает', 'прячется', 'убегает', 'подчиняется'
        ]
        
        for verb in behavior_verbs:
            if verb in sentence_lower:
                return verb
        
        # Если не нашли конкретный глагол, возвращаем ключевое слово
        return keyword_lower
    
    def _classify_behavior(self, action: str) -> str:
        """Классификация типа поведения по действию"""
        
        action_lower = action.lower()
        
        for behavior_type, keywords in self.behavior_categories.items():
            if action_lower in keywords:
                return behavior_type
        
        return 'neutral'
    
    async def _analyze_llm_based(self, text: str, characters: List[Character]) -> Tuple[List[BehaviorAnalysis], Dict[str, Any]]:
        """LLM-based анализ поведения для сложных случаев"""
        
        if not self.ai_router:
            return [], {'method': 'llm_fallback', 'error': 'AI Router не настроен'}
        
        try:
            prompt = self._create_llm_prompt(text, characters)
            
            result = await self.ai_router.route_request(
                analysis_type="behavior_analysis",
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
                self.logger.log_error("LLM анализ поведения", e)
            return [], {'method': 'llm_fallback', 'error': str(e)}
    
    def _create_llm_prompt(self, text: str, characters: List[Character]) -> str:
        """Создание промпта для LLM анализа"""
        
        chars_info = [f"- {char.name} (ID: {char.id})" for char in characters]
        characters_list = "\n".join(chars_info)
        
        return f"""
Ты - эксперт по анализу поведения персонажей в художественных текстах.

ЗАДАЧА: Найди и проанализируй поведенческие паттерны персонажей.

ПЕРСОНАЖИ:
{characters_list}

ТИПЫ ПОВЕДЕНИЯ:
- aggressive: агрессивное поведение
- passive: пассивное поведение  
- dominant: доминантное поведение
- submissive: подчиненное поведение
- protective: защитное поведение
- emotional: эмоциональное поведение

ФОРМАТ ОТВЕТА - строго JSON:
{{
  "behavior_analyses": [
    {{
      "character_id": "char_id",
      "behavior_type": "aggressive",
      "action": "кричит",
      "confidence": 0.9,
      "context": "контекст действия"
    }}
  ]
}}

ТЕКСТ:
{text}
"""
    
    def _parse_llm_response(self, response: str, characters: List[Character]) -> List[BehaviorAnalysis]:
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
            
            for behavior_data in data.get('behavior_analyses', []):
                character_id = behavior_data.get('character_id', '')
                
                if character_id in char_ids:
                    analysis = BehaviorAnalysis(
                        character_id=character_id,
                        behavior_type=behavior_data.get('behavior_type', 'neutral'),
                        action=behavior_data.get('action', ''),
                        confidence=float(behavior_data.get('confidence', 0.5)),
                        context=behavior_data.get('context', '')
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
                "supported_patterns": ["physical_actions", "emotional_behaviors", "social_interactions"],
                "speed": "< 0.2s",
                "accuracy": "85-95%",
                "cost": "free"
            },
            "keybert_analysis": {
                "supported_features": ["behavior_keywords", "semantic_analysis", "multilingual_support", "seed_keywords", "contextual_classification"],
                "speed": "1-3s",
                "accuracy": "85-95%",
                "cost": "free",
                "available": self.keybert_model is not None,
                "model": getattr(self, 'current_model_name', 'unknown'),
                "improvements": ["sentence_level_analysis", "improved_classification", "action_extraction", "multiple_model_fallback"]
            },
            "natasha_analysis": {
                "supported_features": ["morphological_analysis", "verb_lemmatization", "ner_persons", "syntax_parsing"],
                "speed": "2-5s",
                "accuracy": "90-95%",
                "cost": "free",
                "available": self.natasha_components is not None,
                "components": ["segmenter", "morph_tagger", "syntax_parser", "ner_tagger", "names_extractor"]
            },
            "llm_analysis": {
                "supported_formats": ["complex_behavior", "implicit_actions"],
                "speed": "5-15s",
                "accuracy": "90-95%",
                "cost": "paid",
                "available": self.ai_router is not None
            },
            "behavior_types": list(self.behavior_categories.keys()),
            "features": [
                "pattern_recognition",
                "behavior_classification",
                "confidence_scoring",
                "context_extraction",
                "keyword_extraction",
                "semantic_behavior_analysis",
                "morphological_analysis",
                "verb_lemmatization",
                "named_entity_recognition"
            ]
        }
    
    def _get_extended_context(self, text: str, start: int, end: int, context_size: int = 100) -> str:
        """Получает расширенный контекст вокруг найденного паттерна"""
        
        # Расширяем контекст на context_size символов в каждую сторону
        context_start = max(0, start - context_size)
        context_end = min(len(text), end + context_size)
        
        extended_context = text[context_start:context_end].strip()
        
        # Пытаемся найти границы предложений для более осмысленного контекста
        sentences = re.split(r'[.!?]+', extended_context)
        if len(sentences) > 1:
            # Берем предложение с найденным паттерном и соседние
            for i, sentence in enumerate(sentences):
                if text[start:end].lower() in sentence.lower():
                    # Берем текущее предложение и по одному соседнему с каждой стороны
                    context_sentences = []
                    if i > 0:
                        context_sentences.append(sentences[i-1])
                    context_sentences.append(sentence)
                    if i < len(sentences) - 1:
                        context_sentences.append(sentences[i+1])
                    
                    return '. '.join(s.strip() for s in context_sentences if s.strip())
        
        return extended_context
    
    def _is_musical_or_positive_context(self, action: str, context: str) -> bool:
        """Проверяет, является ли действие музыкальным или позитивным в данном контексте"""
        
        action_lower = action.lower()
        context_lower = context.lower()
        
        # Музыкальные контексты
        musical_indicators = [
            # Музыкальные инструменты
            'струн', 'струны', 'струне', 'струнам', 'струнами', 'струнах',
            'клавиш', 'клавиши', 'клавишам', 'клавишами', 'клавишах',
            'барабан', 'барабаны', 'барабанам', 'барабанами', 'барабанах',
            'литавр', 'литавры', 'литаврам', 'литаврами', 'литаврах',
            'пианино', 'рояль', 'рояля', 'роялем', 'рояле',
            'гитар', 'гитары', 'гитаре', 'гитарой', 'гитаре',
            'скрипк', 'скрипки', 'скрипке', 'скрипкой', 'скрипке',
            'виолончел', 'альт', 'контрабас',
            'арф', 'арфы', 'арфе', 'арфой', 'арфе',
            'флейт', 'флейты', 'флейте', 'флейтой', 'флейте',
            'труб', 'трубы', 'трубе', 'трубой', 'трубе',
            'саксофон', 'кларнет', 'гобой', 'фагот',
            'ударн', 'ударные', 'ударных', 'ударными',
            
            # Музыкальные действия и термины
            'играет', 'играл', 'играла', 'играют', 'игра',
            'музык', 'музыки', 'музыке', 'музыкой', 'музыке',
            'мелоди', 'мелодии', 'мелодию', 'мелодией', 'мелодии',
            'песн', 'песни', 'песню', 'песней', 'песне',
            'танц', 'танца', 'танцу', 'танцем', 'танце',
            'польк', 'польки', 'польку', 'полькой', 'польке',
            'вальс', 'вальса', 'вальсу', 'вальсом', 'вальсе',
            'марш', 'марша', 'маршу', 'маршем', 'марше',
            'ритм', 'ритма', 'ритму', 'ритмом', 'ритме',
            'такт', 'такта', 'такту', 'тактом', 'такте',
            'нот', 'ноты', 'ноте', 'нотой', 'ноте',
            'аккорд', 'аккорда', 'аккорду', 'аккордом', 'аккорде',
            'звук', 'звука', 'звуку', 'звуком', 'звуке',
            'тон', 'тона', 'тону', 'тоном', 'тоне'
        ]
        
        # Позитивные контексты для действия "бьет"
        positive_beat_contexts = [
            # Спортивные контексты
            'мяч', 'мяча', 'мячу', 'мячом', 'мяче',
            'гол', 'гола', 'голу', 'голом', 'голе',
            'ворот', 'ворота', 'воротам', 'воротами', 'воротах',
            'теннис', 'бадминтон', 'волейбол', 'баскетбол',
            'ракетк', 'ракетки', 'ракетке', 'ракеткой', 'ракетке',
            
            # Рабочие/ремесленные контексты
            'молот', 'молота', 'молоту', 'молотом', 'молоте',
            'наковальн', 'наковальни', 'наковальне', 'наковальней', 'наковальне',
            'металл', 'металла', 'металлу', 'металлом', 'металле',
            'железо', 'железа', 'железу', 'железом', 'железе',
            'ков', 'кует', 'куют', 'ковал', 'ковала', 'ковали',
            
            # Кулинарные контексты
            'яйц', 'яйца', 'яйцу', 'яйцом', 'яйце',
            'сливк', 'сливки', 'сливкам', 'сливками', 'сливках',
            'крем', 'крема', 'крему', 'кремом', 'креме',
            'тест', 'теста', 'тесту', 'тестом', 'тесте',
            'взбива', 'взбивает', 'взбивал', 'взбивала',
            
            # Другие позитивные контексты
            'аплодисмент', 'аплодирует', 'хлопает', 'овации',
            'радост', 'весел', 'счастлив', 'довол'
        ]
        
        # Проверяем музыкальные индикаторы
        if action_lower in ['бьет', 'бьёт', 'ударяет', 'стучит']:
            for indicator in musical_indicators:
                if indicator in context_lower:
                    return True
        
        # Проверяем позитивные контексты для "бьет"
        if action_lower in ['бьет', 'бьёт']:
            for indicator in positive_beat_contexts:
                if indicator in context_lower:
                    return True
        
        # Проверяем общие позитивные слова в контексте
        positive_words = [
            'весел', 'радост', 'счастлив', 'довол', 'улыба', 'смех', 'смеет',
            'игра', 'забав', 'развлеч', 'праздн', 'торжеств'
        ]
        
        for word in positive_words:
            if word in context_lower:
                return True
        
        return False
    
    def _reclassify_positive_action(self, action: str, context: str) -> str:
        """Переклассифицирует действие как позитивное на основе контекста"""
        
        context_lower = context.lower()
        
        # Музыкальные действия
        musical_terms = ['струн', 'играет', 'музык', 'мелоди', 'польк', 'вальс', 'танц']
        if any(term in context_lower for term in musical_terms):
            return 'musical'
        
        # Спортивные действия
        sport_terms = ['мяч', 'гол', 'ворот', 'теннис', 'ракетк']
        if any(term in context_lower for term in sport_terms):
            return 'sport'
        
        # Рабочие действия
        work_terms = ['молот', 'наковальн', 'металл', 'ков']
        if any(term in context_lower for term in work_terms):
            return 'work'
        
        # Кулинарные действия
        cooking_terms = ['яйц', 'сливк', 'крем', 'тест', 'взбива']
        if any(term in context_lower for term in cooking_terms):
            return 'cooking'
        
        return 'positive'
    
    def _classify_behavior_with_context(self, action: str, context: str) -> str:
        """Классифицирует поведение с учетом контекста"""
        
        # Проверяем, есть ли в контексте явные признаки агрессии
        aggressive_context_words = [
            'ярость', 'яростно', 'злобно', 'агрессивно', 'грубо', 'жестко',
            'кулак', 'кулаком', 'стол', 'столу', 'врывается', 'врывается'
        ]
        
        context_lower = context.lower()
        has_aggressive_context = any(word in context_lower for word in aggressive_context_words)
        
        # Если есть явные признаки агрессии, классифицируем как агрессивное
        if has_aggressive_context and action.lower() in ['бьет', 'бьёт', 'толкает', 'кричит', 'злится']:
            return 'aggressive'
        
        # Сначала проверяем, не является ли это позитивным контекстом
        if self._is_musical_or_positive_context(action, context):
            positive_category = self._reclassify_positive_action(action, context)
            
            # Возвращаем соответствующий тип поведения
            if positive_category == 'musical':
                return 'creative'  # Творческое поведение
            elif positive_category in ['sport', 'work', 'cooking']:
                return 'productive'  # Продуктивное поведение
            else:
                return 'positive'  # Общее позитивное поведение
        
        # Если контекст не позитивный, используем стандартную классификацию
        return self._classify_behavior(action)
