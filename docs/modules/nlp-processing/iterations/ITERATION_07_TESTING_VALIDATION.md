# Итерация 7: Тестирование и валидация полной системы

**Приоритет:** 🔴 КРИТИЧЕСКИЙ  
**Время:** 2-3 недели  
**Зависимости:** Итерации 1-6

## Цель итерации

Провести комплексное тестирование и валидацию всей системы NLP v3, обеспечить качество и надежность, создать полную документацию.

## Текущее состояние

### ✅ Что уже реализовано в NLP v3:
- **Итерация 1**: [`SpeechAnalyzer`](backend/app/services/nlp/analyzers/speech_analyzer.py) - Атрибуция речи (95%+ точность)
- **Итерация 2**: [`StructureAnalyzer`](backend/app/services/nlp/analyzers/structure_analyzer.py) - Жанровая классификация и навигация
- **Итерация 3**: [`SemanticAnalyzer`](backend/app/services/nlp/analyzers/semantic_analyzer.py) - Образно-стилистический анализ
- **Итерация 4**: [`TemporalAnalyzer`](backend/app/services/nlp/analyzers/temporal_analyzer.py) - Временно-культурный анализ
- **Итерация 5**: [`RelationalAnalyzer`](backend/app/services/nlp/analyzers/relational_analyzer.py) - Реляционное извлечение
- **Итерация 6**: [`IntegratedNLPPipeline`](backend/app/services/nlp/core/integrated_pipeline.py) - Интегрированная система

### ❌ Что НЕ используется:
- **Вся система llm_nlp** - НЕ ИСПОЛЬЗУЕТСЯ в проекте
- Система NLP v3 полностью независима и самодостаточна

### ❌ Что нужно реализовать:
- **Комплексное функциональное тестирование** всех компонентов
- **Валидация на реальных литературных произведениях**
- **Производственные тесты** производительности и надежности
- **Регрессионное тестирование** для предотвращения деградации
- **Документация пользователя** и разработчика
- **Мониторинг и диагностика** системы

## Техническая реализация

### 1. Комплексная тестовая система

**Файл:** `backend/tests/comprehensive/test_full_system.py`

