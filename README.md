# FARM Task Lab

A task-management app built with **FastAPI**, **React** and **MongoDB**, adapted by Rodrigo Cabral as a hands-on lab for API development and testing.

Forked from MongoDB Developer Relations’ [FARM Stack To-Do App](https://github.com/mongodb-developer/FARM-Intro). The original project provides the full-stack CRUD example; this fork extends the task API for hands-on testing.

## Choose a branch

| Branch | What you can try |
| --- | --- |
| `main` | Current lab and recommended Playwright target: task CRUD, status, priority, tags, due-date validation, filtering, sorting and pagination. |
| [Swagger lab](https://github.com/RodrigoOBC/farm-task-lab/tree/doc/0001-doc-swagger) | Expanded OpenAPI documentation with request examples, responses and known error cases. |
| [Task API lab](https://github.com/RodrigoOBC/farm-task-lab/tree/feature/US-002/validao-dos-dados-das-tarefas) | Development branch that introduced the expanded task API, now merged into `main`. |

Use `main` for practicing Playwright API tests; the setup below is for that branch. The app and the reusable test template are separate projects.

## Get Started with MongoDB Atlas

This example connects to MongoDB Atlas, the fully managed cloud database. [Register for a free Atlas account](https://www.mongodb.com/cloud/atlas/register?utm_campaign=devrel&utm_source=github&utm_medium=referral&utm_term=learning_fuel&utm_content=farm.intro) to get a free cluster and follow along with this example.

## Features

- Create, read, update, and delete to-do tasks
- Async FastAPI backend with `AsyncMongoClient` (pymongo 4.x)
- React 18 frontend with Ant Design 5 timeline UI
- Auto-refreshing task list (polling every second)
- Starts without demo data by default; a reproducible training dataset is optional
- Swagger UI at `/docs` for interactive API exploration

## Tech Stack

| Layer    | Technology                        | Version |
|----------|-----------------------------------|---------|
| Backend  | FastAPI + uvicorn                 | 0.136+  |
| Database | MongoDB (pymongo AsyncMongoClient)| 4.17+   |
| Frontend | React + Ant Design                | 18 / 5  |
| Runtime  | Python                            | 3.13    |
| Node     | Node.js                           | 22      |

## Architecture Overview

```
Browser (React 18 + antd 5)
        │  fetch /task/
        ▼
FastAPI (uvicorn, port 8000)
  └─ /task  →  apps/todo/routers.py  →  AsyncMongoClient
                                               │
                                        MongoDB :27017
                                        database: farm_intro
                                        collection: tasks
```

## Prerequisites

- Python 3.13+
- Node.js 22+
- Docker 24+ (for local MongoDB)
- MongoDB Atlas cluster **or** local Docker MongoDB

## Quick Start

```bash
# 1. Clone
git clone https://github.com/RodrigoOBC/farm-task-lab.git farm-task-lab
cd farm-task-lab

# 2. MongoDB (from the repository root)
docker compose up -d
docker compose ps

# 3. Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
DB_URL="mongodb://localhost:27017/" DB_NAME="farm_intro" uvicorn main:app --reload
# API ready at http://localhost:8000  •  Swagger UI at http://localhost:8000/docs

# 4. Frontend (new terminal)
cd ../frontend
npm install
npm start
# UI ready at http://localhost:3000
```

The Compose service is intended for local development: MongoDB has no authentication
and is exposed only on `127.0.0.1:27017`. Its data is stored in the `mongodb-data`
Docker volume. Run `docker compose down` from the repository root to stop the
container; the volume and its data are retained. The API connects using
`DB_URL=mongodb://localhost:27017/` and `DB_NAME=farm_intro` as shown above.

## Optional training data

From the repository root, start the local MongoDB with `docker compose up -d`
and use a Python environment with `backend/requirements.txt` installed:

```bash
APP_ENV=development python -m scripts.training_data seed --db-name farm_training
APP_ENV=development python -m scripts.training_data reset --db-name farm_training --confirm-reset
```

**Reset deletes all tasks in the named training database** before restoring
the fixtures. Use a separate database, for example `farm_training_alex`, for
each learner or parallel run. The command connects only to local MongoDB
(`127.0.0.1`; optionally set `--mongo-port`), requires `APP_ENV=development`
or `test`, and refuses database names outside `farm_training[_<name>]`.
It does not expose an HTTP endpoint.

Set `DB_NAME=farm_training` (or the selected training database) when starting
the backend to see the 36 fictional tasks. Repeating `seed` does not overwrite
existing records or create duplicates. Both commands accept
`--reference-date YYYY-MM-DD` for repeatable timestamps; the default is today's
UTC date. When testing whether a task is overdue, the API evaluates against its
current UTC clock.

## Run in Codespaces / Dev Container

From this fork on GitHub, select **Code → Codespaces → Create codespace on main**. To use a lab branch, switch to that branch first.

## Environment Variables

| Variable  | Required | Example                          | Description                     |
|-----------|----------|----------------------------------|---------------------------------|
| `DB_URL`  | Yes      | `mongodb://localhost:27017/`     | MongoDB connection string        |
| `DB_NAME` | Yes      | `farm_intro`                     | Target database name             |
| `HOST`    | No       | `0.0.0.0`                        | uvicorn bind address (default)   |
| `PORT`    | No       | `8000`                           | uvicorn port (default)           |
| `DEBUG_MODE` | No    | `false`                          | Enable uvicorn auto-reload       |

## API Overview

| Method | Path         | Description          |
|--------|--------------|----------------------|
| GET    | `/task/`     | List all tasks       |
| POST   | `/task/`     | Create a task        |
| GET    | `/task/{id}` | Get a single task    |
| PUT    | `/task/{id}` | Update a task        |
| DELETE | `/task/{id}` | Delete a task        |

Full interactive docs: `http://localhost:8000/docs`; OpenAPI schema:
`http://localhost:8000/openapi.json`. The Swagger UI documents request fields,
examples, responses, and errors for each endpoint. Tasks use `_id`, `name`, optional
`description`, `status`, `priority`, `tags`, `due_date`, and `completed`; tags are optional, normalized to lowercase, and limited to five unique values of 2–30 characters. `due_date` uses `YYYY-MM-DD`, accepts today, and returns calculated `is_overdue` without persisting it.

The list endpoint supports `status`, `priority`, `tag`, `search`, and `overdue` query filters. Filters combine with AND. `search` performs case-insensitive partial matching against title and description. Invalid enum or boolean values return HTTP 422; no matches return HTTP 200 with an empty `items` array and pagination metadata.

List responses use `{items, pagination}`. Pagination defaults to `page=1` and
`limit=10`; `limit` accepts 1–100. Use `sort_by=title|priority|due_date|created_at`
and `sort_order=asc|desc`. Default ordering is `created_at` descending. Filters
and ordering run before pagination. Legacy tasks without `created_at` receive the
UTC migration timestamp recorded when the API starts.

Errors use `{code, message, details}`. Validation errors return `422` with field,
message, and type in `details`. Missing resources return `404`; malformed task
identifiers return `400`; business conflicts return `409`; unexpected failures
return generic `500` responses without internal details.

On creation `name` is required; on partial updates it may be omitted, but cannot
be null. Names are trimmed and must contain 3–100 characters. Descriptions are
optional and limited to 500 characters. Unknown fields are rejected, and invalid
requests return HTTP 422 without changing stored tasks. For partial updates, a
null description or completion status is ignored; an empty description clears it.

Deleting an existing task returns `204` with an empty body. A subsequent lookup
returns `404`.

New tasks always start in `pending`. Allowed status transitions are
`pending → in_progress`, `in_progress → completed|pending`, and
`completed → pending`; keeping the current status is also allowed. The legacy
`completed` response field mirrors `status` and cannot bypass these rules.

## Training exercises

See [how to use the isolated exercise branches](docs/training-exercises.md).

## Simulated login for training

Send `POST /auth/login` with JSON `{"code":"farm-demo"}`. The demo returns
HTTP 200 with `{"access_token":"farm-training-fake-token","token_type":"bearer"}`.
A different code returns 401; malformed requests return 422.

This is a fixture for practicing API tests. The token is fixed, is not a JWT,
and grants no permissions. The existing task endpoints remain public. Do not
send any real credential to this endpoint.

## Project Structure

```
farm-task-lab/
├── backend/
│   ├── main.py                  # FastAPI app + lifespan (DB connect/close)
│   ├── config/                  # pydantic-settings config
│   ├── apps/todo/
│   │   ├── models.py            # TaskModel, UpdateTaskModel (pydantic v2)
│   │   └── routers.py           # CRUD route handlers
│   ├── requirements.in          # Direct dependencies
│   └── requirements.txt         # Pinned lockfile (Python 3.13)
├── frontend/
│   └── src/App.js               # React 18 task timeline
├── tests/
│   ├── test_runtime.py          # Offline unit test (mocked pymongo)
│   └── test_integration.py      # Live MongoDB CRUD tests
└── .github/workflows/ci.yml
```

## Testing

```bash
# Runtime (no MongoDB needed)
python tests/test_runtime.py

# OpenAPI and HTTP behavior (no MongoDB needed; install pytest and httpx2)
pip install pytest httpx2
pytest tests/test_api_docs.py tests/test_task_models.py -v

# Frontend validation (no MongoDB needed)
node --test frontend/src/taskValidation.test.mjs

# Integration (requires MongoDB)
MONGODB_URI="mongodb://localhost:27017/" pytest tests/test_integration.py -v
```

CI runs the backend and frontend tests and builds the frontend on every push; integration tests use a `mongo:latest` service container — no Atlas secrets needed.

## Why MongoDB?

- [AsyncMongoClient](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/async/?utm_campaign=devrel&utm_source=github&utm_medium=referral&utm_term=learning_fuel&utm_content=farm.intro) — native async support for FastAPI/asyncio apps
- [Flexible document model](https://www.mongodb.com/docs/manual/core/data-modeling-introduction/?utm_campaign=devrel&utm_source=github&utm_medium=referral&utm_term=learning_fuel&utm_content=farm.intro) — no migration needed as task fields evolve
- [MongoDB Atlas](https://www.mongodb.com/atlas?utm_campaign=devrel&utm_source=github&utm_medium=referral&utm_term=learning_fuel&utm_content=farm.intro) — managed cloud option that requires only a `DB_URL` change

## Additional Resources

- Blog post: [FARM Stack Introduction](https://www.mongodb.com/developer/languages/python/farm-stack-fastapi-react-mongodb/?utm_campaign=devrel&utm_source=github&utm_medium=referral&utm_term=learning_fuel&utm_content=farm.intro)
- [FastAPI docs](https://fastapi.tiangolo.com/)
- [pymongo async docs](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/async/?utm_campaign=devrel&utm_source=github&utm_medium=referral&utm_term=learning_fuel&utm_content=farm.intro)

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| `ValidationError: DB_URL field required` | Set `DB_URL` and `DB_NAME` env vars before starting uvicorn |
| `ServerSelectionTimeoutError` | Check that MongoDB is running and `DB_URL` points to it |
| `ModuleNotFoundError: pydantic_settings` | Run `pip install -r requirements.txt` (needs `pydantic-settings`) |
| React `npm start` fails on Node 18 | Use Node 22: `nvm use 22` |
| Frontend shows empty timeline | Backend not running or CORS issue; confirm `http://localhost:8000/task/` returns JSON |
