# Документация API - Сервис Cadastre Service

## Обзор

API сервиса для управления кадастровыми (земельными) запросами с интеграцией внешнего сервиса.

**Базовый URL**: `http://localhost:8000`  
**Версия**: 1.0  
**Последнее обновление**: июнь 2026

## Аутентификация

### JWT Bearer Token

Большинство защищенных эндпоинтов требуют JWT аутентификацию. Включите токен в заголовок:

```
Authorization: Bearer <ваш_токен>
```

### Получение токена

1. **Зарегистрируйтесь** на `/auth/register`
2. **Войдите** на `/auth/login`
3. Оба эндпоинта вернут токен доступа

## Эндпоинты

---

## 1. Проверка здоровья и статус

### GET /ping

Проверка, что сервис работает.

**Запрос:**
```bash
curl http://localhost:8000/ping
```

**Ответ:**
```json
{
  "status": "ok",
  "message": "pong"
}
```

**Код статуса**: `200 OK`

---

### GET /

Корневой эндпоинт - обзор статуса сервиса.

**Запрос:**
```bash
curl http://localhost:8000/
```

**Ответ:**
```json
{
  "message": "Cadastre service is running",
  "docs": "/docs",
  "version": "1.0"
}
```

**Код статуса**: `200 OK`

---

## 2. Аутентификация

### POST /auth/register

Регистрация нового пользователя.

**Запрос:**
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "secure_password_123"
  }'
```

**Тело запроса:**
```json
{
  "username": "string (1-255 символов)",
  "password": "string (минимум 1 символ)"
}
```

**Ответ (успешно):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Коды статуса:**
- `200 OK` - Пользователь зарегистрирован
- `400 Bad Request` - Пользователь уже существует
- `422 Unprocessable Entity` - Неверные данные

---

### POST /auth/login

Аутентификация пользователя и получение токена доступа.

**Запрос:**
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d 'username=john_doe&password=secure_password_123'
```

**Тело запроса (Form Data):**
```
username: string
password: string
```

**Ответ (успешно):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Коды статуса:**
- `200 OK` - Вход выполнен
- `401 Unauthorized` - Неверные учетные данные
- `422 Unprocessable Entity` - Отсутствуют данные

---

## 3. Операции с запросами

### POST /query/

Отправить новый кадастровый запрос.

**Запрос:**
```bash
curl -X POST http://localhost:8000/query/ \
  -H "Content-Type: application/json" \
  -d '{
    "cadastral_number": "47:01:0101001:123",
    "latitude": 55.7558,
    "longitude": 37.6173
  }'
```

**Тело запроса:**
```json
{
  "cadastral_number": "string (1-50 символов, цифры + двоеточия)",
  "latitude": "number (-90 до 90)",
  "longitude": "number (-180 до 180)"
}
```

**Ответ (успешно):**
```json
{
  "result": true,
  "request_id": 1
}
```

**Поля ответа:**
- `result`: Булев результат от внешнего сервиса
- `request_id`: ID созданной записи в БД

**Коды статуса:**
- `200 OK` - Запрос отправлен и обработан
- `422 Unprocessable Entity` - Неверные входные данные
- `408 Request Timeout` - Таймаут внешнего сервиса (>65 сек)
- `500 Internal Server Error` - Ошибка сервера

**Правила валидации:**
- Кадастровый номер: 1-50 символов, цифры и двоеточия
- Широта: от -90 до 90 градусов
- Долгота: от -180 до 180 градусов

**Примеры кадастровых номеров:**
```
47:01:0101001:123
50:22:0000000:456
55:03:1234567:789
```

---

### GET /query/history

Получить историю запросов (опционально отфильтрованную).

**Запрос (все запросы):**
```bash
curl http://localhost:8000/query/history
```

**Запрос (отфильтровано по кадастровому номеру):**
```bash
curl "http://localhost:8000/query/history?cadastral_number=47:01:0101001:123"
```

**Параметры запроса:**
- `cadastral_number` (опционально): Фильтр по кадастровому номеру

**Ответ:**
```json
[
  {
    "id": 1,
    "cadastral_number": "47:01:0101001:123",
    "latitude": 55.7558,
    "longitude": 37.6173,
    "result": true,
    "created_at": "2026-06-10T14:30:45.123456+00:00"
  }
]
```

**Коды статуса:**
- `200 OK` - История получена успешно
- `422 Unprocessable Entity` - Неверные параметры

---

## Ошибки

### 400 Bad Request
```json
{
  "detail": "Username already registered"
}
```

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 422 Unprocessable Entity
```json
{
  "detail": [
    {
      "loc": ["body", "latitude"],
      "msg": "ensure this value is greater than or equal to -90",
      "type": "value_error"
    }
  ]
}
```

---

## Тестирование эндпоинтов

### Используя cURL

**Проверка здоровья:**
```bash
curl -i http://localhost:8000/ping
```

**Отправка запроса:**
```bash
curl -X POST http://localhost:8000/query/ \
  -H "Content-Type: application/json" \
  -d '{"cadastral_number":"47:01:0101001:123","latitude":55.7558,"longitude":37.6173}'
```

**Получение истории:**
```bash
curl http://localhost:8000/query/history
```

### Используя Python

```python
import requests

# Проверка здоровья
response = requests.get("http://localhost:8000/ping")
print(response.json())

# Регистрация пользователя
response = requests.post(
    "http://localhost:8000/auth/register",
    json={"username": "test", "password": "pass123"}
)
token = response.json()["access_token"]

# Отправка запроса
headers = {"Authorization": f"Bearer {token}"}
response = requests.post(
    "http://localhost:8000/query/",
    json={
        "cadastral_number": "47:01:0101001:123",
        "latitude": 55.7558,
        "longitude": 37.6173
    },
    headers=headers
)
print(response.json())
```

---

**Версия**: 1.0  
**Последнее обновление**: июнь 2026

