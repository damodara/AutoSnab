# AutoSnab - Сервис для работы с кадастровыми запросами

Микросервис на базе FastAPI для обработки кадастровых (земельных) запросов с эмуляцией внешнего сервиса. Сервис принимает запросы с кадастровыми номерами и координатами, эмулирует вызов внешнего сервиса (с задержками до 60 секунд) и сохраняет все данные в PostgreSQL.

## Возможности

- ✅ FastAPI с асинхронными маршрутами
- ✅ База данных PostgreSQL с asyncpg
- ✅ Эмуляция внешнего сервиса с настраиваемыми задержками
- ✅ Аутентификация пользователей через JWT токены
- ✅ Отслеживание истории запросов
- ✅ Docker и Docker Compose
- ✅ Полный набор тестов с pytest
- ✅ Валидация данных с Pydantic
- ✅ Миграции базы данных с Alembic

## Структура проекта

```
AutoSnab/
├── app/
│   ├── main.py                 # Точка входа FastAPI
│   ├── models.py               # Модели SQLAlchemy
│   ├── schemas.py              # Схемы Pydantic
│   ├── config.py               # Конфигурация
│   ├── database.py             # Подключение к БД
│   ├── crud.py                 # Операции с БД
│   ├── dependencies.py         # Зависимости FastAPI
│   ├── external_client.py      # Клиент внешнего сервиса
│   └── routers/
│       ├── ping.py             # Проверка здоровья
│       ├── query.py            # Запросы
│       └── auth.py             # Аутентификация
├── external_service/           # Эмулятор внешнего сервиса
│   ├── main.py
│   ├── Dockerfile
│   └── requirements.txt
├── migrations/                 # Миграции Alembic
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── tests/                      # Тесты
│   ├── conftest.py
│   └── test_api.py
├── Dockerfile                  # Docker образ
├── docker-compose.yml          # Оркестрация контейнеров
├── requirements.txt            # Зависимости Python
├── .env.example                # Шаблон переменных окружения
└── README.md                   # Этот файл
```

## Технологический стек

- **Python 3.10+**
- **FastAPI** - современный async веб-фреймворк
- **SQLAlchemy 2.0** - ORM для работы с БД
- **asyncpg** - асинхронный клиент PostgreSQL
- **PostgreSQL 15** - база данных
- **Alembic** - миграции БД
- **Pydantic** - валидация данных
- **PyJWT** - JWT аутентификация
- **Passlib** - хеширование паролей
- **Docker & Docker Compose** - контейнеризация
- **Pytest** - фреймворк тестирования

## Быстрый старт

### 1. Клонирование репозитория

```bash
git clone <url-репозитория>
cd AutoSnab
```

### 2. Настройка переменных окружения

```bash
cp .env.example .env
```

Отредактируйте `.env` и установите нужные значения:
- Учетные данные БД
- Секретный ключ JWT
- URL внешнего сервиса
- Порт приложения

### 3. Запуск с Docker Compose (Рекомендуется)

```bash
docker-compose up -d
```

Это запустит:
- PostgreSQL базу данных
- Основной сервис FastAPI (порт 8000)
- Эмулятор внешнего сервиса (порт 8001)

### 4. Локальная разработка

#### Установка зависимостей

```bash
pip install -r requirements.txt
```

#### Создание БД

```bash
createdb cadastre_db
alembic upgrade head
```

#### Запуск сервисов

Терминал 1 - основное приложение:
```bash
uvicorn app.main:app --reload --port 8000
```

Терминал 2 - эмулятор внешнего сервиса:
```bash
cd external_service
uvicorn main:app --reload --port 8001
```

## API Эндпоинты

### Проверка здоровья
- **GET** `/ping` - Проверка, что сервис запущен
  ```bash
  curl http://localhost:8000/ping
  ```
  Ответ: `{"status": "ok", "message": "pong"}`

### Операции с запросами

#### Отправить запрос
- **POST** `/query/` - Отправить новый кадастровый запрос
  ```bash
  curl -X POST http://localhost:8000/query/ \
    -H "Content-Type: application/json" \
    -d '{
      "cadastral_number": "47:01:0101001:123",
      "latitude": 55.7558,
      "longitude": 37.6173
    }'
  ```
  Ответ:
  ```json
  {
    "result": true,
    "request_id": 1
  }
  ```

#### Получить историю
- **GET** `/query/history` - Получить всю историю запросов
  ```bash
  curl http://localhost:8000/query/history
  ```

- **GET** `/query/history?cadastral_number=47:01:0101001:123` - История по кадастровому номеру
  ```bash
  curl "http://localhost:8000/query/history?cadastral_number=47:01:0101001:123"
  ```

### Аутентификация

#### Регистрация
- **POST** `/auth/register` - Создать учетную запись
  ```bash
  curl -X POST http://localhost:8000/auth/register \
    -H "Content-Type: application/json" \
    -d '{
      "username": "testuser",
      "password": "securepassword123"
    }'
  ```

