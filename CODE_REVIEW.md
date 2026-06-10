# Предварительный код-ревью (соответствие ТЗ)

> Совместный анализ с LLM после обратной связи по версиям стека.  
> Дата ревью: июнь 2026.

## 1. Стек — последние мажорные версии

| Компонент | Было (v1) | Стало (v2) | Источник |
|-----------|-----------|------------|----------|
| Python | 3.12 | **3.14** | python.org/downloads |
| FastAPI | 0.115 | **0.128** | pypi.org |
| Next.js | 15 | **16** | nextjs.org/blog/next-16 |
| React | 19.0 | **19.2** | nextjs.org/blog/next-16 |
| PostgreSQL | 17 | **18** | postgresql.org |
| Redis | 7 | **8** | redis.io |
| Node.js (Docker) | 22 | **22 LTS** | nextjs.org (min 20.9+) |

**Вывод:** первоначальная сдача использовала «привычные для LLM» версии (N-1/N-2). Исправлено на актуальные стабильные мажорные релизы.

---

## 2. Чеклист требований ТЗ

### База данных — ✅

| Требование | Статус | Где |
|------------|--------|-----|
| PostgreSQL 3NF | ✅ | `db/init/01_schema.sql` |
| 3+ уровня СПП | ✅ | 4 уровня в seed |
| Статус Действующий/Недействующий | ✅ | ENUM `spp_status` |
| SCD Type 2 | ✅ | `spp_versions.valid_from/valid_to` |
| Справочник отделов | ✅ | `departments` |
| Связи M:N | ✅ | `spp_department_links` |
| JSONB snapshot + метаданные | ✅ | `calculation_snapshots` |
| SQL seed при инициализации | ✅ | `02_seed.sql` |

**Замечание:** ссылка на версию СПП — `spp_as_of_date` (DATE), не FK на `spp_versions.id`. Для прототипа допустимо.

### Backend — ✅

| Требование | Статус | Где |
|------------|--------|-----|
| Без CRUD | ✅ | Только read + distribute/save |
| API дерева и дат | ✅ | `/api/tree`, `/api/dates` |
| Алгоритм распределения | ✅ | `services/distribution.py` |
| Округление 2 знака | ✅ | `ROUND_HALF_UP` |
| Redis UUID + TTL | ✅ | `redis_client.py` |
| Redis → PostgreSQL | ✅ | `POST /api/save` |
| SSE по session_id | ✅ | `routes/sse.py` |
| Excel openpyxl | ✅ | `services/excel_export.py` |

### Frontend — ✅

| Требование | Статус |
|------------|--------|
| Комбобокс дат | ✅ |
| Дерево 3+ уровней + чекбоксы | ✅ |
| Распределение + «Выполнить» | ✅ |
| Сохранение без reload | ✅ |
| SSE синхронизация | ✅ |
| Список / загрузка / Excel | ✅ |

### Docker и README — ✅

| Требование | Статус |
|------------|--------|
| `docker compose up --build` | ✅ |
| Публичный Git | ✅ |
| README: запуск, Redis→БД→SSE | ✅ |
| AI-workflow блок | ✅ |

---

## 3. Качество кода (best practices, v2)

| Практика | Реализация |
|----------|------------|
| Разделение слоёв | `routes/` → `services/` → DB/Redis |
| Domain exceptions | `app/core/exceptions.py` + handler |
| Dependency injection | `app/core/dependencies.py` (FastAPI Depends) |
| Типизация | Pydantic v2, TypeScript strict |
| Unit-тесты алгоритма | `backend/tests/test_distribution.py` |
| React hooks | `hooks/useSseCalculations.ts` |
| Конфиг через env | `pydantic-settings` |
| Healthchecks | Docker Compose |

### Что можно улучшить в production

- E2E-тесты (Playwright)
- Миграции через Alembic вместо init-скриптов
- JWT вместо localStorage session_id
- Rate limiting, structured logging (structlog)
- FK `spp_version_id` вместо `spp_as_of_date`

---

## 4. Риски при обновлении стека

| Риск | Митигация |
|------|-----------|
| Next.js 16 breaking changes | App Router, client components — совместимы |
| Python 3.14 | Стабильный релиз 3.14.5 (май 2026) |
| PostgreSQL 18 | Обратная совместимость SQL-схемы |
| Redis 8 | redis-py 6.x, протокол совместим |

---

## 5. Итог

**Функционально** задание выполнено полностью.  
**Критичный пробел v1** — устаревшие мажорные версии стека.  
**v2** — версии обновлены, добавлены тесты, domain exceptions, hooks, расширен AI-workflow в README.
