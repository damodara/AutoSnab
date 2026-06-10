# Руководство по развертыванию

## Быстрый старт с Docker Compose

### Предварительные требования
- Docker Desktop или Docker Engine 20.10+
- Docker Compose 1.29+
- 4GB доступной памяти
- 2GB свободного дискового пространства

### Вариант 1: Автоматическая установка (Рекомендуется)

```bash
# Сделайте скрипт исполняемым
chmod +x setup.sh

# Запустите установку
./setup.sh
```

Скрипт будет:
1. Проверять установку Docker и Docker Compose
2. Создавать `.env` файл из `.env.example`
3. Запускать все сервисы с `docker-compose up -d`
4. Ждать готовности базы данных
5. Выполнять миграции БД автоматически

### Вариант 2: Ручная установка

```bash
# 1. Копируем файл конфигурации
cp .env.example .env

# 2. Редактируем .env с вашей конфигурацией
nano .env

# 3. Запускаем сервисы
docker-compose up -d

# 4. Проверяем статус
docker-compose ps

# 5. Смотрим логи
docker-compose logs -f app
```

## Проверка

### Проверка сервисов

```bash
# Просмотреть все запущенные сервисы
docker-compose ps

# Ожидаемый результат:
# NAME                    COMMAND                  SERVICE             STATUS
# cadastre_db             "docker-entrypoint..."   db                  Up (healthy)
# cadastre_external_service  "uvicorn main:app"     external_service    Up
# cadastre_app            "/app/entrypoint.sh"     app                 Up (healthy)
```

### Тестирование эндпоинтов

```bash
# Проверка здоровья
curl http://localhost:8000/ping

# Документация API
open http://localhost:8000/docs

# Здоровье внешнего сервиса
curl http://localhost:8001/docs
```

## Конфигурация окружения

Отредактируйте `.env` перед запуском `docker-compose up`:

```env
# База данных
POSTGRES_USER=postgres          # Имя пользователя БД
POSTGRES_PASSWORD=postgres      # Пароль БД (ИЗМЕНИТЕ НА БОЕВОЙ!)
POSTGRES_DB=cadastre_db         # Имя БД

# Приложение
APP_PORT=8000                   # Порт основного приложения
SECRET_KEY=your-secret-key      # Секретный ключ JWT
ACCESS_TOKEN_EXPIRE_MINUTES=30  # Время жизни токена

# Внешний сервис
DELAY_MAX_SECONDS=60            # Макс имитируемая задержка
EXTERNAL_SERVICE_URL=http://external_service:8001/result
```

## Типичные операции

### Просмотр логов

```bash
# Все сервисы
docker-compose logs -f

# Конкретный сервис
docker-compose logs -f app
docker-compose logs -f db

# Последние 100 строк
docker-compose logs --tail=100
```

### Операции с БД

```bash
# Подключение к базе данных
docker-compose exec db psql -U postgres -d cadastre_db

# Полезные SQL команды
\dt                    # Список таблиц
SELECT * FROM query_records;  # Просмотр запросов
SELECT * FROM users;  # Просмотр пользователей
\d query_records;     # Описание таблицы
```

### Миграции БД

```bash
# Запуск ожидающих миграций
docker-compose exec app alembic upgrade head

# Проверка статуса миграции
docker-compose exec app alembic current

# Откатить одну миграцию
docker-compose exec app alembic downgrade -1
```

### Запуск тестов

```bash
# Запуск всех тестов
docker-compose exec app pytest

# С отчетом о покрытии
docker-compose exec app pytest --cov=app

# Конкретный файл тестов
docker-compose exec app pytest tests/test_api.py
```

## Остановка и очистка

### Остановка сервисов

```bash
# Остановить но сохранить данные
docker-compose stop

# Остановить и удалить контейнеры
docker-compose down

# Остановить, удалить контейнеры и очистить данные
docker-compose down -v
```

### Перезагрузка сервисов

```bash
# Перезагрузить все сервисы
docker-compose restart

# Перезагрузить конкретный сервис
docker-compose restart app
```

## Развертывание на боевой среде

### Чеклист перед развертыванием

- [ ] Прочитайте README.md
- [ ] Отредактируйте конфигурацию .env
- [ ] Запустите тесты: `./run-tests.sh`
- [ ] Проверьте скрипт установки: `./setup.sh`
- [ ] Проверьте сервисы в http://localhost:8000/docs
- [ ] Прочитайте DEPLOYMENT.md для боевой среды
- [ ] Проверьте параметры безопасности
- [ ] Изучите процедуры резервного копирования

### Конфигурация для боевой среды

```env
# Боевой .env
POSTGRES_USER=prod_user
POSTGRES_PASSWORD=<сгенерируйте-надежный-пароль>
POSTGRES_DB=cadastre_prod
SECRET_KEY=<сгенерируйте-32-символьную-строку>
ACCESS_TOKEN_EXPIRE_MINUTES=15
APP_PORT=8000
DELAY_MAX_SECONDS=60
```

Сгенерируйте надежный секретный ключ:
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Этапы развертывания на боевой среде

1. **Резервная копия существующей БД** (если обновляется)
```bash
docker-compose exec db pg_dump cadastre_db > backup.sql
```

2. **Обновление кода**
```bash
git pull origin main
```

3. **Обновление .env для боевой среды**
```bash
cp .env .env.backup
# Отредактируйте .env с боевыми значениями
```

4. **Пересборка образов**
```bash
docker-compose build
```

5. **Запуск сервисов**
```bash
docker-compose up -d
```

6. **Проверка развертывания**
```bash
curl http://localhost:8000/ping
curl http://localhost:8000/docs
```

7. **Мониторинг логов**
```bash
docker-compose logs -f app
```

## Мониторинг

### Проверка здоровья

Сервисы имеют встроенные проверки здоровья:

```bash
# Проверка здоровья
docker-compose ps

# Ручная проверка здоровья
curl http://localhost:8000/ping

# Проверка подключения к БД
docker-compose exec db pg_isready
```

## Решение проблем

### Сервисы не запускаются

```bash
# Проверка логов
docker-compose logs

# Проверка демона Docker
docker ps

# Пересоздание контейнеров
docker-compose down -v
docker-compose up -d
```

### Ошибка подключения к БД

```bash
# Проверка БД
docker-compose logs db

# Проверка подключения
docker-compose exec db pg_isready

# Сброс БД
docker-compose down -v
docker-compose up -d
```

### Порт уже используется

```bash
# Найти процесс, использующий порт
lsof -i :8000

# Убить процесс
kill -9 <PID>

# Или изменить порт в .env
APP_PORT=8001
```

## Резервное копирование

### Резервная копия БД

```bash
# Резервная копия БД
docker-compose exec db pg_dump -U postgres cadastre_db > backup_$(date +%Y%m%d).sql

# Резервная копия Docker томов
docker run --rm -v postgres_data:/data -v $(pwd):/backup alpine tar czf /backup/postgres_backup.tar.gz /data
```

### Восстановление из резервной копии

```bash
# Восстановление из SQL дампа
docker-compose exec -T db psql -U postgres cadastre_db < backup.sql

# Восстановление из резервной копии тома
docker run --rm -v postgres_data:/data -v $(pwd):/backup alpine tar xzf /backup/postgres_backup.tar.gz -C /
```

---

**Версия**: 1.0  
**Последнее обновление**: июнь 2026

