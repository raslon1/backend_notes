

# Тестовое задание (на 2–3 часа)

## Задача: Разработать REST API для простого сервиса заметок (notes).
## Функционал:
1. Регистрация и авторизация пользователя (JWT).
2. CRUD для заметок (title, content, created_at).
3. Ограничение доступа: каждый пользователь видит только свои заметки.
4. Хранение данных в PostgreSQL (через SQLAlchemy ORM).
5. Тесты для CRUD-операций (pytest).
6. Документация API (Swagger/OpenAPI).

Будет плюсом:
- Dockerfile и docker-compose для локального запуска.
- Логирование запросов.
- Асинхронная реализация (FastAPI + async SQLAlchemy).
- Ожидаемый результат:
- Код в GitHub/GitLab.
- Инструкция по запуску (README.md).
- API доступно по эндпоинтам /auth, /notes.


## Зависимости

- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- JWT
- bcrypt
- Pytest
- Docker
- Pydantic
- Loguru

## Требования

- Python 3.11+
- PostgreSQL 13+ (или Docker)
- Docker & Docker Compose

## Развертывание с Docker

1. **Клонируйте репозиторий**
   ```bash
   git clone <repository-url>
   cd backend
   ```

2. **Start with Docker Compose (includes automatic migrations)**
   ```bash
   docker-compose up --build
   ```

3. **Доступ к API**
   - API: http://localhost:8000
   - Docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc


###  Команды Docker

```bash
# Запуск всех сервисов
docker-compose up --build

# Остановка всех сервисов
docker-compose down
```

## Локальный запуск

1. **Клонируйте репозиторий и создайте виртуальные окружения**
   ```bash
   git clone <repository-url>
   cd backend
   python -m venv venv
   source venv/bin/activate  # Для Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Настройте базу данных PostgreSQL**
3. **Настройка среды**
   ```bash
   cp .env.example .env
   # Отредактируйте .env, используя учетные данные вашей базы данных
   ```

4. **Запустите миграции**
   ```bash
   alembic upgrade head
   ```

5. **Старт приложения**
   ```bash
   uvicorn app.main:app --reload
   ```