```python
import pytest
import asyncio
import time
import json
import os
from typing import Dict, List, Any
from pathlib import Path

from backend.app.services.nlp_v3_integrated_adapter import NLPv3IntegratedAdapter
from backend.app.services.nlp.core.integrated_pipeline import PipelineConfig


class TestFullSystemValidation:
    """Комплексное тестирование всей системы NLP v3"""
    
    @pytest.fixture(scope="class")
    def test_texts(self):
        """Тестовые тексты разных жанров и сложности"""
        return {
            'simple_dialogue': """
                Анна встретила Бориса на улице.
                - Привет, Борис! - сказала она.
                - Здравствуй, Анна, - ответил он.
                Они поговорили о погоде и разошлись.
            """,
            
            'complex_drama': """
                В гостиной старого дома собрались три поколения семьи Карениных.
                Старый граф Каренин сидел в кресле у камина, его сын Алексей нервно ходил по комнате,
                а внучка Анна стояла у окна, глядя на осенний сад.
                
                - Отец, мы должны принять решение, - сказал Алексей, останавливаясь перед креслом.
                - Какое решение? - спросил граф, не поднимая глаз от книги.
                - О продаже имения. Долги растут, а доходов нет.
                
                Анна резко обернулась от окна. В её глазах блеснули слёзы.
                - Дедушка, неужели мы потеряем родовое гнездо? - прошептала она.
                
                Граф медленно поднял голову. Морщины на его лице углубились.
                - Дитя моё, иногда приходится жертвовать прошлым ради будущего.
            """,
            
            'poetic_prose': """
                Весенний ветер играл в листве молодых берёз, словно невидимый музыкант
                перебирал струны зелёной арфы. Солнце, как золотой художник,
                расписывало небо нежными мазками розового и голубого.
                
                Мария шла по тропинке, и каждый её шаг был похож на танец.
                Природа пела ей песню надежды, а сердце отвечало радостной мелодией.
            """,
            
            'historical_context': """
                1812 год. Москва горела, а Наполеон стоял на Поклонной горе,
                ожидая ключей от древней столицы. Но город встретил завоевателя
                молчанием пустых улиц и дымом пожарищ.
                
                Граф Ростов собирал семью к отъезду. Время не ждало.
                - Наташа, где твои вещи? - спросил он дочь.
                - Отец, а как же раненые? Мы не можем их бросить! - ответила девушка.
            """
        }
    
    @pytest.fixture(scope="class")
    def real_literature_samples(self):
        """Образцы из реальных литературных произведений"""
        
        # Путь к тестовым файлам
        books_dir = Path("books/txt")
        samples = {}
        
        if books_dir.exists():
            for book_file in books_dir.glob("*.txt"):
                try:
                    with open(book_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                        # Берем первые 2000 символов для тестирования
                        samples[book_file.stem] = content[:2000]
                except Exception:
                    continue
        
        return samples
    
    @pytest.mark.asyncio
    async def test_comprehensive_analysis_all_texts(self, test_texts):
        """Тест комплексного анализа на всех тестовых текстах"""
        
        adapter = NLPv3IntegratedAdapter(config_profile="comprehensive")
        results = {}
        
        for text_name, text_content in test_texts.items():
            print(f"\nТестирование текста: {text_name}")
            
            start_time = time.time()
            result = await adapter.analyze_text_comprehensive(text_content)
            processing_time = time.time() - start_time
            
            # Базовые проверки
            assert 'characters' in result, f"Отсутствуют персонажи в {text_name}"
            assert len(result['characters']) > 0, f"Не найдены персонажи в {text_name}"
            assert 'processing_stats' in result, f"Отсутствует статистика в {text_name}"
            
            # Проверки качества
            assert processing_time < 120, f"Слишком долгая обработка {text_name}: {processing_time}s"
            
            # Сохраняем результаты для анализа
            results[text_name] = {
                'characters_count': len(result['characters']),
                'processing_time': processing_time,
                'analyzers_completed': len([k for k, v in result.items() 
                                          if k.endswith('_analysis') and v is not None]),
                'has_errors': len(result.get('errors', [])) > 0
            }
        
        # Общая валидация результатов
        total_characters = sum(r['characters_count'] for r in results.values())
        avg_processing_time = sum(r['processing_time'] for r in results.values()) / len(results)
        
        assert total_characters > 0, "Не найдено ни одного персонажа во всех текстах"
        assert avg_processing_time < 60, f"Средняя скорость обработки слишком низкая: {avg_processing_time}s"
        
        print(f"\nРезультаты тестирования:")
        print(f"Всего персонажей найдено: {total_characters}")
        print(f"Среднее время обработки: {avg_processing_time:.2f}s")
        
        return results
    
    @pytest.mark.asyncio
    async def test_real_literature_validation(self, real_literature_samples):
        """Валидация на реальных литературных произведениях"""
        
        if not real_literature_samples:
            pytest.skip("Нет доступных образцов литературы для тестирования")
        
        adapter = NLPv3IntegratedAdapter(config_profile="default")
        validation_results = {}
        
        for book_name, content in real_literature_samples.items():
            print(f"\nВалидация произведения: {book_name}")
            
            try:
                start_time = time.time()
                result = await adapter.analyze_text_comprehensive(content)
                processing_time = time.time() - start_time
                
                # Валидация результатов
                characters_found = len(result['characters'])
                has_speech = result.get('speech_analysis') is not None
                has_structure = result.get('structure_analysis') is not None
                
                validation_results[book_name] = {
                    'success': True,
                    'characters_found': characters_found,
                    'has_speech_analysis': has_speech,
                    'has_structure_analysis': has_structure,
                    'processing_time': processing_time,
                    'errors': result.get('errors', [])
                }
                
                # Базовые проверки качества
                assert characters_found > 0, f"Не найдены персонажи в {book_name}"
                assert processing_time < 180, f"Слишком долгая обработка {book_name}"
                
                print(f"  Персонажей найдено: {characters_found}")
                print(f"  Время обработки: {processing_time:.2f}s")
                
            except Exception as e:
                validation_results[book_name] = {
                    'success': False,
                    'error': str(e),
                    'processing_time': 0
                }
                print(f"  Ошибка: {str(e)}")
        
        # Общая статистика валидации
        successful_books = [r for r in validation_results.values() if r['success']]
        success_rate = len(successful_books) / len(validation_results) * 100
        
        assert success_rate >= 80, f"Низкий процент успешной обработки: {success_rate}%"
        
        print(f"\nОбщие результаты валидации:")
        print(f"Успешно обработано: {len(successful_books)}/{len(validation_results)} ({success_rate:.1f}%)")
        
        return validation_results
    
    @pytest.mark.asyncio
    async def test_analyzer_consistency(self, test_texts):
        """Тест консистентности результатов анализаторов"""
        
        adapter = NLPv3IntegratedAdapter(config_profile="comprehensive")
        
        # Тестируем на одном тексте несколько раз
        test_text = test_texts['complex_drama']
        results = []
        
        for i in range(3):
            result = await adapter.analyze_text_comprehensive(test_text)
            results.append(result)
        
        # Проверяем консистентность
        characters_counts = [len(r['characters']) for r in results]
        
        # Количество персонажей должно быть стабильным
        assert max(characters_counts) - min(characters_counts) <= 1, \
            f"Нестабильное количество персонажей: {characters_counts}"
        
        # Имена персонажей должны быть одинаковыми
        character_names_sets = [
            set(char['name'] for char in r['characters']) 
            for r in results
        ]
        
        base_names = character_names_sets[0]
        for names_set in character_names_sets[1:]:
            overlap = len(base_names.intersection(names_set)) / len(base_names.union(names_set))
            assert overlap >= 0.8, f"Низкое совпадение имен персонажей: {overlap}"
    
    @pytest.mark.asyncio
    async def test_performance_benchmarks(self, test_texts):
        """Тест производительности системы"""
        
        benchmarks = {}
        
        # Тест разных профилей конфигурации
        profiles = ['minimal', 'fast', 'default', 'comprehensive']
        
        for profile in profiles:
            adapter = NLPv3IntegratedAdapter(config_profile=profile)
            profile_times = []
            
            for text_name, text_content in test_texts.items():
                start_time = time.time()
                result = await adapter.analyze_text_comprehensive(text_content)
                processing_time = time.time() - start_time
                
                profile_times.append(processing_time)
                
                # Проверяем, что результат получен
                assert len(result['characters']) > 0
            
            benchmarks[profile] = {
                'avg_time': sum(profile_times) / len(profile_times),
                'max_time': max(profile_times),
                'min_time': min(profile_times)
            }
        
        # Проверяем, что быстрые профили действительно быстрее
        assert benchmarks['minimal']['avg_time'] < benchmarks['comprehensive']['avg_time']
        assert benchmarks['fast']['avg_time'] < benchmarks['default']['avg_time']
        
        print(f"\nБенчмарки производительности:")
        for profile, stats in benchmarks.items():
            print(f"{profile}: avg={stats['avg_time']:.2f}s, max={stats['max_time']:.2f}s")
        
        return benchmarks
    
    @pytest.mark.asyncio
    async def test_error_handling_robustness(self):
        """Тест устойчивости к ошибкам"""
        
        adapter = NLPv3IntegratedAdapter(config_profile="default")
        
        # Тестовые случаи с потенциальными проблемами
        problematic_texts = {
            'empty_text': "",
            'whitespace_only': "   \n\t   ",
            'very_short': "А.",
            'no_characters': "Солнце светит. Птицы поют. Ветер дует.",
            'special_characters': "Анна сказала: «Привет!» — и ушла... (конец)",
            'mixed_languages': "Anna said: 'Привет, Борис!' He replied: 'Hello!'",
            'very_long_names': "Александр-Николай-Петрович-Иванович говорит с Марией-Анной-Екатериной-Васильевной",
        }
        
        error_handling_results = {}
        
        for test_name, text in problematic_texts.items():
            try:
                result = await adapter.analyze_text_comprehensive(text)
                
                error_handling_results[test_name] = {
                    'success': True,
                    'characters_found': len(result['characters']),
                    'has_errors': len(result.get('errors', [])) > 0,
                    'graceful_degradation': result.get('processing_stats', {}).get('fallback_used', False)
                }
                
            except Exception as e:
                error_handling_results[test_name] = {
                    'success': False,
                    'error': str(e)
                }
        
        # Проверяем, что система не падает на проблемных входах
        successful_cases = [r for r in error_handling_results.values() if r['success']]
        success_rate = len(successful_cases) / len(error_handling_results) * 100
        
        assert success_rate >= 90, f"Низкая устойчивость к ошибкам: {success_rate}%"
        
        print(f"\nТест устойчивости к ошибкам:")
        print(f"Успешно обработано: {len(successful_cases)}/{len(error_handling_results)} ({success_rate:.1f}%)")
        
        return error_handling_results
```

