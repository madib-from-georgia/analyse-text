# Итерация 6: Интеграция и оптимизация всех слоев

**Приоритет:** 🔴 КРИТИЧЕСКИЙ  
**Время:** 3-4 недели  
**Зависимости:** Итерации 1-5

## Цель итерации

Интегрировать все разработанные анализаторы NLP v3 в единую высокопроизводительную систему с оптимизацией производительности и кэшированием.

## Текущее состояние

### ✅ Что уже реализовано в NLP v3:
- **Итерация 1**: [`SpeechAnalyzer`](backend/app/services/nlp/analyzers/speech_analyzer.py) - Атрибуция речи (95%+ точность)
- **Итерация 2**: [`StructureAnalyzer`](backend/app/services/nlp/analyzers/structure_analyzer.py) - Жанровая классификация и навигация
- **Итерация 3**: [`SemanticAnalyzer`](backend/app/services/nlp/analyzers/semantic_analyzer.py) - Образно-стилистический анализ
- **Итерация 4**: [`TemporalAnalyzer`](backend/app/services/nlp/analyzers/temporal_analyzer.py) - Временно-культурный анализ
- **Итерация 5**: [`RelationalAnalyzer`](backend/app/services/nlp/analyzers/relational_analyzer.py) - Реляционное извлечение

### ❌ Что НЕ используется:
- **Вся система llm_nlp** - НЕ ИСПОЛЬЗУЕТСЯ в проекте
- Нужно создать **полностью независимую интегрированную систему** в рамках NLP v3

### ❌ Что нужно реализовать:
- **Единый координирующий пайплайн** для всех анализаторов
- **Оптимизация производительности** и параллельная обработка
- **Система кэширования** результатов анализа
- **Обработка ошибок** и graceful degradation
- **Конфигурационная система** для настройки анализаторов
- **Документация и примеры использования**

## Техническая реализация

### 1. Главный интегрированный пайплайн

**Файл:** `backend/app/services/nlp/core/integrated_pipeline.py`

