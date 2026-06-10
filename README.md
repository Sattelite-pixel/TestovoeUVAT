# Управление СПП - тестовое задание

Прототип веб-приложения для управления иерархическим справочником элементов СПП (структура производственных программ), с историчностью изменений, привязкой отделов и каскадным распределением сумм.

**Репозиторий:** [https://github.com/Sattelite-pixel/TestovoeUVAT](https://github.com/Sattelite-pixel/TestovoeUVAT)  
**Ветка:** `main`

---

## Содержание

1. [Требования к окружению](#требования-к-окружению)
2. [Инструкция по запуску (Docker)](#инструкция-по-запуску-docker)
3. [Проверка работоспособности](#проверка-работоспособности)
4. [Руководство пользователя](#руководство-пользователя)
5. [Стек технологий](#стек-технологий)
6. [Архитектура системы](#архитектура-системы)
7. [Схема работы Redis → БД → Real-time](#схема-работы-redis--бд--real-time)
8. [Архитектурные решения](#архитектурные-решения)
9. [База данных (PostgreSQL, 3NF)](#база-данных-postgresql-3nf)
10. [Backend (Python / FastAPI)](#backend-python--fastapi)
11. [Frontend (Next.js / React)](#frontend-nextjs--react)
12. [Алгоритм распределения суммы](#алгоритм-распределения-суммы)
13. [API-эндпоинты](#api-эндпоинты)
14. [Структура проекта](#структура-проекта)
15. [Техническая самопрезентация (AI-workflow)](#техническая-самопрезентация-ai-workflow)

---

## Требования к окружению

| Компонент | Минимальная версия |
|-----------|-------------------|
| Docker Desktop | 4.x+ (с Docker Compose v2) |
| Git | 2.x+ |
| ОЗУ | 4 GB (рекомендуется 8 GB) |
| Свободное место | ~2 GB |

Дополнительная установка Python, Node.js или PostgreSQL **не требуется** - всё работает внутри Docker-контейнеров.

---

## Инструкция по запуску (Docker)

Проект упакован в Docker и запускается **одной командой**.

### 1. Клонирование репозитория

```bash
git clone https://github.com/Sattelite-pixel/TestovoeUVAT.git
cd TestovoeUVAT
```

### 2. Запуск всех сервисов

```bash
docker compose up --build
```

Команда выполняет:
- сборку образов `backend` (Python 3.14 + FastAPI 0.128) и `frontend` (Next.js 16);
- запуск PostgreSQL 18 с автоматическим применением SQL-скриптов (`db/init/`);
- запуск Redis 8;
- ожидание healthcheck-ов (PostgreSQL, Redis, Backend) перед стартом frontend.

> **Фоновый режим:** добавьте флаг `-d` для запуска в detached-режиме:
> ```bash
> docker compose up --build -d
> ```

### 3. Доступ к сервисам

| Сервис | URL | Назначение |
|--------|-----|------------|
| **Frontend** | http://localhost:3000 | Веб-интерфейс |
| **Backend API** | http://localhost:8000 | REST API |
| **Swagger UI** | http://localhost:8000/docs | Интерактивная документация API |
| **PostgreSQL** | localhost:5432 | БД (user: `spp_user`, pass: `spp_pass`, db: `spp_db`) |
| **Redis** | localhost:6379 | Кэш расчётов |

### 4. Остановка и очистка

```bash
# Остановить контейнеры (данные PostgreSQL сохраняются в volume)
docker compose down

# Остановить и удалить volume с данными БД (полный сброс)
docker compose down -v
```

> **PostgreSQL 18:** образ требует mount volume в `/var/lib/postgresql` (не `/data`).  
> При апгрейде с PG 17 выполните `docker compose down -v` перед повторным запуском.

### 5. Просмотр логов

```bash
docker compose logs -f            # все сервисы
docker compose logs -f backend    # только backend
docker compose logs -f frontend   # только frontend
```

### 6. Пересборка после изменений кода

```bash
docker compose up --build
```

Docker Compose автоматически пересобирает только изменённые слои.

---

## Проверка работоспособности

После запуска убедитесь, что все контейнеры в статусе `healthy`:

```bash
docker compose ps
```

Ожидаемый результат - 4 контейнера (`postgres`, `redis`, `backend`, `frontend`), backend и postgres со статусом `(healthy)`.

Проверка API:

```bash
curl http://localhost:8000/health
# {"status":"ok"}

curl http://localhost:8000/api/dates
# {"dates":["2025-01-01","2024-07-01","2024-01-01"]}
```

Откройте http://localhost:3000 - должно отобразиться дерево СПП с комбобоксом дат.

---

## Руководство пользователя

### Выбор даты среза
В верхней части интерфейса - комбобокс «Дата среза». При смене даты дерево СПП автоматически перестраивается на соответствующий исторический срез (SCD Type 2).

### Работа с деревом
- Дерево отображает минимум **3 уровня** вложенности с визуальной иерархией:
  - **Вертикальные линии** слева показывают вложенность (родитель → дети).
  - Бейдж **«Ур.N»** - уровень узла, **«Ветка»** / **«Лист»** - тип узла.
  - **Ветки** (узлы с детьми) выделены серым фоном; **листья** - белым с зелёной полосой.
  - Кнопки **▾/▸** сворачивают и разворачивают поддеревья.
- У каждого узла - чекбокс, код, наименование, статус, привязанные отделы.
- Неактивные элементы недоступны для выбора (чекбокс заблокирован).

### Распределение суммы
1. Выберите **метод распределения** (переключатель над полем суммы):
   - **По листьям** - доля ветки делится поровну между **всеми активными листьями** поддерева.
   - **По уровням** - доля делится между **прямыми потомками** на каждом уровне рекурсивно до листьев.
2. Отметьте один или несколько узлов дерева (можно выбирать ветки любого уровня).
3. Введите сумму в поле «Сумма (₽)».
4. Нажмите **«Выполнить»** - суммы появятся у листьев, родительские узлы покажут агрегированные значения.

### Сохранение варианта
1. После распределения появится блок «Сохранить в БД».
2. Опционально укажите название варианта.
3. Нажмите **«Сохранить в БД»** - расчёт переносится из Redis в PostgreSQL.
4. Вариант появится в правой панели «Сохранённые расчёты» **без перезагрузки страницы**.

### Real-time синхронизация
Откройте http://localhost:3000 в **двух вкладках** браузера. Сохраните расчёт в одной вкладке - список вариантов во второй обновится автоматически (SSE по `session_id`).

### Загрузка и экспорт
- **«Загрузить»** - восстанавливает сохранённый расчёт в активное дерево (дата, суммы, выбранные узлы, метод распределения).
- **«Скачать Excel»** - скачивает `.xlsx` с иерархической нумерацией, суммами и отделами.

---

## Стек технологий

> **Важно:** по ТЗ используются **последние стабильные мажорные версии** (не N-1, которые LLM часто подставляют по умолчанию).  
> Верификация версий: июнь 2026 — [python.org](https://www.python.org/downloads/), [nextjs.org](https://nextjs.org/blog/next-16), [postgresql.org](https://www.postgresql.org/), [redis.io](https://redis.io/docs/latest/).

| Компонент | Версия | Было в v1 (ошибка) | Назначение |
|-----------|--------|-------------------|------------|
| **Python** | **3.14** | 3.12 | Backend |
| **FastAPI** | **0.128** | 0.115 | REST API + SSE |
| **Next.js** | **16** | 15 | Frontend (App Router, Turbopack) |
| **React** | **19.2** | 19.0 | UI-компоненты |
| **PostgreSQL** | **18** | 17 | Основная БД |
| **Redis** | **8** | 7 | Кэш расчётов |
| **Node.js** | **22 LTS** | 22 | Сборка frontend (min 20.9+ для Next 16) |
| asyncpg | 0.30 | — | Async PostgreSQL |
| redis (py) | 6.2 | 5.2 | Async Redis client |
| pydantic | 2.12 | 2.10 | Валидация |
| openpyxl | 3.1 | — | Excel |
| pytest | 8.4 | — | Unit-тесты алгоритма |
| Docker Compose | v2 | — | Оркестрация |

Предварительный код-ревью: см. **[CODE_REVIEW.md](./CODE_REVIEW.md)**.

### Запуск тестов

```bash
docker compose run --rm backend pytest -v
```

---

## Архитектура системы

```
┌──────────────────────────────────────────────────────────────┐
│                        Браузер пользователя                   │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  Next.js 16 (React 19.2)                                │ │
│  │  • Комбобокс дат  • Дерево с чекбоксами                 │ │
│  │  • Распределение  • Список расчётов  • SSE-клиент      │ │
│  └──────────────────────┬──────────────────────────────────┘ │
└─────────────────────────┼────────────────────────────────────┘
                          │ REST (JSON) + SSE
                          ▼
┌──────────────────────────────────────────────────────────────┐
│                   FastAPI Backend (Python 3.14)               │
│  ┌────────────┐  ┌──────────────┐  ┌─────────────────────┐ │
│  │ routes/api │  │ routes/sse   │  │ services/           │ │
│  │ tree       │  │ pub/sub по   │  │ tree, distribution, │ │
│  │ distribute │  │ session_id   │  │ calculations, excel │ │
│  │ save/export│  │              │  │                     │ │
│  └─────┬──────┘  └──────────────┘  └──────────┬──────────┘ │
└────────┼───────────────────────────────────────┼─────────────┘
         │                                       │
    ┌────┴────┐                             ┌────┴────┐
    ▼         ▼                             ▼         ▼
 PostgreSQL  Redis                      openpyxl  (Excel)
 (3NF, SCD2) (TTL cache)                  in-memory
```

**Принцип разделения:**
- **PostgreSQL** - источник истины: справочники, история, сохранённые расчёты.
- **Redis** - временное хранилище «черновиков» расчётов (до явного сохранения пользователем).
- **SSE** - push-уведомления клиентам одной сессии без polling.

---

## Схема работы Redis → БД → Real-time

### Этап 1. Распределение → Redis

```
Пользователь → [Выбор узлов + сумма] → POST /api/distribute
                                              │
                                              ▼
                                    Алгоритм распределения
                                    (ветви → листья → агрегация)
                                              │
                                              ▼
                              Redis: SET calc:{uuid} EX 3600
                              { as_of_date, total_amount,
                                selected_ids, snapshot: [...] }
                                              │
                                              ▼
                              Ответ: { redis_id, tree с суммами }
                              → Frontend обновляет дерево
```

- Результат **не попадает** в PostgreSQL автоматически.
- Ключ в Redis: `calc:{uuid}`, TTL = 3600 сек (1 час).
- Snapshot - полное дерево с проставленными суммами в формате JSON.

### Этап 2. Сохранение → PostgreSQL

```
Пользователь → [Сохранить в БД] → POST /api/save { redis_id, session_id }
                                              │
                                              ▼
                              GET calc:{redis_id} из Redis
                              (404 если истёк TTL)
                                              │
                                              ▼
                              INSERT INTO calculation_snapshots
                              (id, session_id, spp_as_of_date,
                               total_amount, selected_spp_ids,
                               snapshot JSONB, status='saved')
                                              │
                                              ▼
                              publish(session_id, "calculation_saved")
```

- Перенос данных - **явное действие** пользователя.
- При успешном INSERT backend публикует SSE-событие.

### Этап 3. Real-time → SSE

```
Frontend (все вкладки с одним session_id)
    │
    ├── EventSource GET /api/events?session_id=...
    │       │
    │       └── слушает event: "calculation_saved"
    │
    └── при получении события → GET /api/calculations?session_id=...
        → обновление списка без reload
```

- `session_id` генерируется на клиенте (`crypto.randomUUID()`) и хранится в `localStorage`.
- SSE выбран вместо WebSocket: задача - однонаправленные уведомления (сервер → клиент), реализация проще, достаточно для синхронизации списка расчётов.

### Этап 4. Экспорт → Excel

```
Пользователь → [Excel] → GET /api/calculations/{id}/export
                              │
                              ▼
                    SELECT snapshot FROM calculation_snapshots
                              │
                              ▼
                    openpyxl: плоская таблица
                    (№ 1.1.2, код, имя, статус, сумма, отделы)
                              │
                              ▼
                    StreamingResponse (.xlsx)
```

---

## Архитектурные решения

| Решение | Обоснование |
|---------|-------------|
| **SCD Type 2** (`spp_versions`) | Хранение полной истории изменений структуры без потери данных. Запрос «дерево на дату X» - один SQL с фильтром `valid_from <= X AND (valid_to IS NULL OR valid_to >= X)`. |
| **Разделение `spp` и `spp_versions`** | Стабильный бизнес-ключ (`code`) отделён от изменяемых атрибутов (имя, статус, родитель). Соответствие 3NF. |
| **Redis как промежуточный слой** | Расчёт можно «примерить» без записи в БД. Снижает нагрузку на PostgreSQL, даёт TTL для автоочистки неиспользованных черновиков. |
| **JSONB для snapshot** | Полный снимок дерева с суммами сохраняется «как есть» - загрузка расчёта не требует повторного вычисления. |
| **SSE вместо WebSocket** | Однонаправленный push достаточен для обновления списка. Не нужен протокол ping/pong, проще масштабировать. |
| **session_id в localStorage** | Идентификация пользовательской сессии без JWT/авторизации (прототип). Все вкладки одного браузера синхронизированы. |
| **FastAPI + asyncpg** | Асинхронный I/O для PostgreSQL и Redis - эффективная обработка concurrent-запросов. |
| **Next.js App Router** | Server/Client components, standalone output для компактного Docker-образа. |
| **Healthchecks в docker-compose** | Backend стартует только после готовности PostgreSQL и Redis; frontend - после backend. |
| **SQL init scripts** | Схема и seed-данные применяются автоматически при первом запуске PostgreSQL (`/docker-entrypoint-initdb.d/`). |

---

## База данных (PostgreSQL, 3NF)

### ER-описание

```
spp (id, code)
  │
  ├──< spp_versions (spp_id, name, parent_spp_id, status, valid_from, valid_to)
  │
  └──< spp_department_links >── departments (id, code, name)

calculation_snapshots (id UUID, session_id, created_at, status,
                       spp_as_of_date, total_amount, selected_spp_ids[], snapshot JSONB)
```

### Таблицы

| Таблица | Назначение | Ключевые поля |
|---------|------------|---------------|
| `spp` | Стабильные бизнес-ключи элементов СПП | `id`, `code` (UNIQUE) |
| `spp_versions` | SCD Type 2: история структуры | `spp_id`, `name`, `parent_spp_id`, `status`, `valid_from`, `valid_to` |
| `departments` | Справочник отделов | `id`, `code`, `name` |
| `spp_department_links` | Связь M:N отделов и СПП | `spp_id`, `department_id`, `valid_from`, `valid_to` |
| `calculation_snapshots` | Сохранённые расчёты | `snapshot` (JSONB), `session_id`, `spp_as_of_date`, `status` |

### Соответствие 3NF

- Каждая таблица имеет первичный ключ.
- Нет повторяющихся групп (1NF).
- Все неключевые атрибуты зависят от всего первичного ключа (2NF).
- Нет транзитивных зависимостей: имя/статус/родитель хранятся в `spp_versions`, а не в `spp` (3NF).

### Демо-данные (seed)

Файл `db/init/02_seed.sql` наполняет БД при первом запуске:

- **3 уровня** вложенности: Капитальные затраты → Строительство/Оборудование → Здания/Станки/…
- **3 исторических среза:**
  - `2024-01-01` - начальная структура, «Транспортное оборуд.» неактивно
  - `2024-07-01` - «Каркас здания» деактивирован, транспорт активирован
  - `2025-01-01` - текущая структура, все элементы активны
- **5 отделов** с привязкой к элементам СПП
- Кейсы для проверки алгоритма: неактивные узлы, изменение иерархии между срезами

---

## Backend (Python / FastAPI)

CRUD-операции **не реализованы** (по ТЗ не требуются). Backend предоставляет:

| Функция | Реализация |
|---------|------------|
| Актуальная структура дерева | `GET /api/tree?as_of_date=` - SQL-запрос к `spp_versions` + сборка дерева |
| Список дат изменений | `GET /api/dates` - DISTINCT `valid_from` из `spp_versions` |
| Алгоритм распределения | `POST /api/distribute` → Redis |
| Сохранение в БД | `POST /api/save` → Redis → PostgreSQL |
| Real-time уведомления | SSE `/api/events?session_id=` |
| Экспорт Excel | `GET /api/calculations/{id}/export` → openpyxl |

---

## Frontend (Next.js / React)

| Требование ТЗ | Реализация |
|---------------|------------|
| Комбобокс дат | `<select>` с автоматической перезагрузкой дерева |
| Дерево 3+ уровней с чекбоксами | Рекурсивный `SppTree` с уровнями, линиями связи, сворачиванием |
| Переключатель метода распределения | «По листьям» / «По уровням» |
| Поле суммы + кнопка «Выполнить» | Блок «Распределение суммы» |
| Визуальное обновление дерева | Ответ `/api/distribute` содержит tree с суммами |
| Сохранение без reload | POST `/api/save` + SSE-обновление списка |
| Список сохранённых расчётов | Правая панель `CalculationsList` (с указанием метода) |
| Загрузка расчёта в дерево | GET `/api/calculations/{id}` |
| Скачивание Excel | Кнопка **«Скачать Excel»** → GET `/api/calculations/{id}/export` |

---

## Алгоритм распределения суммы

Поддерживаются **два метода** (переключаются в UI и передаются как `distribution_mode`):

### Метод 1: «По листьям» (`leaves`)

```
1. Разделить total_amount поровну между selected_ids
2. Для каждой выбранной ветки:
   a. Найти все активные листья поддерева
   b. Разделить долю ветки поровну между листьями
3. Агрегировать суммы снизу вверх в родителях
4. Округление ROUND_HALF_UP до 2 знаков
```

### Метод 2: «По уровням» (`recursive`)

```
1. Разделить total_amount поровну между selected_ids
2. Для каждой выбранной ветки:
   a. Разделить долю между прямыми активными потомками
   b. Для каждого потомка-ветки - повторить рекурсивно до листьев
3. Агрегировать суммы снизу вверх в родителях
4. Округление ROUND_HALF_UP до 2 знаков
```

**Пример различия** (ветка 100 ₽, 1 лист у одного ребёнка и 3 листа у другого):
- **По листьям:** 4 листа × 25 ₽
- **По уровням:** 50 ₽ → 1 лист; 50 ₽ → 3 листа × ~16.67 ₽

**Пример (по листьям):** сумма 100 000, выбраны «Строительство» и «Оборудование»:
- 50 000 → все листья под «Строительство»
- 50 000 → все листья под «Оборудование»
- «Капитальные затраты» = 100 000 (агрегация)

Неактивные узлы **исключаются** из распределения. Выбранный метод сохраняется в Redis и PostgreSQL (`distribution_mode`).

---

## API-эндпоинты

| Метод | Путь | Описание | Тело запроса |
|-------|------|----------|--------------|
| GET | `/health` | Healthcheck | - |
| GET | `/api/dates` | Список дат изменений | - |
| GET | `/api/tree?as_of_date=YYYY-MM-DD` | Дерево СПП на дату | - |
| POST | `/api/distribute` | Распределение → Redis | `{ selected_ids, total_amount, as_of_date, distribution_mode? }` |
| POST | `/api/save` | Redis → PostgreSQL | `{ redis_id, session_id, label? }` |
| GET | `/api/calculations?session_id=` | Список расчётов | - |
| GET | `/api/calculations/{id}` | Загрузка расчёта | - |
| GET | `/api/calculations/{id}/export` | Скачать Excel | - |
| GET | `/api/events?session_id=` | SSE-подписка | - |

Полная интерактивная документация: http://localhost:8000/docs

---

## Структура проекта

```
TestovoeUVAT/
├── docker-compose.yml          # Оркестрация (postgres, redis, backend, frontend)
├── README.md
├── .gitignore
├── db/
│   └── init/
│       ├── 01_schema.sql     # DDL: таблицы, индексы, типы
│       └── 02_seed.sql       # Демо-данные
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py             # FastAPI app, CORS, lifespan
│       ├── config.py           # Settings (env vars)
│       ├── database.py         # asyncpg pool
│       ├── redis_client.py     # Redis operations
│       ├── schemas.py          # Pydantic models
│       ├── core/               # exceptions, dependencies
│       ├── routes/
│       │   ├── api.py          # REST endpoints
│       │   └── sse.py          # SSE pub/sub
│       └── services/
│           ├── tree.py         # Tree builder from DB
│           ├── distribution.py # Distribution algorithm
│           ├── calculations.py # DB persistence
│           └── excel_export.py # openpyxl generator
│   └── tests/                  # pytest
├── docs/
│   └── AI_PROMPTS.md           # 14 промптов (полные тексты)
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── next.config.ts
    └── src/
        ├── hooks/
        │   └── useSseCalculations.ts
        ├── app/
        │   ├── layout.tsx
        │   ├── page.tsx        # Main page (client component)
        │   └── globals.css
        ├── components/
        │   ├── SppTree.tsx     # Recursive tree with checkboxes
        │   └── CalculationsList.tsx
        └── lib/
            ├── api.ts          # API client
            └── utils.ts        # session_id, formatters
```

---

## Техническая самопрезентация (AI-workflow)

> Использование AI-ассистентов в работе - осознанный инженерный процесс: ассистент генерирует каркас и типовые решения, разработчик проверяет, адаптирует и интегрирует код под конкретные требования ТЗ.

### Применённые инструменты

| Инструмент | Роль в проекте |
|------------|----------------|
| **Cursor IDE** | Основная среда разработки с интегрированным AI-агентом |
| **Claude (Auto agent в Cursor)** | Генерация архитектуры, SQL-схемы, backend/frontend кода, Docker-конфигурации, README |
| **Docker Desktop** | Сборка и запуск контейнеров, проверка healthchecks |
| **Swagger UI** (`/docs`) | Ручное тестирование API-эндпоинтов |
| **Git + GitHub** | Версионирование, публикация в публичный репозиторий |
| **Браузер (DevTools)** | Тестирование UI, SSE-событий в Network tab |

### Методология работы с промптами

Каждый промпт строится по схеме **Контекст → Ограничения → Best practices → Критерии приёмки**.  
Цель — не получить «скучный CRUD-код», а осмысленную архитектуру с проверяемым результатом.

**Полные тексты всех 14 промптов:** [docs/AI_PROMPTS.md](./docs/AI_PROMPTS.md)

| # | Промпт | Best practices в промпте |
|---|--------|--------------------------|
| 1 | Архитектура и выбор стека | ADR-таблица, layered architecture, последние мажорные версии |
| 2 | Верификация версий | Аудит зависимостей vs сайты вендоров, таблица breaking changes |
| 3 | Проектирование БД | 3NF, SCD2, CHECK/indexes, без плоской parent_id таблицы |
| 4 | Seed-данные | Осмысленные кейсы, комментарии в SQL, детерминированные ID |
| 5 | Алгоритм распределения | Pure functions, Decimal, domain exceptions, 2 режима |
| 6 | Unit-тесты pytest | Factory fixtures, без моков БД, 5 сценариев |
| 7 | Backend API | routes/services split, Depends, lifespan, exception handler |
| 8 | Redis → PG → SSE | Трёхэтапный поток, 404 на expired, sequence diagram |
| 9 | Excel openpyxl | StreamingResponse, иерархическая нумерация, стили |
| 10 | Дерево СПП (UX) | a11y role=tree, визуальная иерархия, бейджи Ур./Ветка/Лист |
| 11 | Frontend hooks | useSseCalculations, useCallback, разделение UI и data |
| 12 | Docker Compose | healthchecks, PG18 volume path, non-root user |
| 13 | Код-ревью | Чеклист ТЗ, CODE_REVIEW.md с ✅/⚠️/❌ |
| 14 | Рефакторинг после ревью | Инженерный контроль: AI vs ручная проверка |

#### Пример промпта (№5 — ядро бизнес-логики)

```
Реализуй на Python 3.14 два режима каскадного распределения суммы:

Режим leaves: доля ветки → поровну между ВСЕМИ активными листьями поддерева.
Режим recursive: доля → между прямыми потомками на каждом уровне до листьев.

Best practices:
- Pure functions, Decimal + ROUND_HALF_UP
- Domain exceptions вместо голых ValueError
- Unit-тесты pytest с фикстурами дерева
- Type hints, docstrings
- Запрещено: giant-if, magic numbers, потеря копеек

Критерии приёмки: 5 тестов PASS, сумма листьев = total_amount.
```

#### Пример промпта (№7 — backend, не скучный CRUD)

```
FastAPI 0.128: routes/ = HTTP only, services/ = бизнес-логика.

Best practices:
- FastAPI Depends (core/dependencies.py)
- Pydantic v2 Settings из env
- Global exception handler для SppError
- lifespan init/close pool + redis
- async/await, OpenAPI descriptions
- SSE pub/sub + Redis TTL

Не генерируй монолитный main.py на 500 строк.
```

#### Пример промпта (№10 — frontend UX)

```
Next.js 16: дерево СПП — не плоский список!

Best practices:
- role="tree", aria-expanded, сворачивание поддеревьев
- Бейджи «Ур.N», «Ветка»/«Лист», линии связи родитель→ребёнок
- Custom hook useSseCalculations
- Intl.NumberFormat для сумм
- Переключатель leaves/recursive с hint-текстом
```

### Как проверял и интегрировал сгенерированный код

### Процесс проверки и интеграции

| # | Компонент | Что проверял | Как дорабатывал |
|---|-----------|--------------|-----------------|
| 1 | **SQL-схема** | 3NF, temporal queries, seed-данные | Добавил индексы, CHECK-constraints, 3 среза с разными статусами |
| 2 | **Алгоритм** | 100 000 ÷ 2/3 ветки, только листья, неактивные узлы | Функция `_split_amount` с распределением остатка по 0.01 |
| 3 | **Redis** | TTL, GET/SET, 404 при expired | `save_calculation` / `get_calculation` с prefix `calc:` |
| 4 | **PostgreSQL save** | JSONB корректность, UUID primary key | Проверил через Swagger POST /api/save → SELECT из БД |
| 5 | **SSE** | 2 вкладки, одна session_id | DevTools → Network → EventStream, событие `calculation_saved` |
| 6 | **Excel** | Нумерация 1, 1.1, 1.1.1, суммы, отделы | Скачал файл, открыл в Excel, сверил иерархию |
| 7 | **Frontend** | Смена дат, чекбоксы, disabled для inactive | Ручное тестирование всех 3 дат среза |
| 8 | **Docker** | `docker compose up --build`, healthchecks | Запуск Docker Desktop, проверка `docker compose ps` |
| 9 | **Git** | Push в публичный репозиторий | `git init`, branch `main`, push to GitHub |
| 10 | **Версии стека** | Сверка с официальными сайтами | Python 3.14, PG 18, Redis 8, Next 16 |
| 11 | **Код-ревью** | Чеклист ТЗ | `CODE_REVIEW.md` |
| 12 | **Unit-тесты** | `pytest tests/` | 5 тестов distribution |

### Демонстрация инженерного контроля

1. **Принял обратную связь по версиям** — обновил стек с N-1 на последние мажорные релизы, задокументировал в README и CODE_REVIEW.md.

2. **Не принял «как есть»** — AI предложил WebSocket, выбрал SSE; AI предложил Python 3.12/Next 15 — сверил с документацией и обновил.

3. **Проверил бизнес-логику** — алгоритм покрыт unit-тестами (`pytest`, 5 тестов); остаток округления не теряется.

4. **Best practices** — domain exceptions, FastAPI Depends, custom hooks, разделение слоёв.

5. **Адаптировал под Windows** — `name:` в docker-compose, PG 18 volume mount в `/var/lib/postgresql`.

6. **Документировал решения** — README, CODE_REVIEW.md, таблица версий с обоснованием.

7. **Проверил end-to-end** — полный цикл: дата → распределение (2 режима) → save → SSE → load → Excel.
