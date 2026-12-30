# TaskFlow — Task Management System

**TaskFlow** is a modern, responsive, Docker-ready task management web application built with **Python Flask**, **Bootstrap 5**, **SQLite**, and **SQLAlchemy**. It is designed as the foundational application stage for an end-to-end Cloud Computing and DevOps workflow (Git, GitHub, Docker, Jenkins, GitHub Actions, and Microsoft Azure).

---

## Features

### Dashboard
- Dynamic summary KPI cards: **Total**, **Pending**, **In Progress**, and **Completed** tasks (plus overdue indicators).
- Live **task completion rate** visualization ring and segmented status distribution bar.
- **Priority breakdown** bars (High, Medium, Low) and next due tasks preview.
- **Recent tasks** table with direct view and edit actions.

### Task Management
- Create, view, edit, and delete tasks (with confirmation modal).
- Track task **ID**, **Title**, **Description**, **Priority** (`Low`, `Medium`, `High`), **Status** (`Pending`, `In Progress`, `Completed`), **Creation date**, and optional **Due date**.
- Dedicated task detail view with metadata panel and quick status actions.
- Server-side and client-side form validation with clear inline error feedback.

### Task Tracking
- Quick inline status updates directly from the task table and detail page.
- Filter tasks by **status** (including quick status tabs) and **priority**.
- Search tasks by **title** (case-insensitive).
- Sort tasks by **creation date** (newest/oldest), **priority** (high→low / low→high), or **due date**.

### Operations & Cloud Readiness
- Flask application factory pattern (`create_app`).
- Environment-based configuration (`SECRET_KEY`, `DATABASE_URL`, `FLASK_ENV`, `PORT`).
- Persistent SQLite storage under `./data/taskflow.db` (auto-created on first launch).
- Health-check endpoint: `GET /health` verifying both app availability and database connectivity.
- Production **Dockerfile** running **Gunicorn** as a non-root user.
- Automated **Pytest** test suite using an isolated in-memory SQLite database.

---

## Technology Stack

- **Backend:** Python 3.12+, Flask 3.1, Flask-SQLAlchemy 3.1, SQLAlchemy 2.0
- **Frontend:** HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons, Vanilla JavaScript
- **Database:** SQLite (persistent file storage, WAL mode enabled for file-based DBs)
- **Production Server:** Gunicorn 23
- **Testing:** Pytest 8
- **Containerization:** Docker

---

## Project Structure

```text
CloudFinalProject/
├── app/
│   ├── __init__.py           # Flask application factory, DB setup, error handlers
│   ├── config.py             # Environment-based configuration classes
│   ├── extensions.py         # Shared SQLAlchemy database instance
│   ├── models.py             # Task ORM model and domain constants
│   ├── forms.py              # Server-side form validation helpers
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── main.py           # Dashboard (/) and Health check (/health)
│   │   └── tasks.py          # CRUD, detail view, filtering, search, sorting, status updates
│   ├── templates/
│   │   ├── base.html         # Sidebar + topbar responsive SaaS layout
│   │   ├── dashboard.html    # KPI cards, analytics, recent tasks
│   │   ├── tasks/
│   │   │   ├── list.html     # Task table with search, filters, inline status update
│   │   │   ├── form.html     # Create/edit task form with validation
│   │   │   └── detail.html   # Task detail view, metadata, quick status switcher
│   │   └── errors/
│   │       ├── 404.html      # Custom 404 page
│   │       └── 500.html      # Custom 500 page
│   └── static/
│       ├── css/styles.css    # Custom SaaS styling (dark navy, white, indigo/purple accents)
│       └── js/app.js         # Sidebar toggle, delete modal, auto-submit status, char counter
├── data/
│   └── .gitkeep              # Persistent SQLite database directory
├── tests/
│   ├── __init__.py
│   ├── conftest.py           # Isolated in-memory DB fixtures
│   ├── test_health.py        # Startup, /health, DB failure, 404 tests
│   ├── test_dashboard.py     # Empty dashboard and live stats tests
│   └── test_tasks.py         # CRUD, status, filtering/search/sort, validation tests
├── app.py                    # WSGI & local CLI entry point
├── requirements.txt          # Pinned Python dependencies
├── pytest.ini                # Pytest configuration
├── Dockerfile                # Production Docker image (non-root, Gunicorn, HEALTHCHECK)
├── .dockerignore
├── .env.example              # Environment variable template
├── .gitignore
└── README.md
```