```python
import asyncio
import time
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor
import json

from backend.app.services.nlp.analyzers.speech_analyzer import SpeechAnalyzer
from backend.app.services.nlp.analyzers.structure_analyzer import StructureAnalyzer
from backend.app.services.nlp.analyzers.semantic_analyzer import SemanticAnalyzer
from backend.app.services.nlp.analyzers.temporal_analyzer import TemporalAnalyzer
from backend.app.services.nlp.analyzers.relational_analyzer import RelationalAnalyzer
from backend.app.services.nlp.extractors.character_extractor import CharacterExtractor
from backend.app.services.nlp.core.models import *
from backend.app.services.nlp.utils.cache_manager import CacheManager
from backend.app.services.nlp.core.logger import SimpleNLPLogger
from backend.app.services.nlp.core.file_manager import FileManager


@dataclass
class PipelineConfig:
    """Конфигурация интегрированного пайплайна"""
    
    # Включение/выключение анализаторов
    enable_speech_analysis: bool = True
    enable_structure_analysis: bool = True
    enable_semantic_analysis: bool = True
    enable_temporal_analysis: bool = True
    enable_relational_analysis: bool = True
    
    # Настройки производительности
    max_parallel_analyzers: int = 3
    enable_caching: bool = True
    cache_ttl_hours: int = 24
    
    # Настройки обработки ошибок
    max_retries: int = 2
    timeout_seconds: int = 300
    graceful_degradation: bool = True


@dataclass
class IntegratedAnalysisResult:
    """Результат интегрированного анализа"""
    
    # Результаты отдельных анализаторов
    characters: List[Character]
    speech_analysis: Optional[SpeechAnalysis] = None
    structure_analysis: Optional[StructureAnalysis] = None
    semantic_analysis: Optional[SemanticAnalysis] = None
    temporal_analysis: Optional[TemporalAnalysis] = None
    relational_analysis: Optional[RelationalAnalysis] = None
    
    # Интегрированные результаты
    integrated_insights: Dict[str, Any] = None
    cross_analyzer_correlations: Dict[str, Any] = None
    
    # Метаданные
    processing_stats: Dict[str, Any] = None
    errors: List[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразование в словарь"""
        return {
            "characters": [c.to_dict() for c in self.characters],
            "speech_analysis": self.speech_analysis.to_dict() if self.speech_analysis else None,
            "structure_analysis": self.structure_analysis.to_dict() if self.structure_analysis else None,
            "semantic_analysis": self.semantic_analysis.to_dict() if self.semantic_analysis else None,
            "temporal_analysis": self.temporal_analysis.to_dict() if self.temporal_analysis else None,
            "relational_analysis": self.relational_analysis.to_dict() if self.relational_analysis else None,
            "integrated_insights": self.integrated_insights or {},
            "cross_analyzer_correlations": self.cross_analyzer_correlations or {},
            "processing_stats": self.processing_stats or {},
            "errors": self.errors or []
        }


class IntegratedNLPPipeline:
    """
    Интегрированный пайплайн NLP v3
    
    Особенности:
    - Координация всех анализаторов NLP v3
    - Параллельная обработка независимых анализаторов
    - Кэширование результатов
    - Обработка ошибок с graceful degradation
    - Оптимизация производительности
    """
    
    def __init__(self, config: PipelineConfig = None, ai_router=None, 
                 logger: Optional[SimpleNLPLogger] = None):
        self.config = config or PipelineConfig()
        self.ai_router = ai_router
        self.logger = logger or SimpleNLPLogger()
        self.file_manager = FileManager()
        
        # Инициализация кэша
        if self.config.enable_caching:
            self.cache_manager = CacheManager(ttl_hours=self.config.cache_ttl_hours)
        else:
            self.cache_manager = None
        
        # Инициализация анализаторов
        self._initialize_analyzers()
        
        if self.logger:
            self.logger.log_step_start("Инициализация IntegratedNLPPipeline", {
                'config': self.config.__dict__,
                'analyzers_count': len(self._get_enabled_analyzers())
            })
    
    def _initialize_analyzers(self):
        """Инициализация всех анализаторов"""
        
        # Базовые компоненты
        self.character_extractor = CharacterExtractor(
            ai_router=self.ai_router,
            logger=self.logger,
            file_manager=self.file_manager
        )
        
        # Анализаторы
        if self.config.enable_speech_analysis:
            self.speech_analyzer = SpeechAnalyzer(
                ai_router=self.ai_router,
                logger=self.logger,
                file_manager=self.file_manager
            )
        
        if self.config.enable_structure_analysis:
            self.structure_analyzer = StructureAnalyzer(
                ai_router=self.ai_router,
                logger=self.logger,
                file_manager=self.file_manager
            )
        
        if self.config.enable_semantic_analysis:
            self.semantic_analyzer = SemanticAnalyzer(
                ai_router=self.ai_router,
                logger=self.logger,
                file_manager=self.file_manager
            )
        
        if self.config.enable_temporal_analysis:
            self.temporal_analyzer = TemporalAnalyzer(
                ai_router=self.ai_router,
                logger=self.logger,
                file_manager=self.file_manager
            )
        
        if self.config.enable_relational_analysis:
            self.relational_analyzer = RelationalAnalyzer(
                ai_router=self.ai_router,
                logger=self.logger,
                file_manager=self.file_manager
            )
    
    async def analyze_full(self, text: str) -> IntegratedAnalysisResult:
        """
        Полный интегрированный анализ текста
        
        Args:
            text: Текст для анализа
            
        Returns:
            Результат интегрированного анализа
        """
        start_time = time.time()
        
        if self.logger:
            step_start = self.logger.log_step_start("Полный интегрированный анализ", {
                'text_length': len(text),
                'enabled_analyzers': self._get_enabled_analyzers()
            })
        
        try:
            # Проверяем кэш
            cache_key = self._generate_cache_key(text)
            if self.cache_manager:
                cached_result = await self.cache_manager.get(cache_key)
                if cached_result:
                    if self.logger:
                        self.logger.log_step_complete("Полный интегрированный анализ (из кэша)", step_start, {
                            'cache_hit': True
                        })
                    return IntegratedAnalysisResult(**cached_result)
            
            # Создаем результат
            result = IntegratedAnalysisResult(characters=[], errors=[])
            
            # Этап 1: Извлечение персонажей (базовый этап)
            result.characters = await self._extract_characters_with_retry(text)
            
            # Этап 2: Параллельный запуск независимых анализаторов
            parallel_results = await self._run_parallel_analyzers(text, result.characters)
            
            # Этап 3: Последовательный запуск зависимых анализаторов
            dependent_results = await self._run_dependent_analyzers(
                text, result.characters, parallel_results
            )
            
            # Объединяем результаты
            result = self._merge_results(result, parallel_results, dependent_results)
            
            # Этап 4: Интеграция и корреляция результатов
            result = await self._integrate_results(result, text)
            
            # Статистика обработки
            result.processing_stats = {
                'total_time': time.time() - start_time,
                'analyzers_used': self._get_enabled_analyzers(),
                'characters_found': len(result.characters),
                'cache_used': False
            }
            
            # Сохраняем в кэш
            if self.cache_manager:
                await self.cache_manager.set(cache_key, result.to_dict())
            
            if self.logger:
                self.logger.log_step_complete("Полный интегрированный анализ", step_start, {
                    'characters_found': len(result.characters),
                    'total_time': result.processing_stats['total_time'],
                    'errors_count': len(result.errors)
                })
            
            return result
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Полный интегрированный анализ", e)
            
            # Graceful degradation
            if self.config.graceful_degradation:
                return await self._graceful_fallback(text, str(e))
            else:
                raise e
    
    async def _extract_characters_with_retry(self, text: str) -> List[Character]:
        """Извлечение персонажей с повторными попытками"""
        
        for attempt in range(self.config.max_retries + 1):
            try:
                characters = await asyncio.wait_for(
                    self.character_extractor.extract_characters(text),
                    timeout=self.config.timeout_seconds
                )
                return characters
                
            except asyncio.TimeoutError:
                if attempt < self.config.max_retries:
                    if self.logger:
                        self.logger.log_step_start(f"Повторная попытка извлечения персонажей (попытка {attempt + 2})", {})
                    continue
                else:
                    raise Exception("Timeout при извлечении персонажей")
            
            except Exception as e:
                if attempt < self.config.max_retries:
                    if self.logger:
                        self.logger.log_error(f"Ошибка извлечения персонажей (попытка {attempt + 1})", e)
                    continue
                else:
                    raise e
        
        return []
    
    async def _run_parallel_analyzers(self, text: str, characters: List[Character]) -> Dict[str, Any]:
        """Параллельный запуск независимых анализаторов"""
        
        parallel_tasks = []
        
        # Анализаторы, которые могут работать параллельно
        if self.config.enable_speech_analysis:
            parallel_tasks.append(self._run_speech_analysis(text, characters))
        
        if self.config.enable_structure_analysis:
            parallel_tasks.append(self._run_structure_analysis(text))
        
        if self.config.enable_semantic_analysis:
            parallel_tasks.append(self._run_semantic_analysis(text, characters))
        
        # Ограничиваем количество параллельных задач
        if len(parallel_tasks) > self.config.max_parallel_analyzers:
            # Разбиваем на батчи
            results = {}
            for i in range(0, len(parallel_tasks), self.config.max_parallel_analyzers):
                batch = parallel_tasks[i:i + self.config.max_parallel_analyzers]
                batch_results = await asyncio.gather(*batch, return_exceptions=True)
                
                # Обрабатываем результаты батча
                for j, result in enumerate(batch_results):
                    task_index = i + j
                    if isinstance(result, Exception):
                        if self.logger:
                            self.logger.log_error(f"Ошибка в параллельном анализаторе {task_index}", result)
                        continue
                    
                    results.update(result)
        else:
            # Запускаем все параллельно
            parallel_results = await asyncio.gather(*parallel_tasks, return_exceptions=True)
            
            results = {}
            for i, result in enumerate(parallel_results):
                if isinstance(result, Exception):
                    if self.logger:
                        self.logger.log_error(f"Ошибка в параллельном анализаторе {i}", result)
                    continue
                
                results.update(result)
        
        return results
    
    async def _run_dependent_analyzers(self, text: str, characters: List[Character], 
                                     parallel_results: Dict[str, Any]) -> Dict[str, Any]:
        """Последовательный запуск зависимых анализаторов"""
        
        results = {}
        
        # Временной анализ (может использовать результаты структурного анализа)
        if self.config.enable_temporal_analysis:
            structure_context = parallel_results.get('structure_analysis')
            temporal_result = await self._run_temporal_analysis(text, structure_context)
            results.update(temporal_result)
        
        # Реляционный анализ (зависит от речевого и временного анализа)
        if self.config.enable_relational_analysis:
            speech_attributions = parallel_results.get('speech_analysis', {}).get('speech_attributions', [])
            temporal_context = results.get('temporal_analysis', {})
            
            relational_result = await self._run_relational_analysis(
                text, characters, speech_attributions, temporal_context
            )
            results.update(relational_result)
        
        return results
    
    async def _run_speech_analysis(self, text: str, characters: List[Character]) -> Dict[str, Any]:
        """Запуск анализа речи"""
        try:
            analysis, stats = await self.speech_analyzer.analyze(text, characters)
            return {
                'speech_analysis': analysis,
                'speech_stats': stats
            }
        except Exception as e:
            if self.logger:
                self.logger.log_error("Анализ речи", e)
            return {}
    
    async def _run_structure_analysis(self, text: str) -> Dict[str, Any]:
        """Запуск структурного анализа"""
        try:
            analysis, stats = await self.structure_analyzer.analyze(text)
            return {
                'structure_analysis': analysis,
                'structure_stats': stats
            }
        except Exception as e:
            if self.logger:
                self.logger.log_error("Структурный анализ", e)
            return {}
    
    async def _run_semantic_analysis(self, text: str, characters: List[Character]) -> Dict[str, Any]:
        """Запуск семантического анализа"""
        try:
            analysis, stats = await self.semantic_analyzer.analyze(text, characters)
            return {
                'semantic_analysis': analysis,
                'semantic_stats': stats
            }
        except Exception as e:
            if self.logger:
                self.logger.log_error("Семантический анализ", e)
            return {}
    
    async def _run_temporal_analysis(self, text: str, structure_context: Any = None) -> Dict[str, Any]:
        """Запуск временного анализа"""
        try:
            analysis, stats = await self.temporal_analyzer.analyze(text, structure_context)
            return {
                'temporal_analysis': analysis,
                'temporal_stats': stats
            }
        except Exception as e:
            if self.logger:
                self.logger.log_error("Временной анализ", e)
            return {}
    
    async def _run_relational_analysis(self, text: str, characters: List[Character],
                                     speech_attributions: List[Any], 
                                     temporal_context: Dict[str, Any]) -> Dict[str, Any]:
        """Запуск реляционного анализа"""
        try:
            analysis, stats = await self.relational_analyzer.analyze(
                text, characters, speech_attributions, temporal_context
            )
            return {
                'relational_analysis': analysis,
                'relational_stats': stats
            }
        except Exception as e:
            if self.logger:
                self.logger.log_error("Реляционный анализ", e)
            return {}
    
    def _merge_results(self, base_result: IntegratedAnalysisResult, 
                      parallel_results: Dict[str, Any], 
                      dependent_results: Dict[str, Any]) -> IntegratedAnalysisResult:
        """Объединение результатов анализа"""
        
        # Объединяем параллельные результаты
        base_result.speech_analysis = parallel_results.get('speech_analysis')
        base_result.structure_analysis = parallel_results.get('structure_analysis')
        base_result.semantic_analysis = parallel_results.get('semantic_analysis')
        
        # Объединяем зависимые результаты
        base_result.temporal_analysis = dependent_results.get('temporal_analysis')
        base_result.relational_analysis = dependent_results.get('relational_analysis')
        
        return base_result
    
    async def _integrate_results(self, result: IntegratedAnalysisResult, text: str) -> IntegratedAnalysisResult:
        """Интеграция и корреляция результатов"""
        
        # Создаем интегрированные инсайты
        result.integrated_insights = self._generate_integrated_insights(result)
        
        # Создаем корреляции между анализаторами
        result.cross_analyzer_correlations = self._generate_cross_correlations(result)
        
        return result
    
    def _generate_integrated_insights(self, result: IntegratedAnalysisResult) -> Dict[str, Any]:
        """Генерация интегрированных инсайтов"""
        
        insights = {
            'summary': {},
            'character_profiles': {},
            'narrative_structure': {},
            'thematic_elements': {}
        }
        
        # Общая сводка
        insights['summary'] = {
            'total_characters': len(result.characters),
            'has_dialogue': result.speech_analysis is not None and len(result.speech_analysis.speech_attributions) > 0,
            'genre_detected': result.structure_analysis.genre if result.structure_analysis else 'unknown',
            'time_periods': len(result.temporal_analysis.time_periods) if result.temporal_analysis else 0,
            'relationships_count': len(result.relational_analysis.relationship_evolution) if result.relational_analysis else 0
        }
        
        # Профили персонажей (интеграция данных из всех анализаторов)
        for character in result.characters:
            char_profile = {
                'name': character.name,
                'speech_patterns': {},
                'semantic_associations': {},
                'temporal_presence': {},
                'relationships': {}
            }
            
            # Данные из анализа речи
            if result.speech_analysis:
                char_speech = [attr for attr in result.speech_analysis.speech_attributions 
                             if attr.character_name == character.name]
                char_profile['speech_patterns'] = {
                    'total_speeches': len(char_speech),
                    'avg_speech_length': sum(len(s.text) for s in char_speech) / len(char_speech) if char_speech else 0
                }
            
            # Данные из семантического анализа
            if result.semantic_analysis:
                char_semantic = [elem for elem in result.semantic_analysis.stylistic_elements 
                               if character.name.lower() in elem.get('context', '').lower()]
                char_profile['semantic_associations'] = {
                    'stylistic_elements': len(char_semantic),
                    'metaphors': len([e for e in char_semantic if e.get('type') == 'metaphor']),
                    'symbols': len([e for e in char_semantic if e.get('type') == 'symbol'])
                }
            
            # Данные из реляционного анализа
            if result.relational_analysis:
                char_relations = [rel for rel in result.relational_analysis.relationship_evolution 
                                if rel.character1 == character.name or rel.character2 == character.name]
                char_profile['relationships'] = {
                    'total_relationships': len(char_relations),
                    'relationship_types': [rel.relationship_type for rel in char_relations]
                }
            
            insights['character_profiles'][character.name] = char_profile
        
        return insights
    
    def _generate_cross_correlations(self, result: IntegratedAnalysisResult) -> Dict[str, Any]:
        """Генерация корреляций между анализаторами"""
        
        correlations = {}
        
        # Корреляция речи и отношений
        if result.speech_analysis and result.relational_analysis:
            speech_chars = set(attr.character_name for attr in result.speech_analysis.speech_attributions)
            relation_chars = set()
            for rel in result.relational_analysis.relationship_evolution:
                relation_chars.add(rel.character1)
                relation_chars.add(rel.character2)
            
            correlations['speech_relations_overlap'] = {
                'speaking_characters': len(speech_chars),
                'characters_in_relations': len(relation_chars),
                'overlap': len(speech_chars.intersection(relation_chars)),
                'overlap_percentage': len(speech_chars.intersection(relation_chars)) / len(speech_chars.union(relation_chars)) * 100 if speech_chars.union(relation_chars) else 0
            }
        
        # Корреляция структуры и времени
        if result.structure_analysis and result.temporal_analysis:
            correlations['structure_time_correlation'] = {
                'genre': result.structure_analysis.genre,
                'time_periods_count': len(result.temporal_analysis.time_periods),
                'narrative_complexity': 'high' if len(result.temporal_analysis.time_periods) > 3 else 'low'
            }
        
        # Корреляция семантики и отношений
        if result.semantic_analysis and result.relational_analysis:
            correlations['semantic_relations_correlation'] = {
                'stylistic_elements': len(result.semantic_analysis.stylistic_elements),
                'relationships': len(result.relational_analysis.relationship_evolution),
                'complexity_ratio': len(result.semantic_analysis.stylistic_elements) / len(result.relational_analysis.relationship_evolution) if result.relational_analysis.relationship_evolution else 0
            }
        
        return correlations
    
    async def _graceful_fallback(self, text: str, error: str) -> IntegratedAnalysisResult:
        """Graceful fallback при критических ошибках"""
        
        if self.logger:
            self.logger.log_step_start("Graceful fallback", {'error': error})
        
        # Минимальный результат
        result = IntegratedAnalysisResult(
            characters=[],
            errors=[f"Critical error: {error}"]
        )
        
        # Пытаемся хотя бы извлечь персонажей
        try:
            result.characters = await self.character_extractor.extract_characters(text)
        except Exception as e:
            result.errors.append(f"Character extraction failed: {str(e)}")
        
        result.processing_stats = {
            'total_time': 0,
            'analyzers_used': [],
            'fallback_used': True,
            'characters_found': len(result.characters)
        }
        
        return result
    
    def _get_enabled_analyzers(self) -> List[str]:
        """Получение списка включенных анализаторов"""
        
        enabled = []
        if self.config.enable_speech_analysis:
            enabled.append('speech')
        if self.config.enable_structure_analysis:
            enabled.append('structure')
        if self.config.enable_semantic_analysis:
            enabled.append('semantic')
        if self.config.enable_temporal_analysis:
            enabled.append('temporal')
        if self.config.enable_relational_analysis:
            enabled.append('relational')
        
        return enabled
    
    def _generate_cache_key(self, text: str) -> str:
        """Генерация ключа кэша"""
        
        import hashlib
        
        # Создаем хэш на основе текста и конфигурации
        content = f"{text}_{self.config.__dict__}"
        return hashlib.md5(content.encode()).hexdigest()
```

