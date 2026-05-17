# MVP Project Structure

## Рекомендуемый формат репозитория

```text
AI_proj/
  frontend/                  # Next.js приложение
  backend/                   # Python FastAPI сервис
  flux_gateway/              # локальный proxy/adaptor для ComfyUI + FLUX
  docs/                      # архитектура, ТЗ, заметки
  infra/                     # docker-compose и инфраструктурные файлы
```

## Детальная структура

```text
frontend/
  src/
    app/
    components/
    features/
    lib/
  public/
  package.json
  .env.example

backend/
  app/
    api/
      routes/
    core/
    db/
    models/
    schemas/
    services/
    integrations/
    utils/
    main.py
  tests/
  pyproject.toml
  .env.example

infra/
  docker-compose.yml
```

## Назначение каталогов
- `frontend/src/app` — маршруты и страницы Next.js;
- `frontend/src/features` — бизнес-фичи: auth, upload, generation, cabinet;
- `backend/app/api/routes` — HTTP endpoints;
- `backend/app/services` — бизнес-логика;
- `backend/app/integrations` — провайдеры AI и storage;
- `backend/app/models` — ORM-модели;
- `backend/app/schemas` — Pydantic-схемы;
- `backend/app/core` — конфигурация, безопасность, зависимости;
- `backend/app/db` — инициализация БД и миграции;
- `infra` — локальный запуск PostgreSQL/MinIO и связанных сервисов.

## Почему такой вариант оптимален
- frontend и backend можно развивать независимо;
- Python backend удобно изолирован от Next.js;
- AI-интеграции и storage проще держать внутри backend service layer;
- структура подходит и для MVP, и для дальнейшего роста.
