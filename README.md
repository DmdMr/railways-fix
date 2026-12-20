# RailFlow — Журнал отгрузки и маневров

Локальное веб-приложение для учета отгрузки, выгрузки и маневровых операций на путях и фронтах погрузки.

## Стек технологий

- **Бэкенд:** Python 3.15, FastAPI, SQLAlchemy 2.0, Alembic, SQLite (`jom.db`)
- **Фронтенд:** SvelteKit (планируется в папке `frontend/`)
- **Документация API:** Swagger UI (`/docs`) и OpenAPI (`/openapi.json`)

## Структура проекта

```text
railways-things/
├── backend/
│   ├── alembic/          # Миграции БД и env.py
│   ├── app/
│   │   ├── models/       # Модели SQLAlchemy (справочники, задачи, аудит, удаленные задачи)
│   │   ├── routers/      # Роутеры FastAPI (references, tasks)
│   │   ├── schemas/      # Схемы валидации Pydantic
│   │   └── main.py       # Точка входа FastAPI, CORS и /health
│   ├── seed.py           # Скрипт заполнения БД тестовыми данными
│   └── jom.db            # Локальная база SQLite (создается миграциями)
└── frontend/             # Клиентское приложение SvelteKit