### 2. Система кэширования

**Файл:** `backend/app/services/nlp/utils/cache_manager.py`

```python
import asyncio
import json
import time
from typing import Any, Dict, Optional
import hashlib
import os


class CacheManager:
    """
    Менеджер кэширования для NLP v3
    
    Особенности:
    - Файловое кэширование результатов анализа
    - TTL (время жизни) для записей
    - Автоматическая очистка устаревших записей
    """
    
    def __init__(self, cache_dir: str = "backend/cache/nlp_v3", ttl_hours: int = 24):
        self.cache_dir = cache_dir
        self.ttl_seconds = ttl_hours * 3600
        
        # Создаем директорию кэша
        os.makedirs(self.cache_dir, exist_ok=True)
    
    async def get(self, key: str) -> Optional[Dict[str, Any]]:
        """Получение данных из кэша"""
        
        cache_file = self._get_cache_file_path(key)
        
        if not os.path.exists(cache_file):
            return None
        
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
            
            # Проверяем TTL
            if time.time() - cache_data['timestamp'] > self.ttl_seconds:
                # Удаляем устаревшую запись
                os.remove(cache_file)
                return None
            
            return cache_data['data']
            
        except Exception:
            # Если файл поврежден, удаляем его
            try:
                os.remove(cache_file)
            except:
                pass
            return None
    
    async def set(self, key: str, data: Dict[str, Any]) -> bool:
        """Сохранение данных в кэш"""
        
        cache_file = self._get_cache_file_path(key)
        
        try:
            cache_data = {
                'timestamp': time.time(),
                'data': data
            }
            
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, ensure_ascii=False, indent=2)
            
            return True
            
        except Exception:
            return False
    
    async def clear_expired(self) -> int:
        """Очистка устаревших записей кэша"""
        
        cleared_count = 0
        current_time = time.time()
        
        try:
            for filename in os.listdir(self.cache_dir):
                if not filename.endswith('.json'):
                    continue
                
                cache_file = os.path.join(self.cache_dir, filename)
                
                try:
                    with open(cache_file, 'r', encoding='utf-8') as f:
                        cache_data = json.load(f)
                    
                    if current_time - cache_data['timestamp'] > self.ttl_seconds:
                        os.remove(cache_file)
                        cleared_

                        cleared_count += 1
                        
                except Exception:
                    # Если файл поврежден, удаляем его
                    try:
                        os.remove(cache_file)
                        cleared_count += 1
                    except:
                        pass
        
        except Exception:
            pass
        
        return cleared_count
    
    def _get_cache_file_path(self, key: str) -> str:
        """Получение пути к файлу кэша"""
        
        # Создаем безопасное имя файла
        safe_key = hashlib.md5(key.encode()).hexdigest()
        return os.path.join(self.cache_dir, f"{safe_key}.json")
```

