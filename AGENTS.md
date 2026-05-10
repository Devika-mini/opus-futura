# AGENTS.md — opus-futura

## Start the app

```bash
./run.sh          # Linux/macOS — auto-creates venv, installs deps, starts uvicorn
run.bat           # Windows
uvicorn main:app --reload   # if env already set up
```

URLs: http://127.0.0.1:8000 | http://127.0.0.1:8000/docs

## Known quirks

- **Jinja2 must be <3.1.6** — 3.1.6 has an unhashable cache-key bug. Do not bump past 3.1.5.
- **Starlette TemplateResponse signature** — `request` is the **first** positional arg: `TemplateResponse(request, "name.html", {...})`. Do not use the old `TemplateResponse("name.html", {"request": r, ...})` pattern.
- **No frontend build tooling** — Bootstrap 5 + Alpine.js via CDN only. Never install npm/node packages.
- **No linter, type checker, or test framework configured** — don't look for `pytest`, `ruff`, `mypy`, etc.

## Database

- `database.db` is SQLite, tracked in git (user wants data in-repo).
- Schema auto-created on startup via `SQLModel.metadata.create_all(engine)`.
- No migration tool (no Alembic). Schema changes require dropping or altering the DB manually.
- **3 seed items** inserted on startup if the table is empty — see `main.py:on_startup`.

## Architecture

```
main.py        → FastAPI app, routes, startup
database.py    → SQLite engine + get_session dependency
models.py      → Item SQLModel table
templates/     → Jinja2 (base.html + index.html)
static/        → css/style.css
```

Single-module FastAPI monolith. No routers, no app factories, no background tasks.
