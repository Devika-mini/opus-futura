# AGENTS.md — opus-futura

## Start the app

```bash
./run.sh          # Linux/macOS — auto-creates venv, installs deps, starts uvicorn
run.bat           # Windows
uvicorn app.main:app --reload   # if env already set up
```

URLs: http://127.0.0.1:8000 | http://127.0.0.1:8000/docs

## Known quirks

- **Jinja2 must be <3.1.6** — 3.1.6 has an unhashable cache-key bug. Do not bump past 3.1.5.
- **Starlette TemplateResponse signature** — `request` is the **first** positional arg: `TemplateResponse(request, "name.html", {...})`. Do not use the old `TemplateResponse("name.html", {"request": r, ...})` pattern.
- **No frontend build tooling** — Bootstrap 5 + Alpine.js + HTMX via CDN only. Never install npm/node packages.
- **No linter, type checker, or test framework configured** — don't look for `pytest`, `ruff`, `mypy`, etc.

## Database

- `database.db` is SQLite, tracked in git (user wants data in-repo).
- Schema auto-created on startup via `SQLModel.metadata.create_all(engine)`.
- No migration tool (no Alembic). Schema changes require dropping or altering the DB manually.
- **3 seed items** inserted on startup if the table is empty — see `app/main.py:on_startup`.
- Port conflict fallback built into `run.sh`/`run.bat` — offers to kill the existing process or auto-select a free port.

## Architecture

```
app/
├── main.py          → FastAPI entry point, startup, mounts, router includes
├── core/database.py → SQLite engine + get_session dependency
├── models/item.py   → Item SQLModel table
├── routes/web.py    → Route handlers (APIRouter)
├── templates/       → Jinja2 (base.html + index.html)
└── static/          → css/style.css
```

Package-based monolith. All imports use absolute `app.` prefix.
`Jinja2Templates` stored on `app.state.templates` — access via `request.app.state.templates` in route handlers.
