# opus-futura

## Quick Start

**One click** — no manual environment setup required.

```bash
# Linux / macOS
./run.sh

# Windows
run.bat
```

The script will:

1. Verify Python is installed
2. Create a virtual environment (`env/`)
3. Install all dependencies
4. Print the local URL and API docs URL
5. Start the development server at **http://127.0.0.1:8000**

Hit **Ctrl+C** to stop the server.

---

## Architecture

```
app/
├── main.py              # FastAPI entry point, startup, mounts, router includes
├── core/
│   └── database.py      # SQLite engine + get_session dependency
├── models/
│   └── item.py          # Item SQLModel table (id, name, value, created_at)
├── routes/
│   └── web.py           # Route handlers (APIRouter)
├── templates/
│   ├── base.html        # Master layout (Bootstrap 5, Alpine.js, HTMX via CDN)
│   └── index.html       # Home page showing items from SQLite
└── static/
    └── css/style.css     # Custom styles
```

### Stack

| Layer     | Technology                           |
| --------- | ------------------------------------ |
| Framework | FastAPI                              |
| ORM       | SQLModel (SQLite)                    |
| Templates | Jinja2                               |
| Frontend  | Bootstrap 5 + Alpine.js + HTMX (CDN) |
| Server    | Uvicorn                              |

### Design

- **Mobile-first** — all UI targets small screens first. Use Bootstrap responsive utilities, avoid fixed widths, ensure touch-friendly targets (min 44px).

### Key conventions

- **Package-based monolith** — all source lives under `app/`, imports use the `app.` prefix (e.g. `from app.core.database import engine`).
- **No migration tool** — schema is created on startup via `SQLModel.metadata.create_all()`. Schema changes require dropping or altering `database.db` manually.
- **3 seed items** inserted on first run if the table is empty (see `app/main.py`).
- **Templates** are served via `request.app.state.templates` — set in `app/main.py`, consumed in `app/routes/web.py`.
- **No frontend build tooling** — all JS/CSS loaded from CDNs.
- `database.db` is tracked in git.