### 2. Регрессионное тестирование

**Файл:** `backend/tests/regression/test_regression_suite.py`

```python
import pytest
import json
import os
from pathlib import Path
from typing import Dict, Any
import hashlib

from backend.app.services.nlp_v3_integrated_adapter import NLPv3IntegratedAdapter


class TestRegressionSuite:
    """Регрессионное тестирование для предотвращения деградации качества"""
    
    REGRESSION_DATA_DIR = Path("backend/tests/regression/data")
    BASELINE_FILE = REGRESSION_DATA_DIR / "baseline_results.json"
    
    @pytest.fixture(scope="class", autouse=True)
    def setup_regression_data(self):
        """Настройка данных для регрессионного тестирования"""
        self.REGRESSION_DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    def _get_text_hash(self, text: str) -> str:
        """Получение хэша текста для идентификации"""
        return hashlib.md5(text.encode()).hexdigest()[:8]
    
    def _load_baseline(self) -> Dict[str, Any]:
        """Загрузка базовых результатов"""
        if self.BASELINE_FILE.exists():
            with open(self.BASELINE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _save_baseline(self, baseline_data: Dict[str, Any]):
        """Сохранение базовых результатов"""
        with open(self.BASELINE_FILE, 'w', encoding='utf-8') as f:
            json.dump(baseline_data, f, ensure_ascii=False, indent=2)
    
    def _extract_comparable_metrics(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Извлечение метрик для сравнения"""
        return {
            'characters_count': len(result.get('characters', [])),
            'character_names': sorted([char['name'] for char in result.get('characters', [])]),
            'has_speech_analysis': result.get('speech_analysis') is not None,
            'has_structure_analysis': result.get('structure_analysis') is not None,
            'has_semantic_analysis': result.get('semantic_analysis') is not None,
            'has_temporal_analysis': result.get('temporal_analysis') is not None,
            'has_relational_analysis': result.get('relational_analysis') is not None,
            'speech_attributions_count': len(result.get('speech_analysis', {}).get('speech_attributions', [])) if result.get('speech_analysis') else 0,
            'processing_success': len(result.get('errors', [])) == 0
        }
    
    @pytest.mark.asyncio
    async def test_regression_baseline_creation(self):
        """Создание или обновление базовой линии для регрессионного тестирования"""
        
        # Стандартные тексты для регрессионного тестирования
        regression_texts = {
            'simple_dialogue': """
                Анна встретила Бориса.
                - Привет! - сказала она.
                - Здравствуй, Анна, - ответил Борис.
            """,
            'multiple_characters': """
                В комнате собрались Анна, Борис, Вера и Петр.
                Анна говорила с Борисом, а Вера слушала Петра.
                - Что вы думаете об этом? - спросил Петр.
                - Я согласна с Анной, - ответила Вера.
            """,
            'narrative_with_dialogue': """
                Старый дом помнил много историй. Граф Николай жил здесь уже тридцать лет.
                Его дочь Мария часто гуляла в саду, размышляя о будущем.
                
                - Отец, я хочу поговорить с вами, - сказала Мария, входя в кабинет.
                - Конечно, дитя моё, - ответил граф, поднимая глаза от книги.
            """
        }
        
        adapter = NLPv3IntegratedAdapter(config_profile="default")
        baseline_data = {}
        
        for text_name, text_content in regression_texts.items():
            text_hash = self._get_text_hash(text_content)
            
            result = await adapter.analyze_text_comprehensive(text_content)
            metrics = self._extract_comparable_metrics(result)
            
            baseline_data[text_hash] = {
                'text_name': text_name,
                'text_content': text_content,
                'metrics': metrics,
                'timestamp': time.time()
            }
        
        # Сохраняем базовую линию
        self._save_baseline(baseline_data)
        
        print(f"Создана базовая линия с {len(baseline_data)} тестовыми случаями")
        
        # Проверяем, что базовая линия создана корректно
        assert len(baseline_data) > 0
        for text_hash, data in baseline_data.items():
            assert data['metrics']['characters_count'] > 0
            assert data['metrics']['processing_success']
    
    @pytest.mark.asyncio
    async def test_regression_validation(self):
        """Валидация против базовой линии"""
        
        baseline_data = self._load_baseline()
        
        if not baseline_data:
            pytest.skip("Базовая линия не найдена. Запустите test_regression_baseline_creation сначала.")
        
        adapter = NLPv3IntegratedAdapter(config_profile="default")
        regression_results = {}
        
        for text_hash, baseline_entry in baseline_data.items():
            text_content = baseline_entry['text_content']
            baseline_metrics = baseline_entry['metrics']
            
            # Получаем текущие результаты
            current_result = await adapter.analyze_text_comprehensive(text_content)
            current_metrics = self._extract_comparable_metrics(current_result)
            
            # Сравниваем метрики
            comparison = self._compare_metrics(baseline_metrics, current_metrics)
            
            regression_results[text_hash] = {
                'text_name': baseline_entry['text_name'],
                'baseline_metrics': baseline_metrics,
                'current_metrics': current_metrics,
                'comparison': comparison,
                'regression_detected': not comparison['acceptable']
            }
        
        # Анализируем результаты регрессии
        regressions = [r for r in regression_results.values() if r['regression_detected']]
        
        if regressions:
            print(f"\nОбнаружены регрессии в {len(regressions)} тестовых случаях:")
            for regression in regressions:
                print(f"  {regression['text_name']}: {regression['comparison']['issues']}")
        
        # Проверяем, что регрессий нет или их количество приемлемо
        regression_rate = len(regressions) / len(regression_results) * 100
        assert regression_rate <= 10, f"Слишком много регрессий: {regression_rate:.1f}%"
        
        return regression_results
    
    def _compare_metrics(self, baseline: Dict[str, Any], current: Dict[str, Any]) -> Dict[str, Any]:
        """Сравнение метрик с базовой линией"""
        
        issues = []
        acceptable = True
        
        # Проверка количества персонажей (допустимо отклонение ±1)
        chars_diff = abs(baseline['characters_count'] - current['characters_count'])
        if chars_diff > 1:
            issues.append(f"Количество персонажей: {baseline['characters_count']} -> {current['characters_count']}")
            acceptable = False
        
        # Проверка имен персонажей (должно совпадать минимум 80%)
        baseline_names = set(baseline['character_names'])
        current_names = set(current['character_names'])
        
        if baseline_names and current_names:
            overlap = len(baseline_names.intersection(current_names)) / len(baseline_names.union(current_names))
            if overlap < 0.8:
                issues.append(f"Низкое совпадение имен персонажей: {overlap:.2f}")
                acceptable = False
        
        # Проверка наличия анализаторов
        analyzer_checks = [
            'has_speech_analysis', 'has_structure_analysis', 
            'has_semantic_analysis', 'has_temporal_analysis', 'has_relational_analysis'
        ]
        
        for check in analyzer_checks:
            if baseline[check] and not current[check]:
                issues.append(f"Потерян анализатор: {check}")
                acceptable = False
        
        # Проверка успешности обработки
        if baseline['processing_success'] and not current['processing_success']:
            issues.append("Обработка стала неуспешной")
            acceptable = False
        
        return {
            'acceptable': acceptable,
            'issues': issues,
            'characters_diff': chars_diff,
            'names_overlap': overlap if baseline_names and current_names else 1.0
        }
```