### 3. Конфигурационная система

**Файл:** `backend/app/services/nlp/core/config_manager.py`

```python
import json
import os
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from backend.app.services.nlp.core.integrated_pipeline import PipelineConfig


class NLPConfigManager:
    """
    Менеджер конфигурации для NLP v3
    
    Особенности:
    - Загрузка конфигурации из файлов
    - Переопределение параметров через переменные окружения
    - Валидация конфигурации
    - Профили конфигурации для разных сценариев
    """
    
    def __init__(self, config_dir: str = "backend/app/services/nlp/config"):
        self.config_dir = config_dir
        self.config_file = os.path.join(config_dir, "nlp_config.json")
        
        # Создаем директорию конфигурации
        os.makedirs(config_dir, exist_ok=True)
        
        # Создаем конфигурацию по умолчанию, если её нет
        if not os.path.exists(self.config_file):
            self._create_default_config()
    
    def load_config(self, profile: str = "default") -> PipelineConfig:
        """Загрузка конфигурации"""
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            # Получаем профиль
            if profile in config_data.get('profiles', {}):
                profile_config = config_data['profiles'][profile]
            else:
                profile_config = config_data.get('default', {})
            
            # Применяем переменные окружения
            profile_config = self._apply_env_overrides(profile_config)
            
            # Создаем объект конфигурации
            return PipelineConfig(**profile_config)
            
        except Exception as e:
            # Возвращаем конфигурацию по умолчанию при ошибке
            return PipelineConfig()
    
    def save_config(self, config: PipelineConfig, profile: str = "default") -> bool:
        """Сохранение конфигурации"""
        
        try:
            # Загружаем существующую конфигурацию
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
            else:
                config_data = {'profiles': {}}
            
            # Обновляем профиль
            if 'profiles' not in config_data:
                config_data['profiles'] = {}
            
            config_data['profiles'][profile] = asdict(config)
            
            # Сохраняем
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)
            
            return True
            
        except Exception:
            return False
    
    def get_available_profiles(self) -> list:
        """Получение списка доступных профилей"""
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            return list(config_data.get('profiles', {}).keys())
            
        except Exception:
            return ['default']
    
    def _create_default_config(self):
        """Создание конфигурации по умолчанию"""
        
        default_config = {
            'profiles': {
                'default': asdict(PipelineConfig()),
                'fast': asdict(PipelineConfig(
                    enable_semantic_analysis=False,
                    enable_temporal_analysis=False,
                    max_parallel_analyzers=2,
                    timeout_seconds=120
                )),
                'comprehensive': asdict(PipelineConfig(
                    enable_speech_analysis=True,
                    enable_structure_analysis=True,
                    enable_semantic_analysis=True,
                    enable_temporal_analysis=True,
                    enable_relational_analysis=True,
                    max_parallel_analyzers=5,
                    timeout_seconds=600
                )),
                'minimal': asdict(PipelineConfig(
                    enable_speech_analysis=True,
                    enable_structure_analysis=False,
                    enable_semantic_analysis=False,
                    enable_temporal_analysis=False,
                    enable_relational_analysis=False,
                    enable_caching=False,
                    max_parallel_analyzers=1
                ))
            }
        }
        
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(default_config, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    
    def _apply_env_overrides(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Применение переопределений из переменных окружения"""
        
        env_mappings = {
            'NLP_ENABLE_SPEECH': 'enable_speech_analysis',
            'NLP_ENABLE_STRUCTURE': 'enable_structure_analysis',
            'NLP_ENABLE_SEMANTIC': 'enable_semantic_analysis',
            'NLP_ENABLE_TEMPORAL': 'enable_temporal_analysis',
            'NLP_ENABLE_RELATIONAL': 'enable_relational_analysis',
            'NLP_MAX_PARALLEL': 'max_parallel_analyzers',
            'NLP_ENABLE_CACHE': 'enable_caching',
            'NLP_CACHE_TTL': 'cache_ttl_hours',
            'NLP_TIMEOUT': 'timeout_seconds'
        }
        
        for env_var, config_key in env_mappings.items():
            env_value = os.getenv(env_var)
            if env_value is not None:
                # Преобразуем типы
                if config_key in ['enable_speech_analysis', 'enable_structure_analysis', 
                                'enable_semantic_analysis', 'enable_temporal_analysis', 
                                'enable_relational_analysis', 'enable_caching', 'graceful_degradation']:
                    config[config_key] = env_value.lower() in ['true', '1', 'yes']
                elif config_key in ['max_parallel_analyzers', 'cache_ttl_hours', 
                                  'timeout_seconds', 'max_retries']:
                    try:
                        config[config_key] = int(env_value)
                    except ValueError:
                        pass
        
        return config
```

