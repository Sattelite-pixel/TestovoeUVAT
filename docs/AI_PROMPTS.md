# Рабочие промпты (14 шт.) — полные тексты

> Каждый промпт: **Контекст → Ограничения → Best practices → Критерии приёмки**  
> Цель — не «скучный CRUD-код», а осмысленная архитектура с проверяемым результатом.

---

## Промпт 1 — архитектура и выбор стека

```
Спроектируй архитектуру микросервиса управления СПП:
Python 3.14, FastAPI 0.128, Next.js 16, React 19.2, PostgreSQL 18, Redis 8, Docker Compose.

ОБЯЗАТЕЛЬНО: последние СТАБИЛЬНЫЕ мажорные версии (не N-1 из training data LLM).
Сверь версии с python.org, nextjs.org, postgresql.org, redis.io.

Best practices:
- Layered architecture: routes → services → repositories
- Redis как черновик, PostgreSQL как source of truth
- SSE вместо WebSocket (обоснуй выбор)
- ADR-таблица: решение | альтернатива | почему выбрано
- Диаграмма потока Redis → БД → Real-time

Критерии приёмки: один docker compose up, healthchecks, README с обоснованием.
```

**Результат:** `docker-compose.yml`, схема в README.  
**Доработка:** сверил версии вручную; PG 18 потребовал volume в `/var/lib/postgresql`.

---

## Промпт 2 — верификация версий

```
Проведи аудит всех зависимостей проекта. LLM часто подставляет устаревшие версии.

Для каждого компонента укажи:
- Текущая версия в проекте
- Последняя стабильная мажорная на сайте вендора
- Breaking changes при апгрейде
- Действие: обновить / оставить / мигрировать

Компоненты: Python, FastAPI, Next.js, React, PostgreSQL, Redis, asyncpg, redis-py, pydantic.
Оформи таблицу в README и CODE_REVIEW.md.
```

---

## Промпт 3 — проектирование БД (3NF + SCD Type 2)

```
Спроектируй PostgreSQL 18-схему в 3NF для иерархического справочника СПП.

Сущности:
- spp (стабильный business key), spp_versions (SCD Type 2)
- departments, spp_department_links (M:N)
- calculation_snapshots (JSONB + session_id, status, spp_as_of_date, distribution_mode)

Best practices:
- Нормализация до 3NF, без транзитивных зависимостей
- ENUM для статусов, CHECK valid_to > valid_from
- Индексы на (valid_from, valid_to), session_id
- Комментарии SQL к неочевидным constraint'ам
- Seed: 4 уровня, 3 исторических среза, неактивные элементы
- Именование snake_case, единый стиль

Не генерируй «плоскую» таблицу с parent_id без версионирования.
```

---

## Промпт 4 — seed-данные и тестовые кейсы

```
Наполни seed-данные для демонстрации всех сценариев ТЗ:

Кейсы:
1. 3+ уровня вложенности (фактически 4)
2. 3 даты среза с РАЗНЫМИ статусами элементов между срезами
3. Неактивные узлы — нельзя выбрать в UI
4. Разная глубина веток (для сравнения leaves vs recursive)
5. Привязка отделов к элементам

Best practices:
- Осмысленные русские наименования (не Lorem ipsum)
- Детерминированные ID для воспроизводимости тестов
- Комментарии в SQL: «кейс: транспорт неактивен на 2024-01-01»
```

---

## Промпт 5 — алгоритм распределения

```
Реализуй на Python 3.14 два режима каскадного распределения суммы:

Режим leaves: доля ветки → поровну между ВСЕМИ активными листьями поддерева.
Режим recursive: доля → между прямыми потомками на каждом уровне до листьев.
Общее: деление между выбранными ветками, агрегация в родителях, ROUND_HALF_UP до 2 знаков.

Best practices:
- Pure functions без side effects
- Decimal, не float
- _split_amount с корректным распределением остатка (0.01)
- Type hints, docstrings
- Domain exceptions (InactiveElementError, ElementNotFoundError)
- Неактивные узлы исключать

Запрещено: один giant-if, magic numbers, потеря копеек при округлении.
```

---

## Промпт 6 — unit-тесты алгоритма

```
Напиши pytest-тесты для distribution.py. Покрой:

1. Сумма листьев = total_amount (не сумма всех узлов с агрегацией!)
2. leaves: равные доли между листьями
3. recursive ≠ leaves на несимметричном дереве
4. inactive node → ValueError/DomainError
5. Агрегация родителей при выборе двух веток

Best practices:
- Фикстуры дерева через factory-функцию _node()
- Понятные имена тестов test_*
- Без моков БД — чистая бизнес-логика
- pytest.ini с asyncio_mode=auto

Запуск: docker compose run --rm backend pytest -v
```

---

## Промпт 7 — backend API (FastAPI, слои, DI)