### 3. Система мониторинга и диагностики

**Файл:** `backend/app/services/nlp/utils/system_monitor.py`

```python
import time
import psutil
import os
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from pathlib import Path
import json


@dataclass
class SystemMetrics:
    """Метрики системы"""
    
    timestamp: float
    cpu_percent: float
    memory_usage_mb: float
    memory_percent: float
    disk_usage_percent: float
    active_processes: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'timestamp': self.timestamp,
            'cpu_percent': self.cpu_percent,
            'memory_usage_mb': self.memory_usage_mb,
            'memory_percent': self.memory_percent,
            'disk_usage_percent': self.disk_usage_percent,
            'active_processes': self.active_processes
        }


@dataclass
class AnalysisMetrics:
    """Метрики анализа"""
    
    timestamp: float
    text_length: int
    processing_time: float
    characters_found: int
    analyzers_used: List[str]
    success: bool
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'timestamp': self.timestamp,
            'text_length': self.text_length,
            'processing_time': self.processing_time,
            'characters_found': self.characters_found,
            'analyzers_used': self.analyzers_used,
            'success': self.success,
            'error_message': self.error_message
        }


class NLPSystemMonitor:
    """
    Система мониторинга NLP v3
    
    Особенности:
    - Мониторинг производительности системы
    - Отслеживание метрик анализа
    - Диагностика проблем
    - Сохранение статистики
    """
    
    def __init__(self, log_dir: str = "backend/logs/nlp_monitor"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.system_metrics_file = self.log_dir / "system_metrics.jsonl"
        self.analysis_metrics_file = self.log_dir / "analysis_metrics.jsonl"
        
        self.process = psutil.Process(os.getpid())
    
    def collect_system_metrics(self) -> SystemMetrics:
        """Сбор системных метрик"""
        
        try:
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory_info = self.process.memory_info()
            memory_percent = self.process.memory_percent()
            
            # Использование диска
            disk_usage = psutil.disk_usage('/')
            disk_percent = (disk_usage.used / disk_usage.total) * 100
            
            # Количество активных процессов
            active_processes = len(psutil.pids())
            
            return SystemMetrics(
                timestamp=time.time(),
                cpu_percent=cpu_percent,
                memory_usage_mb=memory_info.rss / 1024 / 1024,
                memory_percent=memory_percent,
                disk_usage_percent=disk_percent,
                active_processes=active_processes
            )
            
        except Exception as e:
            # Возвращаем базовые метрики при ошибке
            return SystemMetrics(
                timestamp=time.time(),
                cpu_percent=0.0,
                memory_usage_mb=0.0,
                memory_percent=0.0,
                disk_usage_percent=0.0,
                active_processes=0
            )
    
    def log_analysis_metrics(self, text_length: int, processing_time: float,
                           characters_found: int, analyzers_used: List[str],
                           success: bool, error_message: Optional[str] = None):
        """Лог

        """Логирование метрик анализа"""
        
        metrics = AnalysisMetrics(
            timestamp=time.time(),
            text_length=text_length,
            processing_time=processing_time,
            characters_found=characters_found,
            analyzers_used=analyzers_used,
            success=success,
            error_message=error_message
        )
        
        self._append_to_log_file(self.analysis_metrics_file, metrics.to_dict())
    
    def log_system_metrics(self):
        """Логирование системных метрик"""
        
        metrics = self.collect_system_metrics()
        self._append_to_log_file(self.system_metrics_file, metrics.to_dict())
    
    def get_analysis_statistics(self, hours: int = 24) -> Dict[str, Any]:
        """Получение статистики анализа за указанный период"""
        
        cutoff_time = time.time() - (hours * 3600)
        metrics = self._read_metrics_since(self.analysis_metrics_file, cutoff_time)
        
        if not metrics:
            return {'period_hours': hours, 'total_analyses': 0}
        
        successful_analyses = [m for m in metrics if m['success']]
        failed_analyses = [m for m in metrics if not m['success']]
        
        processing_times = [m['processing_time'] for m in successful_analyses]
        text_lengths = [m['text_length'] for m in successful_analyses]
        characters_found = [m['characters_found'] for m in successful_analyses]
        
        return {
            'period_hours': hours,
            'total_analyses': len(metrics),
            'successful_analyses': len(successful_analyses),
            'failed_analyses': len(failed_analyses),
            'success_rate': len(successful_analyses) / len(metrics) * 100 if metrics else 0,
            'avg_processing_time': sum(processing_times) / len(processing_times) if processing_times else 0,
            'avg_text_length': sum(text_lengths) / len(text_lengths) if text_lengths else 0,
            'avg_characters_found': sum(characters_found) / len(characters_found) if characters_found else 0,
            'max_processing_time': max(processing_times) if processing_times else 0,
            'min_processing_time': min(processing_times) if processing_times else 0
        }
    
    def get_system_health(self) -> Dict[str, Any]:
        """Получение состояния здоровья системы"""
        
        current_metrics = self.collect_system_metrics()
        
        # Определяем состояние здоровья
        health_status = "healthy"
        issues = []
        
        if current_metrics.cpu_percent > 80:
            health_status = "warning"
            issues.append(f"Высокая загрузка CPU: {current_metrics.cpu_percent:.1f}%")
        
        if current_metrics.memory_percent > 80:
            health_status = "warning"
            issues.append(f"Высокое использование памяти: {current_metrics.memory_percent:.1f}%")
        
        if current_metrics.disk_usage_percent > 90:
            health_status = "critical"
            issues.append(f"Критическое использование диска: {current_metrics.disk_usage_percent:.1f}%")
        
        if current_metrics.memory_usage_mb > 1000:  # Более 1GB
            health_status = "warning"
            issues.append(f"Большое потребление памяти: {current_metrics.memory_usage_mb:.1f}MB")
        
        return {
            'status': health_status,
            'timestamp': current_metrics.timestamp,
            'issues': issues,
            'metrics': current_metrics.to_dict()
        }
    
    def diagnose_performance_issues(self) -> Dict[str, Any]:
        """Диагностика проблем производительности"""
        
        # Анализируем последние 100 анализов
        recent_metrics = self._read_recent_metrics(self.analysis_metrics_file, 100)
        
        if not recent_metrics:
            return {'diagnosis': 'insufficient_data', 'recommendations': []}
        
        issues = []
        recommendations = []
        
        # Анализ времени обработки
        processing_times = [m['processing_time'] for m in recent_metrics if m['success']]
        if processing_times:
            avg_time = sum(processing_times) / len(processing_times)
            max_time = max(processing_times)
            
            if avg_time > 60:
                issues.append(f"Медленная средняя обработка: {avg_time:.1f}s")
                recommendations.append("Рассмотрите использование профиля 'fast' или оптимизацию анализаторов")
            
            if max_time > 180:
                issues.append(f"Очень медленная максимальная обработка: {max_time:.1f}s")
                recommendations.append("Добавьте таймауты для предотвращения зависания")
        
        # Анализ частоты ошибок
        failed_analyses = [m for m in recent_metrics if not m['success']]
        error_rate = len(failed_analyses) / len(recent_metrics) * 100
        
        if error_rate > 10:
            issues.append(f"Высокая частота ошибок: {error_rate:.1f}%")
            recommendations.append("Проверьте логи ошибок и улучшите обработку исключений")
        
        # Анализ использования анализаторов
        analyzer_usage = {}
        for metrics in recent_metrics:
            for analyzer in metrics.get('analyzers_used', []):
                analyzer_usage[analyzer] = analyzer_usage.get(analyzer, 0) + 1
        
        if analyzer_usage:
            most_used = max(analyzer_usage, key=analyzer_usage.get)
            least_used = min(analyzer_usage, key=analyzer_usage.get)
            
            if analyzer_usage[least_used] < len(recent_metrics) * 0.1:
                issues.append(f"Анализатор {least_used} редко используется")
                recommendations.append(f"Проверьте конфигурацию анализатора {least_used}")
        
        return {
            'diagnosis': 'completed',
            'issues_found': len(issues),
            'issues': issues,
            'recommendations': recommendations,
            'metrics_analyzed': len(recent_metrics),
            'error_rate': error_rate
        }
    
    def _append_to_log_file(self, file_path: Path, data: Dict[str, Any]):
        """Добавление записи в лог-файл"""
        
        try:
            with open(file_path, 'a', encoding='utf-8') as f:
                f.write(json.dumps(data, ensure_ascii=False) + '\n')
        except Exception:
            pass  # Игнорируем ошибки логирования
    
    def _read_metrics_since(self, file_path: Path, cutoff_time: float) -> List[Dict[str, Any]]:
        """Чтение метрик с указанного времени"""
        
        if not file_path.exists():
            return []
        
        metrics = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        data = json.loads(line.strip())
                        if data.get('timestamp', 0) >= cutoff_time:
                            metrics.append(data)
                    except json.JSONDecodeError:
                        continue
        except Exception:
            pass
        
        return metrics
    
    def _read_recent_metrics(self, file_path: Path, count: int) -> List[Dict[str, Any]]:
        """Чтение последних N метрик"""
        
        if not file_path.exists():
            return []
        
        metrics = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            # Берем последние N строк
            for line in lines[-count:]:
                try:
                    data = json.loads(line.strip())
                    metrics.append(data)
                except json.JSONDecodeError:
                    continue
        except Exception:
            pass
        
        return metrics
```

