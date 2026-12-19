# Relay repository instructions

## Project shape

- Relay is a two-process web application:
  - `backend/`: Python 3.12 FastAPI service using async SQLAlchemy/PostgreSQL and Redis-backed refresh sessions.
  - `frontend/`: React 19, TypeScript, and Vite.
- The backend API is rooted at `/api/v1`. Authentication routes are under `/api/v1/auth`; school management routes are under `/api/v1/school`.
- Backend startup creates SQLAlchemy metadata tables and closes Redis/PostgreSQL resources through the FastAPI lifespan in `backend/app/main.py`.
- The queue, worker, and messaging-provider layers described in `README.md` are not implemented yet. Do not assume APIs or directories exist for them.

## Backend

### Setup and run

Run backend commands from `backend/` because Pydantic loads `backend/.env` relative to the current working directory.

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

Required settings include `DB_URL`, `DB_TEST_URL`, `JWT_SECRET_KEY`, and optionally `JWT_ALGORITHM`, token TTLs, and `REDIS_URL`. Use `backend/.env.example` as the shape reference; never commit populated `.env` files or secrets.

API docs are available at `http://127.0.0.1:8000/docs`.

### Tests and lint

```bash
cd backend
uv run python -m pytest                              # full suite
uv run python -m pytest tests/test_hasher.py -q      # one test module
uv run python -m pytest tests/test_hasher.py::test_hash_password -q  # one test
uv run ruff check app tests                          # lint
uv run ruff format app tests                         # format
```

The pytest session fixture in `backend/tests/conftest.py` upgrades the database selected by `DB_TEST_URL` with Alembic before tests. Database-backed test fixtures use an async SQLAlchemy session and truncate `users` with identity reset after each test.

For direct Alembic operations:

```bash
cd backend
uv run alembic upgrade head
uv run alembic -x db=test upgrade head
uv run alembic revision --autogenerate -m "describe the change"
```

### Backend conventions

- Request handling follows `api/v1/endpoints` -> `services` -> `models/schemas`/Redis. Endpoints should stay thin and depend on `get_session` for database access.
- Use async SQLAlchemy sessions and `AsyncSessionLocal`; service methods receive `AsyncSession` explicitly where database work is required.
- Pydantic models belong in `app/schemas/`; SQLAlchemy 2.0 mapped models belong in `app/models/`, all inheriting `app.models.base.Base`.
- Domain/application failures are custom exceptions in `app/custom_exceptions/`. Register each new exception and its JSON/HTTP behavior in `app/core/exception_handlers.py`; do not silently translate it to a generic `500`.
- Authentication state is split between PostgreSQL users and Redis sessions. Access tokens contain user and school IDs; protected dependencies verify those claims still match a database user.
- Refresh tokens are HTTP-only cookies at `/api/v1/auth`; Redis session rotation/revocation logic and Lua scripts live under `app/core`, `app/services/refresh_session.py`, `app/services/logout.py`, and `app/scripts/`.
- Normalize authentication and registration emails with `strip().lower()` before lookup or persistence.
- Preserve the school/user tenancy relationship: `User.school_id` is the foreign key that ties protected operations to the current school.

## Frontend

```bash
cd frontend
npm install
npm run dev
npm run lint
npm run build
npm run preview
```

There is no frontend test script or test framework configured in `package.json`.

The frontend is currently a minimal Vite entry point: `src/main.tsx` mounts `App.tsx`, and global styles/assets live alongside it in `src/`.