```
Создай FastAPI 0.128 backend без CRUD (по ТЗ):

Эндпоинты: /dates, /tree, /distribute, /save, /calculations, /export, /events (SSE).

Best practices:
- routes/ — только HTTP, services/ — бизнес-логика
- FastAPI Depends для asyncpg pool и redis (core/dependencies.py)
- Pydantic v2 Settings из env-переменных
- Global exception handler для SppError
- lifespan для init/close pool и redis
- CORS, /health для Docker healthcheck
- async/await везде, без blocking calls
- OpenAPI tags и описания эндпоинтов

Redis: UUID + TTL 3600, prefix calc:
SSE: pub/sub по session_id, heartbeat ping каждые 30с
```

---

## Промпт 8 — Redis → PostgreSQL → SSE

```
Реализуй трёхэтапный поток данных:

1. POST /distribute → Redis (черновик, TTL)
2. POST /save → PostgreSQL JSONB (явное сохранение)
3. SSE publish → все клиенты session_id

Best practices:
- 404 при expired Redis key с понятным сообщением
- Транзакционный INSERT в PG
- SSE: JSON-сериализация data, event types (connected, calculation_saved, ping)
- distribution_mode сохранять в Redis и PG
- Не дублировать snapshot в двух форматах

Нарисуй sequence diagram в README.
```

---

## Промпт 9 — Excel-экспорт (openpyxl)

```
Генерация Excel через openpyxl по ID сохранённого расчёта:

Колонки: № (1.1.2), Код, Наименование, Статус, Сумма, Отделы.
Статусы на русском: Действующий / Недействующий.
Суммы: number_format #,##0.00.

Best practices:
- StreamingResponse, не писать на диск
- flatten tree рекурсивно с prefix нумерации
- Стили заголовков (fill, font) — читаемый отчёт
- Только сохранённые в PG варианты (не Redis draft)
```

---

## Промпт 10 — frontend: дерево СПП (UX + a11y)

```
Next.js 16 + React 19.2: рекурсивное дерево СПП с чекбоксами.

UX (не «плоский список»):
- Визуальная иерархия: линии связи, отступы, сворачивание ▾/▸
- Бейджи «Ур.N», «Ветка» / «Лист» — сразу видно родитель/ребёнок
- Ветки — серый фон, листья — зелёная полоса
- Неактивные: disabled checkbox + opacity

Best practices:
- role="tree", role="treeitem", aria-expanded
- Рекурсивный компонент SppTree + TreeNodeItem
- formatAmount через Intl.NumberFormat('ru-RU')
- collectSelectedIds: выбранный родитель исключает детей из selected
```

---

## Промпт 11 — frontend: hooks и разделение логики

```
Вынеси логику из page.tsx в custom hooks. Не оставляй 300+ строк в одном файле.

Hooks:
- useSseCalculations(sessionId, onRefresh) — EventSource
- useSppWorkspace() — state: tree, dates, checked, distribute, save

Best practices:
- useCallback для стабильных коллбеков
- Типизация через interfaces из lib/api.ts
- Error state с понятными сообщениями пользователю
- loading/busy flags для кнопок
- Переключатель distribution_mode с hint-текстом

Комбобокс дат → перезагрузка дерева без full page reload.
```

---

## Промпт 12 — Docker Compose (reproducible build)

```
Упакуй в Docker Compose одной командой:

Сервисы: postgres:18-alpine, redis:8-alpine, backend (Python 3.14), frontend (Next 16 standalone).

Best practices:
- healthchecks + depends_on: condition: service_healthy
- PG 18: volume mount в /var/lib/postgresql (не /data!)
- Python 3.14: build-essential для asyncpg wheel
- NEXT_PUBLIC_API_URL как build arg
- name: project в compose (fix кириллического пути Windows)
- .dockerignore, non-root user для frontend (nextjs)

Проверь: docker compose up --build на чистой машине.
```

---

## Промпт 13 — предварительный код-ревью

```
Совместно проведи код-ревью репозитория на соответствие ТЗ.

Чеклист:
□ PostgreSQL 3NF, SCD2, JSONB, seed
□ Backend: API, алгоритм, Redis TTL, SSE, Excel
□ Frontend: даты, дерево, распределение, sync, Excel
□ Docker one-command
□ README: запуск, Redis→БД→SSE, AI-workflow
□ Версии стека — последние мажорные
□ Best practices — не «скучный код»

Формат: CODE_REVIEW.md с таблицами ✅/⚠️/❌, gaps, рекомендации для production.
```

---

## Промпт 14 — рефакторинг после ревью

```
По результатам CODE_REVIEW.md и обратной связи ревьюера:

1. Обнови все версии стека до последних мажорных
2. Добавь недостающие best practices (exceptions, Depends, pytest, hooks)
3. Исправь PG 18 volume path
4. Расширь README: 14 промптов с best practices, таблица версий
5. Не принимай код LLM «как есть» — каждое изменение обоснуй

После каждого пункта: что сгенерировал AI, что проверил вручную, что изменил.
```