### 4. Оптимизированный адаптер для существующей системы

**Файл:** `backend/app/services/nlp_v3_integrated_adapter.py`

```python
from typing import Dict, List, Any, Optional
import asyncio

from backend.app.services.nlp.core.integrated_pipeline import IntegratedNLPPipeline, PipelineConfig
from backend.app.services.nlp.core.config_manager import NLPConfigManager
from backend.app.services.nlp.core.logger import SimpleNLPLogger
from backend.app.services.ai_router import AIRouter


class NLPv3IntegratedAdapter:
    """
    Интегрированный адаптер NLP v3 для существующей системы
    
    Особенности:
    - Простой интерфейс для интеграции с существующим кодом
    - Автоматическая конфигурация
    - Совместимость с существующими форматами данных
    - Оптимизированная производительность
    """
    
    def __init__(self, ai_router: AIRouter = None, config_profile: str = "default"):
        self.ai_router = ai_router
        self.config_manager = NLPConfigManager()
        self.logger = SimpleNLPLogger()
        
        # Загружаем конфигурацию
        self.config = self.config_manager.load_config(config_profile)
        
        # Инициализируем пайплайн
        self.pipeline = IntegratedNLPPipeline(
            config=self.config,
            ai_router=self.ai_router,
            logger=self.logger
        )
        
        if self.logger:
            self.logger.log_step_start("Инициализация NLPv3IntegratedAdapter", {
                'config_profile': config_profile,
                'enabled_analyzers': self.pipeline._get_enabled_analyzers()
            })
    
    async def analyze_text_comprehensive(self, text: str) -> Dict[str, Any]:
        """
        Комплексный анализ текста
        
        Args:
            text: Текст для анализа
            
        Returns:
            Словарь с результатами всех анализаторов
        """
        
        if self.logger:
            step_start = self.logger.log_step_start("Комплексный анализ текста", {
                'text_length': len(text)
            })
        
        try:
            # Запускаем полный анализ
            result = await self.pipeline.analyze_full(text)
            
            # Преобразуем в удобный формат
            analysis_result = result.to_dict()
            
            if self.logger:
                self.logger.log_step_complete("Комплексный анализ текста", step_start, {
                    'characters_found': len(result.characters),
                    'analyzers_completed': len([k for k, v in analysis_result.items() 
                                              if k.endswith('_analysis') and v is not None]),
                    'processing_time': result.processing_stats.get('total_time', 0)
                })
            
            return analysis_result
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Комплексный анализ текста", e)
            
            return {
                'error': str(e),
                'characters': [],
                'processing_stats': {'error': True}
            }
    
    async def analyze_characters_only(self, text: str) -> List[Dict[str, Any]]:
        """
        Анализ только персонажей (быстрый режим)
        
        Args:
            text: Текст для анализа
            
        Returns:
            Список персонажей
        """
        
        try:
            characters = await self.pipeline.character_extractor.extract_characters(text)
            return [char.to_dict() for char in characters]
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Анализ персонажей", e)
            return []
    
    async def analyze_speech_attribution(self, text: str) -> Dict[str, Any]:
        """
        Анализ атрибуции речи
        
        Args:
            text: Текст для анализа
            
        Returns:
            Результаты анализа речи
        """
        
        try:
            # Сначала извлекаем персонажей
            characters = await self.pipeline.character_extractor.extract_characters(text)
            
            # Затем анализируем речь
            if self.pipeline.config.enable_speech_analysis:
                speech_analysis, stats = await self.pipeline.speech_analyzer.analyze(text, characters)
                
                return {
                    'characters': [char.to_dict() for char in characters],
                    'speech_analysis': speech_analysis.to_dict(),
                    'stats': stats
                }
            else:
                return {
                    'characters': [char.to_dict() for char in characters],
                    'speech_analysis': None,
                    'error': 'Speech analysis disabled'
                }
                
        except Exception as e:
            if self.logger:
                self.logger.log_error("Анализ атрибуции речи", e)
            
            return {
                'characters': [],
                'speech_analysis': None,
                'error': str(e)
            }
    
    async def get_character_relationships(self, text: str) -> Dict[str, Any]:
        """
        Получение отношений между персонажами
        
        Args:
            text: Текст для анализа
            
        Returns:
            Граф отношений персонажей
        """
        
        try:
            # Запускаем необходимые анализаторы
            characters = await self.pipeline.character_extractor.extract_characters(text)
            
            # Анализ речи для получения взаимодействий
            speech_analysis = None
            if self.pipeline.config.enable_speech_analysis:
                speech_analysis, _ = await self.pipeline.speech_analyzer.analyze(text, characters)
            
            # Реляционный анализ
            if self.pipeline.config.enable_relational_analysis and speech_analysis:
                relational_analysis, stats = await self.pipeline.relational_analyzer.analyze(
                    text, characters, speech_analysis.speech_attributions, {}
                )
                
                return {
                    'characters': [char.to_dict() for char in characters],
                    'relationships': relational_analysis.to_dict(),
                    'network_stats': stats
                }
            else:
                return {
                    'characters': [char.to_dict() for char in characters],
                    'relationships': None,
                    'error': 'Relational analysis disabled or speech analysis failed'
                }
                
        except Exception as e:
            if self.logger:
                self.logger.log_error("Анализ отношений персонажей", e)
            
            return {
                'characters': [],
                'relationships': None,
                'error': str(e)
            }
    
    def switch_config_profile(self, profile: str) -> bool:
        """
        Переключение профиля конфигурации
        
        Args:
            profile: Название профиля
            
        Returns:
            True если переключение успешно
        """
        
        try:
            # Загружаем новую конфигурацию
            new_config = self.config_manager.load_config(profile)
            
            # Пересоздаем пайплайн с новой конфигурацией
            self.config = new_config
            self.pipeline = IntegratedNLPPipeline(
                config=self.config,
                ai_router=self.ai_router,
                logger=self.logger
            )
            
            if self.logger:
                self.logger.log_step_start(f"Переключение на профиль {profile}", {
                    'enabled_analyzers': self.pipeline._get_enabled_analyzers()
                })
            
            return True
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Переключение профиля конфигурации", e)
            return False
    
    def get_available_profiles(self) -> List[str]:
        """Получение доступных профилей конфигурации"""
        return self.config_manager.get_available_profiles()
    
    def get_current_config(self) -> Dict[str, Any]:
        """Получение текущей конфигурации"""
        return {
            'enabled_analyzers': self.pipeline._get_enabled_analyzers(),
            'max_parallel_analyzers': self.config.max_parallel_analyzers,
            'caching_enabled': self.config.enable_caching,
            'timeout_seconds': self.config.timeout_seconds,
            'graceful_degradation': self.config.graceful_degradation
        }
    
    async def clear_cache(self) -> Dict[str, Any]:
        """Очистка кэша"""
        
        if self.pipeline.cache_manager:
            cleared_count = await self.pipeline.cache_manager.clear_expired()
            return {
                'cache_cleared': True,
                'cleared_entries': cleared_count
            }
        else:
            return {
                'cache_cleared': False,
                'message': 'Caching disabled'
            }
```

