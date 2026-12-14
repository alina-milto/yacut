# YaCut

[![CI](https://github.com/alina-milto/yacut/actions/workflows/main.yml/badge.svg)](https://github.com/alina-milto/yacut/actions/workflows/main.yml)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white)

A link shortener with a website and a REST API. It can also upload files
to Yandex Disk asynchronously and give a short link for each file.

> The page layout (HTML/CSS) and the original API specification were provided
> by Yandex Practicum. I turned the layout into Jinja templates and built the
> Flask backend: routes, forms, API, database, async Yandex Disk uploads,
> error handlers, tests and CI.

## Highlights

- **One source of truth** — the form and the API use the same validation
  in the `URLMap` model, so they cannot drift apart.
- **Async file uploads** — several files are uploaded to Yandex Disk at the
  same time with `aiohttp` and `asyncio.gather`.
- **Safe uploads** — files with the same name never overwrite each other;
  Yandex Disk errors are shown to the user instead of a server error.
- **Clear API errors** — invalid URLs, wrong types, taken or reserved short
  names return `400` with a message, never `500`.
- **Migrations checked in CI** — Alembic migrations are applied, compared
  with the models and rolled back on PostgreSQL on every pull request.
- **Tests without the internet** — Yandex Disk is replaced with a fake HTTP
  session in tests.

## Tech stack

Python 3.13 · Flask · Flask-SQLAlchemy · Flask-Migrate (Alembic) ·
Flask-WTF · aiohttp · SQLite / PostgreSQL · pytest · GitHub Actions

## Run locally

```bash
git clone https://github.com/alina-milto/yacut.git
cd yacut
python -m venv venv
source venv/bin/activate        # Windows: source venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env            # then set SECRET_KEY (and DISK_TOKEN for uploads)
flask db upgrade
flask run
```

Open http://127.0.0.1:5000. By default the app uses an SQLite file;
set `DATABASE_URI` in `.env` to use PostgreSQL.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## API

Full specification: [`openapi.yml`](openapi.yml).

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | `/api/id/` | Create a short link |
| GET | `/api/id/{short_id}/` | Get the original link |

```bash
curl -X POST http://127.0.0.1:5000/api/id/ \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.python.org/doc/", "custom_id": "docs"}'
```

```json
{"url": "https://www.python.org/doc/", "short_link": "http://127.0.0.1:5000/docs"}
```

`custom_id` is optional: up to 16 Latin letters and digits. Without it,
a random 6-character name is generated.

## Author

Alina Milto — [GitHub](https://github.com/alina-milto)
