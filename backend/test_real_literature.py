#!/usr/bin/env python3
"""
Скрипт тестирования NLP v3 анализаторов на реальных литературных произведениях

Этот скрипт выполняет полное тестирование системы анализаторов NLP v3
на реальных произведениях из папки books/, включая:
- "Дядя Ваня" А.П. Чехова
- Другие доступные произведения

Результаты сохраняются в logs/ с детальной статистикой производительности.

Автор: NLP v3 Team
Дата: 01.08.2025
Версия: 1.0
"""

import os
import sys
import time
import json
import traceback
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging

# Добавляем путь к модулям проекта
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

try:
    from app.services.nlp.core.pipeline import NLPv3Pipeline
    from app.services.nlp.core.models import NLPv3Result
    from app.parsers.txt_parser import TxtParser
except ImportError as e:
    print(f"❌ Ошибка импорта модулей NLP v3: {e}")
    print("Убедитесь, что вы находитесь в директории backend/ и все модули доступны")
    sys.exit(1)


class LiteratureTestRunner:
    """Класс для тестирования анализаторов на реальных литературных произведениях"""
    
    def __init__(self):
        self.books_dir = Path("../books/txt")
        self.logs_dir = Path("logs")
        self.results_dir = self.logs_dir / "literature_tests"
        
        # Создаем директории для логов
        self.logs_dir.mkdir(exist_ok=True)
        self.results_dir.mkdir(exist_ok=True)
        
        # Инициализация pipeline
        self.pipeline = None
        self.session_id = f"literature_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Настройка логирования
        self.setup_logging()
        
        # Статистика тестирования
        self.test_stats = {
            'total_books': 0,
            'successful_tests': 0,
            'failed_tests': 0,
            'total_processing_time': 0.0,
            'total_characters_processed': 0,
            'total_words_processed': 0,
            'results': []
        }
    
    def setup_logging(self):
        """Настройка системы логирования"""
        log_file = self.logs_dir / f"literature_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Инициализация тестирования литературных произведений")
        self.logger.info(f"Session ID: {self.session_id}")
    
    def print_header(self):
        """Печать заголовка тестирования"""
        print("=" * 80)
        print("📚 ТЕСТИРОВАНИЕ NLP v3 НА РЕАЛЬНЫХ ЛИТЕРАТУРНЫХ ПРОИЗВЕДЕНИЯХ")
        print("=" * 80)
        print()
        print("Этот скрипт выполнит полный анализ доступных произведений:")
        print("• Извлечение персонажей")
        print("• Атрибуция речи (SpeechAnalyzer)")
        print("• Анализ поведения (BehaviorAnalyzer)")
        print("• Анализ эмоций (EmotionAnalyzer)")
        print("• Структурный анализ (StructureAnalyzer)")
        print()
        print(f"📁 Директория с книгами: {self.books_dir}")
        print(f"📝 Результаты будут сохранены в: {self.results_dir}")
        print()
    
    def discover_books(self) -> List[Path]:
        """Поиск доступных книг для тестирования"""
        if not self.books_dir.exists():
            self.logger.error(f"Директория с книгами не найдена: {self.books_dir}")
            return []
        
        books = list(self.books_dir.glob("*.txt"))
        self.logger.info(f"Найдено книг для тестирования: {len(books)}")
        
        for book in books:
            self.logger.info(f"  📖 {book.name}")
        
        return books
    
    def initialize_pipeline(self) -> bool:
        """Инициализация NLP v3 Pipeline"""
        try:
            self.logger.info("🔧 Инициализация NLP v3 Pipeline...")
            # Создаем логгер и файл-менеджер для pipeline
            from app.services.nlp.core.logger import SimpleNLPLogger
            from app.services.nlp.core.file_manager import FileManager
            
            nlp_logger = SimpleNLPLogger(self.session_id)
            file_manager = FileManager(self.session_id)
            
            self.pipeline = NLPv3Pipeline(
                logger=nlp_logger,
                file_manager=file_manager
            )
            
            # Проверяем capabilities
            capabilities = self.pipeline.get_capabilities()
            self.logger.info(f"✅ Pipeline инициализирован")
            self.logger.info(f"📊 Доступные анализаторы: {len(capabilities.get('analyzers', {}))}")
            
            for analyzer_name, caps in capabilities.get('analyzers', {}).items():
                status = "✅ ГОТОВ" if caps.get('ready', False) else "⚠️ НЕ ГОТОВ"
                self.logger.info(f"   • {analyzer_name}: {status}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Ошибка инициализации pipeline: {e}")
            self.logger.error(traceback.format_exc())
            return False
    
    def load_book(self, book_path: Path) -> Optional[Dict[str, Any]]:
        """Загрузка и парсинг книги"""
        try:
            self.logger.info(f"📖 Загрузка книги: {book_path.name}")
            
            # Используем TxtParser для загрузки
            parser = TxtParser()
            result = parser.parse_file(str(book_path))
            
            if not result['success']:
                self.logger.error(f"❌ Ошибка парсинга {book_path.name}: {result['error']}")
                return None
            
            book_data = {
                'title': book_path.stem,
                'path': str(book_path),
                'content': result['content'],
                'metadata': result['metadata'],
                'char_count': len(result['content']),
                'word_count': len(result['content'].split()),
                'line_count': len(result['content'].splitlines())
            }
            
            self.logger.info(f"✅ Книга загружена: {book_data['char_count']} символов, {book_data['word_count']} слов")
            return book_data
            
        except Exception as e:
            self.logger.error(f"❌ Ошибка загрузки {book_path.name}: {e}")
            return None
    
    def analyze_book(self, book_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Полный анализ книги через NLP v3 Pipeline"""
        try:
            title = book_data['title']
            content = book_data['content']
            
            self.logger.info(f"🔍 Начало анализа: {title}")
            start_time = time.time()
            
            # Запускаем полный анализ (асинхронно)
            import asyncio
            result = asyncio.run(self.pipeline.process(
                text=content,
                session_id=self.session_id
            ))
            
            processing_time = time.time() - start_time
            
            if not result:
                self.logger.error(f"❌ Анализ {title} вернул пустой результат")
                return None
            
            # Собираем статистику анализа
            analysis_stats = {
                'title': title,
                'processing_time': processing_time,
                'char_count': book_data['char_count'],
                'word_count': book_data['word_count'],
                'line_count': book_data['line_count'],
                'characters_found': len(result.characters) if result.characters else 0,
                'speech_attributions': len(result.speech_analysis.attributions) if result.speech_analysis else 0,
                'behavior_patterns': len(result.behavior_analysis.patterns) if result.behavior_analysis else 0,
                'emotions_detected': len(result.emotion_analysis.emotions) if result.emotion_analysis else 0,
                'structure_segments': len(result.structure_analysis.segments) if result.structure_analysis else 0,
                'performance_metrics': {
                    'chars_per_second': book_data['char_count'] / processing_time if processing_time > 0 else 0,
                    'words_per_second': book_data['word_count'] / processing_time if processing_time > 0 else 0
                }
            }
            
            self.logger.info(f"✅ Анализ {title} завершен за {processing_time:.2f} сек")
            self.logger.info(f"   📊 Персонажи: {analysis_stats['characters_found']}")
            self.logger.info(f"   💬 Атрибуции речи: {analysis_stats['speech_attributions']}")
            self.logger.info(f"   🎭 Поведенческие паттерны: {analysis_stats['behavior_patterns']}")
            self.logger.info(f"   😊 Эмоции: {analysis_stats['emotions_detected']}")
            self.logger.info(f"   📝 Структурные сегменты: {analysis_stats['structure_segments']}")
            self.logger.info(f"   ⚡ Производительность: {analysis_stats['performance_metrics']['chars_per_second']:.0f} симв/сек")
            
            # Сохраняем полные результаты анализа
            full_result = {
                'metadata': book_data,
                'analysis_stats': analysis_stats,
                'nlp_result': self._serialize_nlp_result(result)
            }
            
            return full_result
            
        except Exception as e:
            self.logger.error(f"❌ Ошибка анализа {book_data['title']}: {e}")
            self.logger.error(traceback.format_exc())
            return None
    
    def _serialize_nlp_result(self, result: NLPv3Result) -> Dict[str, Any]:
        """Сериализация результата NLP анализа для сохранения"""
        try:
            serialized = {
                'characters': [
                    {
                        'id': char.id,
                        'name': char.name,
                        'aliases': char.aliases,
                        'gender': char.gender,
                        'role': char.role,
                        'mentions': char.mentions,
                        'first_mention_pos': char.first_mention_pos
                    }
                    for char in (result.characters or [])
                ],
                'speech_analysis': {
                    'attributions': [
                        {
                            'character_name': attr.character_name,
                            'text': attr.text,
                            'position': attr.position,
                            'confidence': attr.confidence,
                            'speech_type': attr.speech_type
                        }
                        for attr in (result.speech_analysis.attributions if result.speech_analysis else [])
                    ]
                } if result.speech_analysis else None,
                'behavior_analysis': {
                    'patterns': [
                        {
                            'character_name': pattern.character_name,
                            'behavior_type': pattern.behavior_type,
                            'description': pattern.description,
                            'confidence': pattern.confidence,
                            'position': pattern.position
                        }
                        for pattern in (result.behavior_analysis.patterns if result.behavior_analysis else [])
                    ]
                } if result.behavior_analysis else None,
                'emotion_analysis': {
                    'emotions': [
                        {
                            'character_name': emotion.character_name,
                            'emotion_type': emotion.emotion_type,
                            'intensity': emotion.intensity,
                            'confidence': emotion.confidence,
                            'context': emotion.context
                        }
                        for emotion in (result.emotion_analysis.emotions if result.emotion_analysis else [])
                    ]
                } if result.emotion_analysis else None,
                'structure_analysis': {
                    'work_type': result.structure_analysis.work_type if result.structure_analysis else None,
                    'segments': [
                        {
                            'segment_type': seg.segment_type,
                            'title': seg.title,
                            'start_pos': seg.start_pos,
                            'end_pos': seg.end_pos,
                            'themes': seg.themes
                        }
                        for seg in (result.structure_analysis.segments if result.structure_analysis else [])
                    ]
                } if result.structure_analysis else None
            }
            
            return serialized
            
        except Exception as e:
            self.logger.error(f"Ошибка сериализации результата: {e}")
            return {}
    
    def save_results(self, book_result: Dict[str, Any]):
        """Сохранение результатов анализа книги"""
        try:
            title = book_result['metadata']['title']
            filename = f"{title}_{self.session_id}.json"
            filepath = self.results_dir / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(book_result, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"💾 Результаты сохранены: {filepath}")
            
        except Exception as e:
            self.logger.error(f"❌ Ошибка сохранения результатов: {e}")
    
    def test_dyadya_vanya(self) -> bool:
        """Специальное тестирование на 'Дядя Ваня'"""
        dyadya_vanya_path = self.books_dir / "dyadya-vanya.txt"
        
        if not dyadya_vanya_path.exists():
            self.logger.error(f"❌ Файл 'Дядя Ваня' не найден: {dyadya_vanya_path}")
            return False
        
        self.logger.info("🎭 Специальное тестирование на 'Дядя Ваня' А.П. Чехова")
        print("\n" + "="*60)
        print("🎭 СПЕЦИАЛЬНОЕ ТЕСТИРОВАНИЕ: ДЯДЯ ВАНЯ")
        print("="*60)
        
        # Загружаем и анализируем
        book_data = self.load_book(dyadya_vanya_path)
        if not book_data:
            return False
        
        result = self.analyze_book(book_data)
        if not result:
            return False
        
        # Сохраняем результаты
        self.save_results(result)
        
        # Обновляем статистику
        self.test_stats['successful_tests'] += 1
        self.test_stats['total_processing_time'] += result['analysis_stats']['processing_time']
        self.test_stats['total_characters_processed'] += result['metadata']['char_count']
        self.test_stats['total_words_processed'] += result['metadata']['word_count']
        self.test_stats['results'].append(result['analysis_stats'])
        
        # Печатаем детальную статистику для Дяди Вани
        self.print_detailed_stats(result)
        
        return True
    
    def print_detailed_stats(self, result: Dict[str, Any]):
        """Печать детальной статистики для конкретного произведения"""
        stats = result['analysis_stats']
        metadata = result['metadata']
        
        print(f"\n📊 ДЕТАЛЬНАЯ СТАТИСТИКА: {stats['title']}")
        print("-" * 50)
        print(f"📖 Размер произведения:")
        print(f"   • Символов: {metadata['char_count']:,}")
        print(f"   • Слов: {metadata['word_count']:,}")
        print(f"   • Строк: {metadata['line_count']:,}")
        
        print(f"\n⏱️  Производительность:")
        print(f"   • Время обработки: {stats['processing_time']:.2f} сек")
        print(f"   • Скорость: {stats['performance_metrics']['chars_per_second']:.0f} симв/сек")
        print(f"   • Скорость: {stats['performance_metrics']['words_per_second']:.0f} слов/сек")
        
        print(f"\n🔍 Результаты анализа:")
        print(f"   • Персонажи найдены: {stats['characters_found']}")
        print(f"   • Атрибуции речи: {stats['speech_attributions']}")
        print(f"   • Поведенческие паттерны: {stats['behavior_patterns']}")
        print(f"   • Эмоции обнаружены: {stats['emotions_detected']}")
        print(f"   • Структурные сегменты: {stats['structure_segments']}")
        
        # Показываем примеры найденных персонажей
        nlp_result = result['nlp_result']
        if nlp_result.get('characters'):
            print(f"\n👥 Найденные персонажи:")
            for i, char in enumerate(nlp_result['characters'][:5], 1):  # Показываем первых 5
                print(f"   {i}. {char['name']} ({char['role']}, упоминаний: {char['mentions']})")
            if len(nlp_result['characters']) > 5:
                print(f"   ... и еще {len(nlp_result['characters']) - 5} персонажей")
        
        # Показываем примеры атрибуций речи
        if nlp_result.get('speech_analysis', {}).get('attributions'):
            print(f"\n💬 Примеры атрибуций речи:")
            for i, attr in enumerate(nlp_result['speech_analysis']['attributions'][:3], 1):
                text_preview = attr['text'][:50] + "..." if len(attr['text']) > 50 else attr['text']
                print(f"   {i}. {attr['character_name']}: \"{text_preview}\"")
    
    def run_full_test_suite(self):
        """Запуск полного набора тестов"""
        try:
            self.print_header()
            
            # Инициализация pipeline
            if not self.initialize_pipeline():
                self.logger.error("❌ Не удалось инициализировать pipeline")
                return False
            
            # Поиск книг
            books = self.discover_books()
            if not books:
                self.logger.error("❌ Не найдено книг для тестирования")
                return False
            
            self.test_stats['total_books'] = len(books)
            
            # Специальное тестирование Дяди Вани
            if any(book.name == "dyadya-vanya.txt" for book in books):
                if self.test_dyadya_vanya():
                    books = [book for book in books if book.name != "dyadya-vanya.txt"]
            
            # Тестирование остальных книг
            print(f"\n📚 Тестирование остальных произведений ({len(books)} книг)...")
            
            for book_path in books:
                try:
                    self.logger.info(f"\n📖 Обработка: {book_path.name}")
                    
                    # Загрузка книги
                    book_data = self.load_book(book_path)
                    if not book_data:
                        self.test_stats['failed_tests'] += 1
                        continue
                    
                    # Анализ книги
                    result = self.analyze_book(book_data)
                    if not result:
                        self.test_stats['failed_tests'] += 1
                        continue
                    
                    # Сохранение результатов
                    self.save_results(result)
                    
                    # Обновление статистики
                    self.test_stats['successful_tests'] += 1
                    self.test_stats['total_processing_time'] += result['analysis_stats']['processing_time']
                    self.test_stats['total_characters_processed'] += result['metadata']['char_count']
                    self.test_stats['total_words_processed'] += result['metadata']['word_count']
                    self.test_stats['results'].append(result['analysis_stats'])
                    
                except Exception as e:
                    self.logger.error(f"❌ Ошибка обработки {book_path.name}: {e}")
                    self.test_stats['failed_tests'] += 1
            
            # Печать итогового отчета
            self.print_final_report()
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Критическая ошибка тестирования: {e}")
            self.logger.error(traceback.format_exc())
            return False
    
    def print_final_report(self):
        """Печать итогового отчета тестирования"""
        print("\n" + "=" * 80)
        print("📊 ИТОГОВЫЙ ОТЧЕТ ТЕСТИРОВАНИЯ")
        print("=" * 80)
        
        stats = self.test_stats
        
        # Общая статистика
        print(f"\n📈 Общая статистика:")
        print(f"   • Всего книг: {stats['total_books']}")
        print(f"   • Успешно обработано: {stats['successful_tests']}")
        print(f"   • Ошибок обработки: {stats['failed_tests']}")
        success_rate = (stats['successful_tests'] / stats['total_books'] * 100) if stats['total_books'] > 0 else 0
        print(f"   • Процент успеха: {success_rate:.1f}%")
        
        # Статистика производительности
        if stats['successful_tests'] > 0:
            avg_time = stats['total_processing_time'] / stats['successful_tests']
            avg_chars_per_sec = stats['total_characters_processed'] / stats['total_processing_time'] if stats['total_processing_time'] > 0 else 0
            avg_words_per_sec = stats['total_words_processed'] / stats['total_processing_time'] if stats['total_processing_time'] > 0 else 0
            
            print(f"\n⚡ Производительность:")
            print(f"   • Общее время обработки: {stats['total_processing_time']:.2f} сек")
            print(f"   • Среднее время на книгу: {avg_time:.2f} сек")
            print(f"   • Обработано символов: {stats['total_characters_processed']:,}")
            print(f"   • Обработано слов: {stats['total_words_processed']:,}")
            print(f"   • Средняя скорость: {avg_chars_per_sec:.0f} симв/сек")
            print(f"   • Средняя скорость: {avg_words_per_sec:.0f} слов/сек")
        
        # Статистика по анализаторам
        if stats['results']:
            total_characters = sum(r['characters_found'] for r in stats['results'])
            total_speech = sum(r['speech_attributions'] for r in stats['results'])
            total_behavior = sum(r['behavior_patterns'] for r in stats['results'])
            total_emotions = sum(r['emotions_detected'] for r in stats['results'])
            total_segments = sum(r['structure_segments'] for r in stats['results'])
            
            print(f"\n🔍 Результаты анализа:")
            print(f"   • Всего персонажей найдено: {total_characters}")
            print(f"   • Всего атрибуций речи: {total_speech}")
            print(f"   • Всего поведенческих паттернов: {total_behavior}")
            print(f"   • Всего эмоций обнаружено: {total_emotions}")
            print(f"   • Всего структурных сегментов: {total_segments}")
        
        # Топ произведений по производительности
        if len(stats['results']) > 1:
            sorted_results = sorted(stats['results'], key=lambda x: x['performance_metrics']['chars_per_second'], reverse=True)
            print(f"\n🏆 Топ-3 по скорости обработки:")
            for i, result in enumerate(sorted_results[:3], 1):
                print(f"   {i}. {result['title']}: {result['performance_metrics']['chars_per_second']:.0f} симв/сек")
        
        # Сохранение итогового отчета
        self.save_final_report()
        
        print(f"\n💾 Все результаты сохранены в: {self.results_dir}")
        print(f"📝 Итоговый отчет: {self.results_dir / 'final_report.json'}")
    
    def save_final_report(self):
        """Сохранение итогового отчета"""
        try:
            report_path = self.results_dir / "final_report.json"
            
            final_report = {
                'session_id': self.session_id,
                'timestamp': datetime.now().isoformat(),
                'statistics': self.test_stats,
                'system_info': {
                    'python_version': sys.version,
                    'books_directory': str(self.books_dir),
                    'results_directory': str(self.results_dir)
                }
            }
            
            with open(report_path, 'w', encoding='utf-8') as f:
                json.dump(final_report, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"💾 Итоговый отчет сохранен: {report_path}")
            
        except Exception as e:
            self.logger.error(f"❌ Ошибка сохранения итогового отчета: {e}")


def main():
    """Главная функция"""
    try:
        # Проверяем, что мы в правильной директории
        if not os.path.exists("app"):
            print("❌ Ошибка: скрипт должен запускаться из директории backend/")
            print("Перейдите в директорию backend/ и запустите: python test_real_literature.py")
            sys.exit(1)
        
        # Создаем и запускаем тестировщик
        tester = LiteratureTestRunner()
        success = tester.run_full_test_suite()
        
        if success:
            print("\n🎉 Тестирование успешно завершено!")
            sys.exit(0)
        else:
            print("\n❌ Тестирование завершено с ошибками")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Тестирование прервано пользователем")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