---

## Local Setup & Installation

### 1. Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables (Optional for Local Dev)

Copy `.env.example` to `.env` and set your own values:

```powershell
# Windows (PowerShell)
Copy-Item .env.example .env
```

```bash
# macOS / Linux
cp .env.example .env
```

---

## Running the Application Locally

### Development Mode (Flask server)

```powershell
# Windows (PowerShell)
$env:FLASK_ENV = "development"
$env:PORT = "5000"
python app.py
```

```bash
# macOS / Linux
export FLASK_ENV=development
export PORT=5000
python app.py
```

Open your browser at: `http://localhost:5000`

The SQLite database is automatically created at `./data/taskflow.db` on first startup.

### Production Mode (Gunicorn on Linux/macOS/Docker)

```bash
gunicorn --bind 0.0.0.0:${PORT:-5000} --workers 1 --threads 4 "app:create_app()"
```

---

## Running Automated Tests

All tests use an isolated in-memory SQLite database so local data is never modified.

```bash
pytest -v
```

---

## Docker Build & Run

### Build the Docker Image

```bash
docker build -t taskflow:latest .
```

### Run the Container with Persistent SQLite Storage

**Linux / macOS:**
```bash
docker run -d \
  --name taskflow \
  -p 5000:5000 \
  -e FLASK_ENV=production \
  -e SECRET_KEY="change-this-to-a-strong-random-secret" \
  -e PORT=5000 \
  -e DATABASE_URL="sqlite:////app/data/taskflow.db" \
  -v taskflow_data:/app/data \
  taskflow:latest
```

**Windows (PowerShell):**
```powershell
docker run -d `
  --name taskflow `
  -p 5000:5000 `
  -e FLASK_ENV=production `
  -e SECRET_KEY="change-this-to-a-strong-random-secret" `
  -e PORT=5000 `
  -e DATABASE_URL="sqlite:////app/data/taskflow.db" `
  -v taskflow_data:/app/data `
  taskflow:latest
```

Mounting `-v taskflow_data:/app/data` ensures SQLite records persist across container restarts and image upgrades.

### View Container Logs & Stop

```bash
docker logs -f taskflow
docker stop taskflow && docker rm taskflow
```

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `FLASK_ENV` | `production` | Selects config profile (`development`, `production`, `testing`). |
| `SECRET_KEY` | Ephemeral random key (with warning in prod) | Secret key for Flask session/flash signing. **Set explicitly in production.** |
| `DATABASE_URL` | `sqlite:///<repo>/data/taskflow.db` | SQLAlchemy database URI. In Docker, defaults to `sqlite:////app/data/taskflow.db`. |
| `PORT` | `5000` | TCP port the server binds to (`0.0.0.0:<PORT>`). |
| `GUNICORN_WORKERS` | `1` | Optional Gunicorn worker count inside Docker (keep `1` with SQLite). |
| `GUNICORN_THREADS` | `4` | Optional Gunicorn thread count per worker inside Docker. |

---

## Health-Check Endpoint

```text
GET /health
```

**Healthy response (`HTTP 200`):**
```json
{
  "database": "ok",
  "service": "TaskFlow",
  "status": "ok",
  "timestamp": "2026-12-31T00:00:00+00:00",
  "version": "1.0.0"
}
```

**Degraded response (`HTTP 503`)** is returned if the database connectivity check (`SELECT 1`) fails.

---

## Known Scope / Next Steps

- This stage focuses strictly on the core application, automated tests, and Docker support.
- CI/CD pipelines (Jenkins and GitHub Actions) and Microsoft Azure deployment are intentionally planned for subsequent stages.
- User authentication, role-based access control, CSRF tokens (e.g., Flask-WTF), and migration to a managed database (such as Azure Database for PostgreSQL) can be added when moving beyond single-workspace SQLite deployments.
#   T a s k M a n a g e r  
 #   T a s k M a n a g e r  
 