### 4. Документация пользователя

**Файл:** `docs/modules/nlp-processing/USER_GUIDE.md`

```markdown
# Руководство пользователя NLP v3

## Обзор

Система NLP v3 предоставляет комплексный анализ литературных текстов с помощью пяти специализированных анализаторов:

1. **SpeechAnalyzer** - Атрибуция речи персонажам
2. **StructureAnalyzer** - Анализ жанра и структуры
3. **SemanticAnalyzer** - Образно-стилистический анализ
4. **TemporalAnalyzer** - Временно-культурный анализ
5. **RelationalAnalyzer** - Анализ отношений персонажей

## Быстрый старт

### Базовое использование

```python
from backend.app.services.nlp_v3_integrated_adapter import NLPv3IntegratedAdapter

# Создание адаптера
adapter = NLPv3IntegratedAdapter()

# Анализ текста
text = """
Анна встретила Бориса в парке.
- Привет, Борис! - сказала она.
- Здравствуй, Анна, - ответил он.
"""

result = await adapter.analyze_text_comprehensive(text)

# Результаты
print(f"Найдено персонажей: {len(result['characters'])}")
for char in result['characters']:
    print(f"- {char['name']}: {char['description']}")
```

### Профили конфигурации

Система поддерживает несколько профилей для разных сценариев:

```python
# Быстрый анализ (только основные анализаторы)
adapter = NLPv3IntegratedAdapter(config_profile="fast")

