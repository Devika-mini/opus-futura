# AGENTS.md — opus-futura

## Start the app

```bash
./run.sh          # Linux/macOS — auto-creates venv, installs deps, sets up pre-commit, starts uvicorn
run.bat           # Windows
uvicorn app.main:app --reload   # if env already set up
```

URLs: http://127.0.0.1:8000 | http://127.0.0.1:8000/docs

## Formatting

- **pre-commit** configured: `black` (Python), `prettier` (HTML/CSS/JS/MD)
- Auto-installed by `./run.sh` — runs on git commit. No pytest/ruff/mypy configured.

## Design orientation

- **Mobile-first** — all UI is designed for small screens first. Use Bootstrap's responsive utilities (`col-*`, `d-md-*`, etc.). Avoid fixed widths. Touch-friendly targets (min 44px).
- **Philharmonie Luxembourg design system**:
  - Strict black/white/teal palette only: `#111111`, `#FFFFFF`, `#00B4A6`
  - Fonts: Barlow Condensed (900/700 for display/buttons) + Barlow (300/400/500 for body)
  - Sharp corners everywhere (border-radius: 0)
  - CSS variables defined in `style.css` under `:root` with `--of-*` prefix

## Known quirks

- **Jinja2 must be <3.1.6** — 3.1.6 has an unhashable cache-key bug. Stays at 3.1.5.
- **Starlette TemplateResponse signature** — `request` is first positional arg: `TemplateResponse(request, "name.html", {...})`.
- **No frontend build tooling** — Bootstrap 5 + Alpine.js + HTMX + Lucide via CDN only. Never install npm packages.
- **base.html does NOT auto-wrap content in `.container`** — templates must add `<div class="container">` themselves when needed. Only `index.html` (items table) uses it; the landing page uses full-bleed layout.
- **Lucide icons initialized globally in base.html** — guarded `DOMContentLoaded` + `htmx:afterSwap` listeners. Do NOT call `lucide.createIcons()` in page templates.

## Routes

- `/` → `opus_futura_home.html` (landing page)
- `/items` → `index.html` (items table, dev view accessible via navbar)
- `/api/items` → JSON endpoint

## Database

- `database.db` is SQLite, tracked in git.
- Schema auto-created on startup via `SQLModel.metadata.create_all(engine)`.
- No migration tool. Schema changes require dropping/altering DB manually.
- **3 seed items** inserted on startup if table is empty — see `app/main.py:on_startup`.
- Port conflict fallback built into `run.sh`/`run.bat`.

## Architecture

```
app/
├── main.py               → FastAPI entry point, startup, mounts, router includes
├── core/database.py      → SQLite engine + get_session dependency
├── models/item.py        → Item SQLModel table
├── routes/web.py         → Route handlers (APIRouter)
├── templates/
│   ├── base.html         → Master layout (fonts, CDNs, navbar, global Lucide init)
│   ├── opus_futura_home.html  → Landing page (full-bleed hero)
│   └── index.html        → Items table (wraps in .container)
└── static/css/style.css  → All styles + Philharmonie design system tokens
```

Package-based monolith. All imports use absolute `app.` prefix.
`Jinja2Templates` stored on `app.state.templates` — access via `request.app.state.templates` in routes.