#### Вход
- **POST** `/auth/login` - Аутентификация пользователя
  ```bash
  curl -X POST http://localhost:8000/auth/login \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d 'username=testuser&password=securepassword123'
  ```

## Модели БД

### QueryRecord
Хранит все кадастровые запросы и результаты:
```
- id: Целое число (первичный ключ)
- cadastral_number: Строка (индексируется)
- latitude: Вещественное число
- longitude: Вещественное число
- result: Булево значение (может быть пусто)
- created_at: Время создания (автоматически)
- user_id: ID пользователя (опционально)
```

### User
Хранит данные аутентификации пользователя:
```
- id: Целое число (первичный ключ)
- username: Строка (уникальный)
- hashed_password: Строка (хеш пароля)
```

## Валидация входных данных

- **cadastral_number**: 1-50 символов, цифры и двоеточия
- **latitude**: от -90 до 90 градусов
- **longitude**: от -180 до 180 градусов

## Тестирование

### Запуск всех тестов
```bash
pytest
```

### С отчетом о покрытии
```bash
pytest --cov=app --cov-report=html
```

### Конкретный файл тестов
```bash
pytest tests/test_api.py
```

## Миграции БД

### Создать новую миграцию
```bash
alembic revision --autogenerate -m "Описание изменений"
```

### Применить миграции
```bash
alembic upgrade head
```

### Откатить миграцию
```bash
alembic downgrade -1
```

## Конфигурация

Все параметры управляются переменными окружения в файле `.env`:

| Переменная | Описание | По умолчанию |
|-----------|---------|---------|
| POSTGRES_USER | Имя пользователя БД | postgres |
| POSTGRES_PASSWORD | Пароль БД | postgres |
| POSTGRES_DB | Имя БД | cadastre_db |
| DATABASE_URL | Полная ссылка на БД | postgresql+asyncpg://... |
| SECRET_KEY | Секретный ключ JWT | (должен быть установлен) |
| ALGORITHM | Алгоритм JWT | HS256 |
| ACCESS_TOKEN_EXPIRE_MINUTES | Время жизни токена | 30 |
| EXTERNAL_SERVICE_URL | URL внешнего сервиса | http://external_service:8001/result |
| DELAY_MAX_SECONDS | Макс имитируемая задержка | 60 |
| APP_PORT | Порт приложения | 8000 |

## Документация API

После запуска сервиса посетите:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## Решение типичных проблем

### Ошибка подключения к БД
```
FATAL: database does not exist
```
Решение: Убедитесь, что PostgreSQL запущен и БД создана:
```bash
createdb cadastre_db
```

### Порт уже используется
```
error: Address already in use
```
Решение: Измените `APP_PORT` в `.env` или остановите процесс, использующий порт

### Таймаут внешнего сервиса
Основной сервис ждет ответ до 65 секунд. Если произойдет таймаут:
- Проверьте, запущен ли внешний сервис: `curl http://localhost:8001/docs`
- Смотрите логи: `docker-compose logs external_service`

## Разработка

### Добавление новых эндпоинтов

1. Создайте файл роутера в `app/routers/`:
```python
from fastapi import APIRouter

router = APIRouter(prefix="/new", tags=["new"])

@router.get("/")
async def new_endpoint():
    return {"message": "новый эндпоинт"}
```

2. Добавьте роутер в `app/main.py`:
```python
from app.routers import new_module
app.include_router(new_module.router)
```

### Добавление моделей БД

1. Определите модель в `app/models.py`
2. Создайте миграцию: `alembic revision --autogenerate -m "Новая модель"`
3. Примените миграцию: `alembic upgrade head`

## Рекомендации по безопасности

1. **Измените SECRET_KEY** в боевой среде
2. **Используйте надежные пароли** для БД
3. **Включите HTTPS** в боевой среде
4. **Добавьте rate limiting** для боевой среды
5. **Используйте переменные окружения** для чувствительных данных
6. **Валидируйте все входные данные** (уже сделано с Pydantic)
7. **Обновляйте зависимости** регулярно

## Будущие улучшения

- [ ] Админ-панель для управления записями
- [ ] Продвинутый поиск и фильтрация
- [ ] Экспорт результатов в CSV/Excel
- [ ] Webhook уведомления
- [ ] Кэширование результатов (Redis)
- [ ] Очереди сообщений (Celery)
- [ ] Поддержка нескольких языков
- [ ] Логирование операций

## Вклад в проект

1. Создайте ветку функции
2. Внесите изменения
3. Добавьте тесты для новой функциональности
4. Запустите тесты: `pytest`
5. Отправьте pull request

## Лицензия

Проект предоставляется в образовательных целях.

## Поддержка

Если у вас есть вопросы или нашли ошибки, создайте issue в репозитории.

---

**Последнее обновление**: июнь 2026  
**Версия**: 1.0