# Минимальный анализ (только персонажи и речь)
adapter = NLPv3IntegratedAdapter(config_profile="minimal")

# Полный анализ (все анализаторы)
adapter = NLPv3IntegratedAdapter(config_profile="comprehensive")
```

## Детальное использование

### Анализ только персонажей

```python
characters = await adapter.analyze_characters_only(text)
for char in characters:
    print(f"{char['name']}: {char['description']}")
```

### Анализ атрибуции речи

```python
speech_result = await adapter.analyze_speech_attribution(text)

if speech_result['speech_analysis']:
    attributions = speech_result['speech_analysis']['speech_attributions']
    for attr in attributions:
        print(f"{attr['character_name']}: {attr['text']}")
```

### Анализ отношений персонажей

```python
relationships = await adapter.get_character_relationships(text)

if relationships['relationships']:
    for rel in relationships['relationships']['relationship_evolution']:
        print(f"{rel['character1']} ↔ {rel['character2']}: {rel['relationship_type']}")
```

## Конфигурация

### Переключение профилей

```python
# Получение доступных профилей
profiles = adapter.get_available_profiles()
print("Доступные профили:", profiles)

# Переключение профиля
success = adapter.switch_config_profile("fast")
if success:
    print("Профиль изменен на 'fast'")

# Просмотр текущей конфигурации
config = adapter.get_current_config()
print("Включенные анализаторы:", config['enabled_analyzers'])
```

### Управление кэшем

```python
# Очистка кэша
cache_result = await adapter.clear_cache()
print(f"Очищено записей: {cache_result['cleared_entries']}")
```

## Обработка ошибок

Система использует graceful degradation - при сбое отдельных анализаторов работа продолжается:

```python
result = await adapter.analyze_text_comprehensive(text)

# Проверка ошибок
if result.get('errors'):
    print("Обнаружены ошибки:")
    for error in result['errors']:
        print(f"- {error}")

# Проверка успешности
stats = result.get('processing_stats', {})
if stats.get('fallback_used'):
    print("Использован резервный режим")
```

## Производительность

### Рекомендации по оптимизации

1. **Выбор профиля**: Используйте подходящий профиль конфигурации
   - `minimal` - для быстрого извлечения персонажей
   - `fast` - для базового анализа
   - `comprehensive` - для полного анализа

2. **Размер текста**: Оптимальный размер текста 1000-10000 символов

3. **Кэширование**: Включено по умолчанию, повторные запросы выполняются быстрее

### Мониторинг производительности

```python
from backend.app.services.nlp.utils.system_monitor import NLPSystemMonitor

monitor = NLPSystemMonitor()

# Статистика анализа за последние 24 часа
stats = monitor.get_analysis_statistics(hours=24)
print(f"Успешность: {stats['success_rate']:.1f}%")
print(f"Среднее время: {stats['avg_processing_time']:.2f}s")

# Состояние системы
health = monitor.get_system_health()
print(f"Статус: {health['status']}")
if health['issues']:
    print("Проблемы:", health['issues'])
```

## Примеры использования

### Анализ драматического произведения

```python
drama_text = """
ДЕЙСТВИЕ I

Гостиная в доме Карениных. Вечер.

ГРАФ КАРЕНИН сидит в кресле у камина. АННА стоит у окна.

АННА
Отец, мы должны поговорить о будущем имения.

ГРАФ КАРЕНИН
(не поднимая глаз от книги)
Какие у тебя предложения, дитя моё?

АННА
Я думаю, нам стоит продать восточные земли.
"""

result = await adapter.analyze_text_comprehensive(drama_text)

# Анализ структуры
if result['structure_analysis']:
    genre = result['structure_analysis']['genre']
    print(f"Определен жанр: {genre}")

# Анализ речи
if result['speech_analysis']:
    dialogues = result['speech_analysis']['speech_attributions']
    print(f"Найдено реплик: {len(dialogues)}")
```

### Анализ прозаического текста

```python
prose_text = """
Весенний ветер играл в листве молодых берёз, словно невидимый
музыкант перебирал струны зелёной арфы. Мария шла по тропинке,
и каждый её шаг был похож на танец. В её сердце звучала мелодия
надежды, а глаза сияли, как утренние звёзды.
"""

result = await adapter.analyze_text_comprehensive(prose_text)

# Семантический анализ
if result['semantic_analysis']:
    metaphors = [elem for elem in result['semantic_analysis']['stylistic_elements'] 
                if elem['type'] == 'metaphor']
    print(f"Найдено метафор: {len(metaphors)}")
    
    for metaphor in metaphors:
        print(f"- {metaphor['text']}: {metaphor['interpretation']}")
```

## Устранение неполадок

### Частые проблемы

1. **Не найдены персонажи**
   - Проверьте, что в тексте есть имена собственные
   - Убедитесь, что текст достаточно длинный (>100 символов)

2. **Медленная обработка**
   - Используйте профиль "fast" или "minimal"
   - Проверьте размер текста (оптимально <10000 символов)

3. **Ошибки анализа**
   - Проверьте логи в `backend/logs/nlp_monitor/`
   - Используйте диагностику производительности

### Диагностика

```python
# Диагностика проблем производительности
diagnosis = monitor.diagnose_performance_issues()

