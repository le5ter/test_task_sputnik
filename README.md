## Тестовое задание на позицию Fullstack разработчика (Python + React)

MVP файлообменника: загрузка файлов, проверка на подозрительный контент, алерты.

### Что сделано

- Рефакторинг бэкенда в слоистую архитектуру (`api`, `services`, `repositories`, `tasks`, …)
- Оптимизация Celery-пайплайна через `chain`
- Пагинация API файлов и алертов
- Рефакторинг фронтенда на слои (`api`, `hooks`, `components`, `types`, `utils`)
- Backend-тесты (pytest)

---

### Быстрый старт (Docker)

1. Создайте файл `.env` в корне проекта:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

2. Запустите сервисы:

```bash
docker compose -f docker-compose.dev.yml up --build
```

3. Примените миграции:

```bash
docker exec -it backend alembic upgrade head
```

4. Откройте:
   - **Фронт:** http://localhost:3000/test
   - **API docs:** http://localhost:8000/docs

---

### Переменные окружения

| Файл | Назначение |
|------|------------|
| `.env` (корень) | `NEXT_PUBLIC_API_URL` — URL бэкенда для сборки фронтенда |
| `.env.dev` | Postgres, Redis, Celery — для backend-сервисов в Docker |
| `frontend/.env.example` | Пример для локальной разработки фронта (`npm run dev`) |

---

### Локальная разработка

**Backend (тесты):**

```bash
cd backend
uv sync --group dev
uv run pytest -v
```

**Frontend:**

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

---

### Тесты в Docker

```bash
docker exec -w /backend backend uv sync --group dev
docker exec -w /backend backend python -m pytest -v
```

---

### Структура проекта

```
backend/src/
  api/          # HTTP-роуты
  services/     # бизнес-логика
  repositories/ # работа с БД
  tasks/        # Celery (scan → metadata → alert)
  storage/      # файлы на диске

frontend/src/
  api/          # HTTP-клиент
  hooks/        # состояние и polling
  components/   # UI
  types/        # TypeScript-типы
```