## Тестирование

### 1. Интеграционные тесты

**Файл:** `backend/tests/test_integrated_pipeline.py`

```python
import pytest
import asyncio
from backend.app.services.nlp_v3_integrated_adapter import NLPv3IntegratedAdapter
from backend.app.services.nlp.core.integrated_pipeline import PipelineConfig


class TestIntegratedPipeline:
    
    @pytest.fixture
    def sample_text(self):
        return """
        Анна вошла в комнату, где сидел Борис.
        - Привет, - сказала она.
        - Здравствуй, Анна, - ответил Борис.
        Они долго разговаривали о будущем.
        Вечером Анна ушла домой, думая о разговоре.
        """
    
    @pytest.fixture
    def adapter(self):
        return NLPv3IntegratedAdapter(config_profile="minimal")
    
    @pytest.mark.asyncio
    async def test_comprehensive_analysis(self, adapter, sample_text):
        """Тест комплексного анализа"""
        
        result = await adapter.analyze_text_comprehensive(sample_text)
        
        assert 'characters' in result
        assert len(result['characters']) > 0
        assert 'processing_stats' in result
        
        # Проверяем, что хотя бы один анализатор сработал
        analysis_keys = [k for k in result.keys() if k.endswith('_analysis')]
        assert len(analysis_keys) > 0
    
    @pytest.mark.asyncio
    async def test_characters_only_analysis(self, adapter, sample_text):
        """Тест анализа только персонажей"""
        
        characters = await adapter.analyze_characters_only(sample_text)
        
        assert isinstance(characters, list)
        assert len(characters) > 0
        
        # Проверяем структуру персонажа
        char = characters[0]
        assert 'name' in char
        assert 'description' in char
    
    @pytest.mark.asyncio
    async def test_speech_attribution(self, adapter, sample_text):
        """Тест атрибуции речи"""
        
        result = await adapter.analyze_speech_attribution(sample_text)
        
        assert 'characters' in result
        assert len(result['characters']) > 0
        
        if result.get('speech_analysis'):
            assert 'speech_attributions' in result['speech_analysis']
    
    @pytest.mark.asyncio
    async def test_character_relationships(self, adapter, sample_text):
        """Тест анализа отношений"""
        
        # Переключаемся на профиль с включенным реляционным анализом
        adapter.switch_config_profile("comprehensive")
        
        result = await adapter.get_character_relationships(sample_text)
        
        assert 'characters' in result
        assert len(result['characters']) > 0
    
    def test_config_profile_switching(self, adapter):
        """Тест переключения профилей конфигурации"""
        
        # Получаем доступные профили
        profiles = adapter.get_available_profiles()
        assert len(profiles) > 0
        assert 'default' in profiles
        
        # Переключаемся на другой профиль
        success = adapter.switch_config_profile('fast')
        assert success
        
        # Проверяем текущую конфигурацию
        config = adapter.get_current_config()
        assert 'enabled_analyzers' in config
    
    @pytest.mark.asyncio
    async def test_cache_management(self, adapter):
        """Тест управления кэшем"""
        
        result = await adapter.clear_cache()
        assert 'cache_cleared' in result
    
    @pytest.mark.asyncio
    async def test_error_handling(self, adapter):
        """Тест обработки ошибок"""
        
        # Тест с пустым текстом
        result = await adapter.analyze_text_comprehensive("")
        assert 'characters' in result
        
        # Тест с некорректным текстом
        result = await adapter.analyze_text_comprehensive("   ")
        assert 'characters' in result


class TestPipelinePerformance:
    
    @pytest.mark.asyncio
    async def test_parallel_processing(self):
        """Тест параллельной обработки"""
        
        config = PipelineConfig(
            max_parallel_analyzers=3,
            enable_caching=False  # Отключаем кэш для чистого теста
        )
        
        adapter = NLPv3IntegratedAdapter()
        adapter.config = config
        
        text = "Анна говорит Борису: 'Привет!' Борис отвечает: 'Здравствуй, Анна!'"
        
        import time
        start_time = time.time()
        
        result = await adapter.analyze_text_comprehensive(text)
        
        processing_time = time.time() - start_time
        
        assert result['processing_stats']['total_time'] > 0
        assert processing_time < 60  # Должно завершиться за разумное время
    
    @pytest.mark.asyncio
    async def test_caching_effectiveness(self):
        """Тест эффективности кэширования"""
        
        adapter = NLPv3IntegratedAdapter(config_profile="default")
        text = "Анна и Борис разговаривают."
        
        # Первый запуск (без кэша)
        import time
        start_time = time.time()
        result1 = await adapter.analyze_text_comprehensive(text)
        first_run_time = time.time() - start_time
        
        # Второй запуск (с кэшем)
        start_time = time.time()
        result2 = await adapter.analyze_text_comprehensive(text)
        second_run_time = time.time() - start_time
        
        # Результаты должны быть одинаковыми
        assert len(result1['characters']) == len(result2['characters'])
        
        # Второй запуск должен быть быстрее (если кэш работает)
        if adapter.config.enable_caching:
            assert second_run_time < first_run_time
```