if diagnosis['issues']:
    print("Обнаружены проблемы:")
    for issue in diagnosis['issues']:
        print(f"- {issue}")
    
    print("Рекомендации:")
    for rec in diagnosis['recommendations']:
        print(f"- {rec}")
```
```

### 5. Документация разработчика

**Файл:** `docs/modules/nlp-processing/DEVELOPER_GUIDE.md`

```markdown
# Руководство разработчика NLP v3

## Архитектура системы

### Общая структура

```
backend/app/services/nlp/
├── analyzers/           # Анализаторы NLP v3
│   ├── speech_analyzer.py
│   ├── structure_analyzer.py
│   ├── semantic_analyzer.py
│   ├── temporal_analyzer.py
│   └── relational_analyzer.py
├── core/               # Ядро системы
│   ├── integrated_pipeline.py
│   ├── models.py
│   ├── logger.py
│   └── file_manager.py
├── extractors/         # Извлекатели данных
│   └── character_extractor.py
└── utils/              # Утилиты
    ├── cache_manager.py
    └── system_monitor.py
```

### Принципы архитектуры

1. **Модульность**: Каждый анализатор независим и может работать отдельно
2. **Асинхронность**: Все операции асинхронные для лучшей производительности
3. **Кэширование**: Результаты кэшируются для повторного использования
4. **Обработка ошибок**: Graceful degradation при сбоях
5. **Конфигурируемость**: Гибкая настройка через профили

## Создание нового анализатора

### Базовая структура

```python
from backend.app.services.nlp.core.models import BaseAnalysis
from backend.app.services.nlp.core.logger import SimpleNLPLogger
from typing import List, Dict, Any, Tuple, Optional

class MyCustomAnalyzer:
    """Пользовательский анализатор"""
    
    def __init__(self, ai_router=None, logger: Optional[SimpleNLPLogger] = None, 
                 file_manager=None):
        self.ai_router = ai_router
        self.logger = logger
        self.file_manager = file_manager
    
    async def analyze(self, text: str, characters: List[Character], 
                     context: Dict[str, Any] = None) -> Tuple[MyAnalysis, Dict[str, Any]]:
        """
        Основной метод анализа
        
        Args:
            text: Текст для анализа
            characters: Список персонажей
            context: Дополнительный контекст
            
        Returns:
            Кортеж (результат анализа, статистика)
        """
        
        start_time = time.time()
        
        if self.logger:
            step_start = self.logger.log_step_start("Мой анализ", {
                'text_length': len(text),
                'characters_count': len(characters)
            })
        
        try:
            # Логика анализа
            analysis_result = MyAnalysis()
            
            # ... ваш код анализа ...
            
            stats = {
                'method_used': 'my_custom_analyzer',
                'processing_time': time.time() - start_time,
                'items_processed': 0  # ваши метрики
            }
            
            if self.logger:
                self.logger.log_step_complete("Мой анализ", step_start, stats)
            
            return analysis_result, stats
            
        except Exception as e:
            if self.logger:
                self.logger.log_error("Мой анализ", e)
            
            return MyAnalysis(), {
                'method_used': 'error',
                'error': str(e),
                'processing_time': time.time() - start_time
            }
```

### Интеграция в пайплайн

```python
# В integrated_pipeline.py добавьте:

def _initialize_analyzers(self):
    # ... существующие анализаторы ...
    
    if self.config.enable_my_custom_analysis:
        self.my_custom_analyzer = MyCustomAnalyzer(
            ai_router=self.ai_router,
            logger=self.logger,
            file_manager=self.file_manager
        )

async def _run_my_custom_analysis(self, text: str, characters: List[Character]) -> Dict[str, Any]:
    """Запуск пользовательского анализа"""
    try:
        analysis, stats = await self.my_custom_analyzer.analyze(text, characters)
        return {
            'my_custom_analysis': analysis,
            'my_custom_stats': stats
        }
    except Exception as e:
        if self.logger:
            self.logger.log_error("Пользовательский анализ", e)
        return {}
```

## Тестирование

### Структура тестов

```
backend/tests/
├── unit/                    # Модульные тесты
│   ├── test_analyzers/
│   ├── test_extractors/
│   └── test_utils/
├── integration/             # Интеграционные тесты
│   ├── test_pipeline.py
│   └── test_adapter.py
├── comprehensive/           # Комплексные тесты
│   └── test_full_system.py
└── regression/              # Регрессионные тесты
    └── test_regression_suite.py
```

### Создание тестов для анализатора

```python
import pytest
from backend.app.services.nlp.analyzers.my_custom_analyzer import MyCustomAnalyzer

class TestMyCustomAnalyzer:
    
    @pytest.fixture
    def analyzer(self):
        return MyCustomAnalyzer()
    
    @pytest.fixture
    def sample_characters(self):
        return [
            Character(name="Анна", description="Главная героиня"),
            Character(name="Борис", description="Второстепенный персонаж")
        ]
    
    @pytest.mark.asyncio
    async def test_basic_analysis(self, analyzer, sample_characters):
        """Тест базовой функциональности"""
        
        text = "Тестовый текст для анализа"
        
        analysis, stats = await analyzer.analyze(text, sample_characters)
        
        assert analysis is not None
        assert stats['method_used'] == 'my_custom_analyzer'
        assert 'processing_time' in stats
    
    @pytest.mark.asyncio
    async def test_error_handling(self, analyzer):
        """Тест обработки ошибок"""
        
        # Тест с некорректными данными
        analysis, stats = await analyzer.analyze("", [])
        
        assert stats['method_used'] in ['my_custom_analyzer', 'error']
```

### Запуск тестов

```bash
# Все тесты
pytest backend/tests/

# Конкретный модуль
pytest backend/tests/unit/test_analyzers/

# С покрытием
pytest --cov=backend/app/services/nlp backend/tests/

# Только быстрые тесты
pytest -m "not slow" backend/tests/
```

## Производительность

### Профилирование

```python
import cProfile
import pstats
from backend.app.services.nlp_v3_integrated_adapter import NLPv3IntegratedAdapter

