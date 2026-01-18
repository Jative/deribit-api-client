# Crypto Price Tracker

Сервис для сбора и хранения индексных цен криптовалют с биржи Deribit с REST API для доступа к данным.

## Оглавление

- [Возможности](#возможности)
- [Технологический стек](#технологический-стек)
- [Архитектура проекта](#архитектура-проекта)
- [Design Decisions](#design-decisions)
- [Установка и запуск](#установка-и-запуск)
- [API документация](#api-документация)
- [Тестирование](#тестирование)
- [Структура проекта](#структура-проекта)

## Возможности

- Автоматический сбор индексных цен BTC и ETH каждую минуту с Deribit
- REST API для получения исторических данных
- Фильтрация по дате и валюте
- Хранение данных в PostgreSQL
- Асинхронная архитектура
- Unit тесты
- Docker контейнеризация

## Технологический стек

- **Python 3.11**
- **FastAPI** - современный асинхронный веб-фреймворк
- **SQLAlchemy 2.0** - ORM с async поддержкой
- **PostgreSQL** - реляционная база данных
- **Celery + Redis** - асинхронные задачи
- **aiohttp** - асинхронный HTTP клиент
- **Docker & Docker Compose** - контейнеризация
- **pytest** - тестирование

## Архитектура проекта

Проект следует принципам **чистой архитектуры** с разделением на слои:

```
┌─────────────────────────────────────┐
│     Presentation Layer (API)        │
│         (FastAPI routes)            │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│      Application Layer              │
│    (Services, Business Logic)       │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│      Domain Layer                   │
│    (Models, Schemas, Interfaces)    │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│   Infrastructure Layer              │
│  (Database, External APIs, Celery)  │
└─────────────────────────────────────┘
```

## Design Decisions

### 1. Архитектурные решения

#### Чистая архитектура
- **Разделение ответственности**: каждый слой имеет четко определенную роль
- **Dependency Inversion**: зависимости направлены от внешних слоев к внутренним
- **Независимость от фреймворков**: бизнес-логика не зависит от FastAPI или SQLAlchemy

#### Repository Pattern
- Абстракция доступа к данным через интерфейсы
- Упрощает тестирование (легко создать mock)
- Позволяет легко заменить БД без изменения бизнес-логики

### 2. Технические решения

#### Использование aiohttp вместо requests
- **Асинхронность**: не блокирует event loop при HTTP запросах
- **Производительность**: может обрабатывать множество запросов одновременно
- **Согласованность**: вся кодовая база использует async/await

#### SQLAlchemy 2.0 с async
- Современный подход к работе с БД
- Нативная поддержка asyncio
- Type hints для лучшей поддержки IDE

#### Celery для периодических задач
- Надежная система для фоновых задач
- Поддержка периодических задач через Celery Beat
- Масштабируемость (можно запустить несколько workers)

### 3. Дизайн API

#### RESTful подход
- GET для всех операций (только чтение)
- Query параметры для фильтрации
- Понятные endpoint'ы

#### Обязательный параметр ticker
- Предотвращает случайное получение всех данных
- Явное указание интересующей валюты
- Соответствует требованиям задания

### 4. Обработка ошибок

#### Централизованная обработка
- Кастомные exception классы
- HTTP exception handlers
- Логирование всех ошибок

#### Graceful degradation
- При ошибке API Deribit задача повторяется
- При недоступности БД возвращается понятная ошибка

### 5. Тестирование

#### Unit тесты
- Изоляция компонентов
- Использование моков для внешних зависимостей
- Покрытие критичных путей

#### Фикстуры pytest
- Переиспользуемые тестовые данные
- Изолированная тестовая БД

### 6. Docker конфигурация

#### Multi-container setup
- Разделение сервисов (app, db, redis, celery)
- Health checks для готовности сервисов
- Volume для персистентности данных

#### Environment variables
- Конфигурация через .env файл
- Безопасность (credentials не в коде)
- Легкая смена окружения

### 7. Почему не использованы глобальные переменные

- **Dependency Injection**: все зависимости передаются явно
- **FastAPI Depends**: использование DI системы FastAPI
- **OOP подход**: состояние инкапсулировано в классах
- **Конфигурация**: читается из переменных окружения, передается в конструкторы

### 8. Использование ООП

#### Инкапсуляция
- Приватные методы (префикс `_`)
- Публичный интерфейс через методы классов

#### Полиморфизм
- Интерфейсы (ABC классы) для репозиториев
- Возможность разных реализаций

#### Наследование
- Базовые классы для общей функциональности
- SQLAlchemy Base модель

#### Композиция
- Service классы композируют репозитории
- Celery tasks используют service объекты

## Установка и запуск

### Предварительные требования

- Docker и Docker Compose
- Git

### Шаги установки

1. **Клонировать репозиторий**
```bash
git clone deribit-api-client
cd deribit-api-client
```

2. **Создать .env файл**
```bash
cp .env.example .env
```

Отредактируйте `.env` при необходимости (по умолчанию настройки подходят для Docker).

3. **Запустить приложение**
```bash
docker-compose up -d
```

4. **Проверить статус контейнеров**
```bash
docker-compose ps
```

5. **Просмотреть логи**
```bash
docker-compose logs -f app
docker-compose logs -f celery-worker
```

### API будет доступно по адресу

- API: http://localhost:8000
- Документация Swagger: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Остановка приложения

```bash
docker-compose down
```

Для удаления данных:
```bash
docker-compose down -v
```

## API документация

### Base URL
```
http://localhost:8000/api/v1
```

### Endpoints

#### 1. Получить все данные по валюте

```http
GET /api/v1/prices?ticker={ticker}
```

**Query параметры:**
- `ticker` (обязательный): `btc_usd` или `eth_usd`

**Пример запроса:**
```bash
curl "http://localhost:8000/api/v1/prices?ticker=btc_usd"
```

**Пример ответа:**
```json
[
  {
    "id": 1,
    "ticker": "btc_usd",
    "price": 45230.50,
    "timestamp": 1704067200
  },
  {
    "id": 2,
    "ticker": "btc_usd",
    "price": 45245.75,
    "timestamp": 1704067260
  }
]
```

#### 2. Получить последнюю цену валюты

```http
GET /api/v1/prices/latest?ticker={ticker}
```

**Query параметры:**
- `ticker` (обязательный): `btc_usd` или `eth_usd`

**Пример запроса:**
```bash
curl "http://localhost:8000/api/v1/prices/latest?ticker=eth_usd"
```

**Пример ответа:**
```json
{
  "id": 150,
  "ticker": "eth_usd",
  "price": 2350.25,
  "timestamp": 1704067800
}
```

#### 3. Получить цены с фильтром по дате

```http
GET /api/v1/prices/filter?ticker={ticker}&start_date={start}&end_date={end}
```

**Query параметры:**
- `ticker` (обязательный): `btc_usd` или `eth_usd`
- `start_date` (необязательный): начальная дата в формате ISO 8601 или Unix timestamp
- `end_date` (необязательный): конечная дата в формате ISO 8601 или Unix timestamp

**Примеры запросов:**

С ISO датами:
```bash
curl "http://localhost:8000/api/v1/prices/filter?ticker=btc_usd&start_date=2024-01-01T00:00:00&end_date=2024-01-02T00:00:00"
```

С Unix timestamp:
```bash
curl "http://localhost:8000/api/v1/prices/filter?ticker=btc_usd&start_date=1704067200&end_date=1704153600"
```

Только start_date:
```bash
curl "http://localhost:8000/api/v1/prices/filter?ticker=btc_usd&start_date=2024-01-01T00:00:00"
```

**Пример ответа:**
```json
[
  {
    "id": 10,
    "ticker": "btc_usd",
    "price": 45100.00,
    "timestamp": 1704067200
  },
  {
    "id": 11,
    "ticker": "btc_usd",
    "price": 45150.50,
    "timestamp": 1704067260
  }
]
```

### Коды ответов

- `200 OK` - Успешный запрос
- `400 Bad Request` - Неверные параметры
- `404 Not Found` - Данные не найдены
- `500 Internal Server Error` - Внутренняя ошибка сервера

### Примеры ошибок

```json
{
  "detail": "Ticker parameter is required"
}
```

```json
{
  "detail": "No prices found for ticker: btc_usd"
}
```

## Тестирование

### Запуск всех тестов

```bash
docker-compose exec app pytest
```

### Запуск с покрытием

```bash
docker-compose exec app pytest --cov=app --cov-report=html
```

### Запуск конкретного теста

```bash
docker-compose exec app pytest tests/test_services.py -v
```

### Локальная разработка (без Docker)

1. **Создать виртуальное окружение**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

2. **Установить зависимости**
```bash
pip install -r requirements.txt
```

3. **Настроить PostgreSQL и Redis локально**

4. **Запустить тесты**
```bash
pytest
```

## Структура проекта

```
crypto-price-tracker/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI приложение
│   ├── config.py              # Конфигурация
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py          # API endpoints
│   │   └── dependencies.py    # FastAPI dependencies
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── models.py          # SQLAlchemy модели
│   │   └── schemas.py         # Pydantic схемы
│   ├── services/
│   │   ├── __init__.py
│   │   ├── price_service.py   # Бизнес-логика
│   │   └── deribit_client.py  # Клиент Deribit API
│   ├── repositories/
│   │   ├── __init__.py
│   │   └── price_repository.py # Репозиторий для работы с БД
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   └── database.py        # Настройка БД
│   └── tasks/
│       ├── __init__.py
│       ├── celery_app.py      # Celery конфигурация
│       └── price_tasks.py     # Celery задачи
├── tests/
│   ├── __init__.py
│   ├── conftest.py            # Pytest фикстуры
│   ├── test_api.py            # Тесты API
│   ├── test_services.py       # Тесты сервисов
│   └── test_repository.py     # Тесты репозитория
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Мониторинг и логи

### Просмотр логов приложения
```bash
docker-compose logs -f app
```

### Просмотр логов Celery
```bash
docker-compose logs -f celery-worker
docker-compose logs -f celery-beat
```

### Проверка здоровья сервисов
```bash
curl http://localhost:8000/health
```

## Troubleshooting

### Проблема: Контейнер БД не запускается

**Решение:**
```bash
docker-compose down -v
docker-compose up -d db
docker-compose logs db
```

### Проблема: Celery не собирает данные

**Решение:**
1. Проверьте логи Celery Beat
2. Убедитесь, что Redis доступен
3. Проверьте подключение к Deribit API

```bash
docker-compose logs celery-beat
docker-compose exec celery-worker celery -A app.tasks.celery_app inspect active
```

### Проблема: API возвращает 500 ошибку

**Решение:**
1. Проверьте логи приложения
2. Убедитесь, что БД доступна
3. Проверьте переменные окружения

## Автор

Создано как тестовое задание для позиции Junior Backend разработчика.

## Лицензия

MIT
