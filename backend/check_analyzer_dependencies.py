#!/usr/bin/env python3
"""
Скрипт проверки зависимостей для новых NLP анализаторов.

Проверяет доступность всех библиотек, необходимых для работы
специализированных анализаторов: BehaviorAnalyzer, EmotionAnalyzer, StructureAnalyzer.
"""

import sys
import importlib
from typing import Dict, List, Tuple
import subprocess


# Список зависимостей для проверки
ANALYZER_DEPENDENCIES = {
    'dostoevsky': {
        'description': 'Анализ эмоций на русском языке',
        'analyzer': 'EmotionAnalyzer',
        'min_version': '0.6.0'
    },
    'natasha': {
        'description': 'Русский NLP',
        'analyzer': 'Все анализаторы',
        'min_version': '1.4.0'
    },
    'bertopic': {
        'description': 'Тематическое моделирование',
        'analyzer': 'StructureAnalyzer',
        'min_version': '0.12.0'
    },
    'sentence_transformers': {
        'description': 'Семантический анализ',
        'analyzer': 'Все анализаторы',
        'min_version': '2.2.0'
    },
    'gensim': {
        'description': 'LDA тематическое моделирование',
        'analyzer': 'StructureAnalyzer',
        'min_version': '4.2.0'
    },
    'yake': {
        'description': 'Извлечение ключевых слов',
        'analyzer': 'BehaviorAnalyzer, StructureAnalyzer',
        'min_version': '0.4.8'
    },
    'textstat': {
        'description': 'Стилометрический анализ',
        'analyzer': 'BehaviorAnalyzer',
        'min_version': '0.7.3'
    },
    'networkx': {
        'description': 'Анализ связей и графов',
        'analyzer': 'BehaviorAnalyzer (взаимодействия)',
        'min_version': '2.8.0'
    },
    'vaderSentiment': {
        'description': 'Анализ интенсивности эмоций',
        'analyzer': 'EmotionAnalyzer',
        'min_version': '3.3.2'
    }
}


def check_package_availability(package_name: str) -> Tuple[bool, str, str]:
    """
    Проверяет доступность пакета и его версию.
    
    Args:
        package_name: Имя пакета для проверки
        
    Returns:
        Tuple[bool, str, str]: (доступен, версия, сообщение об ошибке)
    """
    try:
        module = importlib.import_module(package_name)
        version = getattr(module, '__version__', 'Неизвестно')
        return True, version, ""
    except ImportError as e:
        return False, "", str(e)
    except Exception as e:
        return False, "", f"Ошибка при импорте: {str(e)}"


def get_pip_package_info(package_name: str) -> Dict[str, str]:
    """
    Получает информацию о пакете через pip show.
    
    Args:
        package_name: Имя пакета
        
    Returns:
        Dict с информацией о пакете
    """
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pip', 'show', package_name],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            info = {}
            for line in result.stdout.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    info[key.strip()] = value.strip()
            return info
        else:
            return {}
    except Exception:
        return {}


def compare_versions(current: str, required: str) -> bool:
    """
    Сравнивает версии пакетов.
    
    Args:
        current: Текущая версия
        required: Требуемая минимальная версия
        
    Returns:
        True если текущая версия >= требуемой
    """
    if current == 'Неизвестно':
        return False
    
    try:
        from packaging import version
        return version.parse(current) >= version.parse(required)
    except ImportError:
        # Простое сравнение строк если packaging недоступен
        return current >= required
    except Exception:
        return False


def print_header():
    """Выводит заголовок скрипта."""
    print("=" * 80)
    print("ПРОВЕРКА ЗАВИСИМОСТЕЙ ДЛЯ NLP АНАЛИЗАТОРОВ")
    print("=" * 80)
    print()


def print_summary(results: List[Dict]):
    """Выводит сводку результатов проверки."""
    print("\n" + "=" * 80)
    print("СВОДКА РЕЗУЛЬТАТОВ")
    print("=" * 80)
    
    available_count = sum(1 for r in results if r['available'])
    total_count = len(results)
    
    print(f"Доступно пакетов: {available_count}/{total_count}")
    
    if available_count == total_count:
        print("✅ Все зависимости установлены и готовы к использованию!")
        print("\nСтатус анализаторов:")
        print("  ✅ BehaviorAnalyzer - ГОТОВ")
        print("  ✅ EmotionAnalyzer - ГОТОВ") 
        print("  ✅ StructureAnalyzer - ГОТОВ")
    else:
        print("❌ Некоторые зависимости отсутствуют")
        print("\nДля установки недостающих пакетов выполните:")
        print("pip install -r backend/requirements.txt")
        print("или")
        print("pip install -r backend/app/services/nlp/requirements_analyzers.txt")
        
        # Определяем статус каждого анализатора
        missing_packages = [r['package'] for r in results if not r['available']]
        
        behavior_deps = ['natasha', 'sentence_transformers', 'yake', 'textstat', 'networkx']
        emotion_deps = ['natasha', 'sentence_transformers', 'dostoevsky', 'vaderSentiment']
        structure_deps = ['natasha', 'sentence_transformers', 'bertopic', 'gensim', 'yake']
        
        behavior_ready = all(dep not in missing_packages for dep in behavior_deps)
        emotion_ready = all(dep not in missing_packages for dep in emotion_deps)
        structure_ready = all(dep not in missing_packages for dep in structure_deps)
        
        print("\nСтатус анализаторов:")
        print(f"  {'✅' if behavior_ready else '❌'} BehaviorAnalyzer - {'ГОТОВ' if behavior_ready else 'НЕ ГОТОВ'}")
        print(f"  {'✅' if emotion_ready else '❌'} EmotionAnalyzer - {'ГОТОВ' if emotion_ready else 'НЕ ГОТОВ'}")
        print(f"  {'✅' if structure_ready else '❌'} StructureAnalyzer - {'ГОТОВ' if structure_ready else 'НЕ ГОТОВ'}")


def main():
    """Основная функция скрипта."""
    print_header()
    
    results = []
    
    for package_name, info in ANALYZER_DEPENDENCIES.items():
        print(f"Проверка {package_name}...")
        print(f"  Описание: {info['description']}")
        print(f"  Используется в: {info['analyzer']}")
        print(f"  Минимальная версия: {info['min_version']}")
        
        # Проверяем доступность пакета
        available, version, error = check_package_availability(package_name)
        
        result = {
            'package': package_name,
            'available': available,
            'version': version,
            'required_version': info['min_version'],
            'analyzer': info['analyzer'],
            'description': info['description']
        }
        
        if available:
            print(f"  ✅ Установлен: версия {version}")
            
            # Проверяем версию
            version_ok = compare_versions(version, info['min_version'])
            if version_ok:
                print(f"  ✅ Версия соответствует требованиям")
            else:
                print(f"  ⚠️  Версия устарела (требуется >= {info['min_version']})")
                result['version_warning'] = True
                
            # Получаем дополнительную информацию
            pip_info = get_pip_package_info(package_name)
            if pip_info.get('Location'):
                print(f"  📍 Расположение: {pip_info['Location']}")
                
        else:
            print(f"  ❌ НЕ УСТАНОВЛЕН")
            if error:
                print(f"  ❌ Ошибка: {error}")
        
        results.append(result)
        print()
    
    print_summary(results)
    
    # Возвращаем код выхода
    all_available = all(r['available'] for r in results)
    return 0 if all_available else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