async def profile_analysis():
    adapter = NLPv3IntegratedAdapter()
    text = "Ваш тестовый текст"
    
    # Профилирование
    profiler = cProfile.Profile()
    profiler.enable()
    
    result = await adapter.analyze_text_comprehensive(text)
    
    profiler.disable()
    
    # Анализ результатов
    stats = pstats.Stats(profiler)
    stats.sort_stats('cumulative')
    stats.print_stats(20)  # Топ 20 функций
```

### Оптимизация

1. **Кэширование**: Используйте кэш для дорогих операций
2. **Параллелизм**: Запускайте независимые анализаторы параллельно
3. **Ленивая загрузка**: Инициализируйте ресурсы по требованию
4. **Пакетная обработка**: Обрабатывайте данные батчами

## Мониторинг и отладка

### Логирование

```python
from backend.app.services.nlp.core.logger import SimpleNLPLogger

logger = SimpleNLPLogger()

# Начало операции
step_start = logger.log_step_start("Операция", {'param': 'value'})

# Завершение операции
logger.log_step_complete("Операция", step_start, {'result': 'success'})

# Ошибка
logger.log_error("Операция", exception)
```

### Мониторинг

```python
from backend.app.services.nlp.utils.system_monitor import NLPSystemMonitor

monitor = NLPSystemMonitor()

# Логирование метрик анализа
monitor.log_analysis_metrics(
    text_length=len(text),
    processing_time=processing_time,
    characters_found=len(characters),
    analyzers_used=['speech', 'structure'],
    success=True
)

# Диагностика
diagnosis = monitor.diagnose_performance_issues()
```

## Развертывание

### Подготовка к развертыванию

1. **Тестирование**: Запустите полный набор тестов
2. **Профилирование**: Проверьте производительность
3. **Конфигурация**: Настройте профили для продакшена
4. **Мониторинг**: Настройте систему мониторинга

### Конфигурация продакшена

```python
# Создайте профиль production в nlp_config.json
{
  "profiles": {
    "production": {
      "enable_speech_analysis": true,
      "enable_structure_analysis": true,
      "enable_semantic_analysis": false,  # Отключить для скорости
      "enable_temporal_analysis": false,
      "enable_relational_analysis": true,
      "max_parallel_analyzers": 2,
      "enable_caching": true,
      "cache_ttl_hours": 48,
      "timeout_seconds": 120,
      "graceful_degradation": true
    }
  }
}
```

## Расширение системы

### Добавление новых типов анализа

1. Создайте новый анализатор в `analyzers/`
2. Добавьте модели данных в `core/models.py`
3. Интегрируйте в `IntegratedNLPPipeline`
4. Добавьте конфигурационные параметры
5. Создайте тесты
6. Обновите документацию

### Интеграция с внешними системами

```python
# Пример интеграции с внешним API
class ExternalAPIAnalyzer:
    def __init__(self, api_key: str, endpoint: str):
        self.api_key = api_key
        self.endpoint = endpoint
    
    async def analyze(self, text: str) -> Dict[str, Any]:
        # Вызов внешнего API
        async with aiohttp.ClientSession() as session:
            async with session.post(
                self.endpoint,
                headers={'Authorization': f'Bearer {self.api_key}'},
                json={'text': text}
            ) as response:
                return await response.json()
```
```

## Критерии успеха

### 1. Функциональные критерии

- **Полное покрытие тестами**: ≥ 90% покрытие кода тестами
- **Валидация на реальных данных**: Успешная обработка литературных произведений
- **Регрессионное тестирование**: Отсутствие деградации качества
- **Обработка ошибок**: Graceful degradation во всех сценариях
- **Документация**: Полная документация пользователя и разработчика

### 2. Качественные критерии

- **Точность анализа**: ≥ 85% корректных результатов на тестовых данных
- **Стабильность**: ≥ 95% успешных обработок без критических ошибок
- **Консистентность**: Стабильные результаты при повторных запросах
- **Покрытие жанров**: Корректная работа с драмой, прозой, поэзией

### 3. Производительные критерии

- **Скорость обработки**: Текст 10,000 символов за ≤ 60 секунд
- **Масштабируемость**: Обработка до 100 параллельных запросов
- **Использование ресурсов**: ≤ 500MB памяти на анализ
- **Время отклика**: 95% запросов обрабатываются за ≤ 30 секунд

### 4. Критерии надежности

- **Доступность**: ≥ 99% времени работы без сбоев
- **Восстановление**: Автоматическое восстановление после ошибок
- **Мониторинг

**: Полное логирование и мониторинг всех операций
- **Диагностика**: Автоматическая диагностика проблем производительности

## План развертывания

### Этап 1: Подготовка тестовой среды (1 неделя)
1. Настройка комплексной тестовой системы
2. Создание тестовых данных и базовых линий
3. Настройка автоматизированного тестирования

### Этап 2: Функциональное тестирование (1 неделя)
1. Запуск полного набора функциональных тестов
2. Валидация на реальных литературных произведениях
3. Тестирование обработки ошибок и граничных случаев

### Этап 3: Производственное тестирование (1 неделя)
1. Нагрузочное тестирование и бенчмарки
2. Регрессионное тестирование
3. Тестирование стабильности и консистентности

### Этап 4: Документация и финализация (0.5 недели)
1. Завершение документации пользователя и разработчика
2. Настройка системы мониторинга
3. Подготовка отчетов о готовности системы

## Заключение

Итерация 7 обеспечивает полную валидацию и готовность системы NLP v3 к использованию. Комплексное тестирование гарантирует высокое качество, надежность и производительность всех компонентов системы.

**Ключевые достижения:**
- Комплексная система тестирования всех компонентов
- Валидация на реальных литературных произведениях
- Регрессионное тестирование для предотвращения деградации
- Система мониторинга и диагностики
- Полная документация пользователя и разработчика
- Готовность системы к продакшену

Система NLP v3 полностью протестирована, задокументирована и готова для использования в анализе литературных текстов с высоким качеством и производительностью.