### 2. Нагрузочные тесты

**Файл:** `backend/tests/test_pipeline_performance.py`

```python
import pytest
import asyncio
import time
from backend.app.services.nlp_v3_integrated_adapter import NLPv3IntegratedAdapter


class TestPipelinePerformance:
    
    @pytest.fixture
    def large_text(self):
        """Большой текст для нагрузочного тестирования"""
        base_text = """
        Анна вошла в комнату, где сидел Борис. Они начали разговор о важных делах.
        - Что ты думаешь об этом? - спросила Анна.
        - Я считаю, что нужно действовать осторожно, - ответил Борис.
        Вера наблюдала за их разговором из соседней комнаты.
        """
        # Повторяем текст для увеличения размера
        return base_text * 50
    
    @pytest.mark.asyncio
    async def test_large_text_processing(self, large_text):
        """Тест обработки большого текста"""
        
        adapter = NLPv3IntegratedAdapter(config_profile="fast")
        
        start_time = time.time()
        result = await adapter.analyze_text_comprehensive(large_text)
        processing_time = time.time() - start_time
        
        assert len(result['characters']) > 0
        assert processing_time < 120  # Должно завершиться за 2 минуты
        assert result['processing_stats']['total_time'] > 0
    
    @pytest.mark.asyncio
    async def test_concurrent_requests(self):
        """Тест параллельных запросов"""
        
        adapter = NLPv3IntegratedAdapter(config_profile="fast")
        
        texts = [
            "Анна говорит с Борисом.",
            "Вера читает книгу.",
            "Петр работает в саду.",
            "Мария готовит обед.",
            "Иван играет на пианино."
        ]
        
        # Запускаем все запросы параллельно
        start_time = time.time()
        tasks = [adapter.analyze_characters_only(text) for text in texts]
        results = await asyncio.gather(*tasks)
        total_time = time.time() - start_time
        
        # Проверяем результаты
        assert len(results) == len(texts)
        for result in results:
            assert len(result) > 0
        
        # Параллельная обработка должна быть эффективной
        assert total_time < 30
    
    @pytest.mark.asyncio
    async def test_memory_usage(self):
        """Тест использования памяти"""
        
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        adapter = NLPv3IntegratedAdapter(config_profile="comprehensive")
        
        # Обрабатываем несколько текстов
        for i in range(10):
            text = f"Персонаж{i} говорит с Персонажем{i+1}. Они обсуждают важные вопросы." * 20
            await adapter.analyze_text_comprehensive(text)
        
        final_memory = process.memory_info().rss
        memory_increase = final_memory - initial_memory
        
        # Увеличение памяти не должно быть критическим (менее 100MB)
        assert memory_increase < 100 * 1024 * 1024
```

