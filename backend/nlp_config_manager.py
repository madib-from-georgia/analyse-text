#!/usr/bin/env python3
"""
Утилита для управления конфигурацией NLP анализов
Позволяет включать/отключать различные слои анализа
"""

import sys
import os
import argparse

# Добавляем путь к модулям приложения
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.llm_nlp.config import get_nlp_config_manager, get_nlp_config


def show_current_config():
    """Показать текущую конфигурацию"""
    config = get_nlp_config()
    enabled_layers = config.get_enabled_layers()
    
    print("🔧 Текущая конфигурация NLP анализов:")
    print("=" * 50)
    
    layers = ['structural', 'semantic', 'character', 'contextual', 'relational']
    for layer in layers:
        layer_config = config.get_layer_config(layer)
        status = "✅ ВКЛЮЧЕН" if layer_config.enabled else "❌ ОТКЛЮЧЕН"
        print(f"{layer:12} | {status:12} | макс. запросов: {layer_config.max_requests} | точность: {layer_config.quality_threshold:.0%}")
    
    print("=" * 50)
    print(f"Активных слоев: {len(enabled_layers)} из {len(layers)}")
    print(f"Оптимизация: {'✅' if config.enable_optimization else '❌'}")
    print(f"Валидация: {'✅' if config.enable_validation else '❌'}")
    print(f"Мониторинг качества: {'✅' if config.enable_quality_monitoring else '❌'}")


def enable_layer(layer_name: str):
    """Включить слой"""
    config_manager = get_nlp_config_manager()
    config_manager.enable_layer(layer_name)
    print(f"✅ Слой {layer_name} включен")


def disable_layer(layer_name: str):
    """Отключить слой"""
    config_manager = get_nlp_config_manager()
    config_manager.disable_layer(layer_name)
    print(f"❌ Слой {layer_name} отключен")


def enable_only_character():
    """Включить только анализ персонажей (режим по умолчанию)"""
    config_manager = get_nlp_config_manager()
    config_manager.enable_only_character_analysis()
    print("✅ Включен только анализ персонажей (режим по умолчанию)")


def enable_all_layers():
    """Включить все слои"""
    config_manager = get_nlp_config_manager()
    config_manager.enable_all_layers()
    print("✅ Включены все слои анализа")


def main():
    parser = argparse.ArgumentParser(
        description="Управление конфигурацией NLP анализов",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python nlp_config_manager.py --show                    # Показать текущую конфигурацию
  python nlp_config_manager.py --enable character        # Включить анализ персонажей
  python nlp_config_manager.py --disable structural      # Отключить структурный анализ
  python nlp_config_manager.py --only-character          # Включить только анализ персонажей
  python nlp_config_manager.py --enable-all              # Включить все слои
        """
    )
    
    parser.add_argument('--show', action='store_true', 
                       help='Показать текущую конфигурацию')
    parser.add_argument('--enable', metavar='LAYER', 
                       choices=['structural', 'semantic', 'character', 'contextual', 'relational'],
                       help='Включить указанный слой')
    parser.add_argument('--disable', metavar='LAYER',
                       choices=['structural', 'semantic', 'character', 'contextual', 'relational'], 
                       help='Отключить указанный слой')
    parser.add_argument('--only-character', action='store_true',
                       help='Включить только анализ персонажей (режим по умолчанию)')
    parser.add_argument('--enable-all', action='store_true',
                       help='Включить все слои анализа')
    
    args = parser.parse_args()
    
    if not any(vars(args).values()):
        parser.print_help()
        return
    
    try:
        if args.show:
            show_current_config()
        
        if args.enable:
            enable_layer(args.enable)
            
        if args.disable:
            disable_layer(args.disable)
            
        if args.only_character:
            enable_only_character()
            
        if args.enable_all:
            enable_all_layers()
            
        # Показываем конфигурацию после изменений
        if not args.show and (args.enable or args.disable or args.only_character or args.enable_all):
            print("\n" + "="*50)
            show_current_config()
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
