from pathlib import Path

p = Path(__file__).resolve().parent.parent / "README.md"
text = p.read_text(encoding="utf-8")
start = text.index("### Примеры рабочих промтов")
end = text.index("### Процесс проверки и интеграции")

new = """### Методология работы с промптами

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

"""

p.write_text(text[:start] + new + text[end:], encoding="utf-8")
print("Updated README.md")