## Критерии успеха

### 1. Функциональные критерии

- ✅ **Интеграция всех анализаторов**: Все 5 анализаторов работают в едином пайплайне
- ✅ **Параллельная обработка**: Независимые анализаторы выполняются параллельно
- ✅ **Кэширование**: Результаты кэшируются и переиспользуются
- ✅ **Обработка ошибок**: Graceful degradation при сбоях отдельных анализаторов
- ✅ **Конфигурируемость**: Гибкая настройка через профили конфигурации

### 2. Производительные критерии

- **Время обработки**: Текст 10,000 символов обрабатывается за ≤ 60 секунд
- **Параллелизм**: Использование до 3-5 параллельных анализаторов
- **Кэш-эффективность**: Повторные запросы выполняются в 5-10 раз быстрее
- **Память**: Использование памяти не превышает 500MB для больших текстов

### 3. Качественные критерии

- **Надежность**: 99% успешных обработок без критических ошибок
- **Совместимость**: 100% совместимость с существующими форматами данных
- **Покрытие тестами**: ≥ 90% покрытие интеграционными тестами
- **Документация**: Полная документация API и примеры использования

## План развертывания

### Этап 1: Базовая интеграция (1 неделя)
1. Создание `IntegratedNLPPipeline` и базовых моделей
2. Реализация `CacheManager` и `ConfigManager`
3. Базовые интеграционные тесты

### Этап 2: Оптимизация производительности (1 неделя)
1. Реализация параллельной обработки
2. Оптимизация кэширования
3. Нагрузочное тестирование

### Этап 3: Адаптер и API (1 неделя)
1. Создание `NLPv3IntegratedAdapter`
2. Интеграция с существующей системой
3. Тестирование совместимости

### Этап 4: Финализация (1 неделя)
1. Полное тестирование системы
2. Документация и примеры
3. Подготовка к продакшену

## Заключение

Итерация 6 создает мощную интегрированную систему NLP v3, которая объединяет все разработанные анализаторы в единый высокопроизводительный пайплайн. Система обеспечивает:

**Ключевые достижения:**
- Полная интеграция всех 5 анализаторов NLP v3
- Оптимизированная параллельная обработка
- Эффективное кэширование результатов
- Гибкая конфигурационная система
- Надежная обработка ошибок
- Высокая производительность и масштабируемость

Система готова для использования в продакшене и обеспечивает все необходимые возможности для комплексного анализа литературных текстов.
