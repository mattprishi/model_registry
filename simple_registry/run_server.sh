#!/bin/bash

# Остановка существующих процессов на порту 8000
lsof -ti:8000 | xargs kill -9 2>/dev/null || true

# Переход в директорию проекта
cd "$(dirname "$0")"

# Запуск сервера
python3 -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
