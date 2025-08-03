#!/bin/bash

# Скрипт для быстрого переключения AI провайдера

set -e

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Путь к .env файлу
ENV_FILE="${1:-backend/.env}"

# Функция для вывода справки
show_help() {
    echo -e "${BLUE}Использование:${NC}"
    echo "  $0 [путь_к_.env] [провайдер]"
    echo ""
    echo -e "${BLUE}Доступные провайдеры:${NC}"
    echo "  yandex    - Yandex GPT"
    echo "  claude    - Claude AI"
    echo "  gpt4      - OpenAI GPT-4"
    echo "  default   - Использовать стандартные правила маршрутизации"
    echo ""
    echo -e "${BLUE}Примеры:${NC}"
    echo "  $0 yandex                    # Переключить на YandexGPT (backend/.env)"
    echo "  $0 /path/to/.env claude      # Переключить на Claude с указанным .env"
    echo "  $0 default                   # Убрать универсального провайдера"
}

# Функция для обновления .env файла
update_env() {
    local env_file="$1"
    local provider="$2"
    
    # Создаем .env файл если его нет
    if [ ! -f "$env_file" ]; then
        echo -e "${YELLOW}Создаю новый файл .env: $env_file${NC}"
        touch "$env_file"
    fi
    
    # Убираем существующую настройку DEFAULT_AI_PROVIDER
    sed -i.bak '/^DEFAULT_AI_PROVIDER=/d' "$env_file" 2>/dev/null || true
    sed -i.bak '/^# DEFAULT_AI_PROVIDER=/d' "$env_file" 2>/dev/null || true
    
    if [ "$provider" = "default" ]; then
        echo -e "${GREEN}✅ Убрал универсального провайдера. Будут использоваться стандартные правила маршрутизации.${NC}"
    else
        # Добавляем новую настройку
        echo "DEFAULT_AI_PROVIDER=$provider" >> "$env_file"
        echo -e "${GREEN}✅ Установлен универсальный провайдер: $provider${NC}"
    fi
    
    # Удаляем backup файл
    rm -f "$env_file.bak" 2>/dev/null || true
}

# Проверяем аргументы
if [ $# -eq 0 ]; then
    show_help
    exit 0
fi

# Если передан один аргумент и это не путь к файлу, считаем его провайдером
if [ $# -eq 1 ] && [[ "$1" != *".env"* ]] && [ "$1" != "help" ] && [ "$1" != "--help" ]; then
    PROVIDER="$1"
    ENV_FILE="backend/.env"
elif [ $# -eq 2 ]; then
    ENV_FILE="$1"
    PROVIDER="$2"
elif [ "$1" = "help" ] || [ "$1" = "--help" ]; then
    show_help
    exit 0
else
    echo -e "${RED}❌ Неверные аргументы${NC}"
    show_help
    exit 1
fi

# Валидация провайдера
case "$PROVIDER" in
    yandex|yandex_gpt)
        PROVIDER_VALUE="yandex_gpt"
        PROVIDER_NAME="Yandex GPT"
        ;;
    claude)
        PROVIDER_VALUE="claude"
        PROVIDER_NAME="Claude AI"
        ;;
    gpt4|openai)
        PROVIDER_VALUE="gpt4"
        PROVIDER_NAME="OpenAI GPT-4"
        ;;
    default|none|off)
        PROVIDER_VALUE="default"
        PROVIDER_NAME="стандартные правила"
        ;;
    *)
        echo -e "${RED}❌ Неизвестный провайдер: $PROVIDER${NC}"
        show_help
        exit 1
        ;;
esac

echo -e "${BLUE}🔧 Переключаю AI провайдера...${NC}"
echo -e "Файл: ${YELLOW}$ENV_FILE${NC}"
echo -e "Провайдер: ${YELLOW}$PROVIDER_NAME${NC}"

# Обновляем .env файл
update_env "$ENV_FILE" "$PROVIDER_VALUE"

# Показываем текущую конфигурацию
echo ""
echo -e "${BLUE}📊 Текущая конфигурация AI:${NC}"
if [ -f "$ENV_FILE" ]; then
    grep -E "^(DEFAULT_AI_PROVIDER|DEPLOYMENT_STAGE|.*_PRIORITY)" "$ENV_FILE" 2>/dev/null || echo "Переменные AI не найдены"
else
    echo "Файл .env не найден"
fi

echo ""
echo -e "${GREEN}✨ Готово! Перезапустите приложение для применения изменений.${NC}"