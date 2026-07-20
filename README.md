# Support Ticket Management System

A full-stack internal application for creating, tracking, searching, and exporting support tickets. Users can manage ticket lifecycle status, assign work, add comments, and download CSV reports of tickets they created.

## Features Implemented

| Feature | Backend | Frontend |
|---------|:-------:|:--------:|
| Create ticket (title, description, priority, assignee) | Yes | Yes |
| List tickets | Yes | Yes |
| View ticket details with comments | Yes | Yes |
| Update ticket fields | Yes | Yes |
| Status workflow (Open → In Progress → Resolved → Closed; cancel paths) | Yes | Yes |
| Add and list comments | Yes | Yes |
| Search and filter tickets | Yes | Yes |
| Export self-created tickets to CSV | Yes | Yes |
| Seeded users (no auth UI) | Yes | Partial |
| Input validation and error handling | Yes | Yes |

**200 automated tests** (169 backend + 31 frontend), all passing. See [test-results.md](test-results.md).

## Technology Stack

| Layer | Technologies |
|-------|--------------|
| Frontend | React 18, Vite 5, React Router 6, Axios, plain CSS |
| Backend | FastAPI, SQLAlchemy 2.x, Pydantic v2, Pydantic Settings |
| Database | SQLite |
| Backend testing | pytest, FastAPI TestClient, httpx |
| Frontend testing | Vitest, React Testing Library, jsdom |

## Repository Structure

```
├── src/
│   ├── backend/
│   │   ├── app/
│   │   │   ├── api/           # Routes, dependencies, exception handlers
│   │   │   ├── core/          # Config, logging, paths
│   │   │   ├── db/            # Engine, session, init, seed
│   │   │   ├── models/        # SQLAlchemy ORM models
│   │   │   ├── repositories/  # Data access layer
│   │   │   ├── schemas/       # Pydantic request/response schemas
│   │   │   ├── services/      # Business logic and state machine
│   │   │   └── main.py        # FastAPI application entry point
│   │   ├── requirements.txt
│   │   └── .env.example
│   └── frontend/
│       ├── src/
│       │   ├── components/    # UI primitives, layout, ticket widgets
│       │   ├── pages/         # Route-level page components
│       │   ├── services/      # Axios API client and domain services
│       │   ├── utils/         # Validation, filters, status helpers
│       │   └── routes/        # React Router configuration
│       ├── package.json
│       └── .env.example
├── tests/
│   └── backend/
│       ├── services/          # Service-layer unit tests (mocked repos)
│       └── integration/       # API integration tests (TestClient)
├── database/
│   ├── app.db                 # SQLite database (created at runtime; gitignored)
│   ├── seeds/                 # JSON seed data and CLI script
│   └── setup-notes.md         # Database setup guide
├── ai-prompts/                # AI prompt history by development phase
├── api-contract.md            # REST API specification
├── data-model.md              # Database schema documentation
├── test-strategy.md           # Testing approach
└── test-results.md            # Test run summary
```

## Installation

### Prerequisites

- Python 3.10+
- Node.js 18+ and npm

### Backend

```bash
cd src/backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # optional — defaults work for local dev
```

### Frontend

```bash
cd src/frontend
npm install
cp .env.example .env               # optional — defaults work with Vite proxy
```

### Database

From the **project root**, seed sample data (creates tables if needed):

```bash
python database/seeds/seed.py
```

See [database/setup-notes.md](database/setup-notes.md) for details.

## Running the Backend

From `src/backend` with the virtual environment activated:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Or from the project root:

```bash
src/backend/.venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 --app-dir src/backend
```

The API is available at `http://127.0.0.1:8000/api/v1`.

On startup, the application:

1. Configures logging from settings
2. Creates database tables via `init_db()` if they do not exist
3. Verifies database connectivity

## Running the Frontend

```bash
cd src/frontend
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api` requests to the backend at `http://127.0.0.1:8000`.

Production build:

```bash
cd src/frontend
npm run build
npm run preview    # optional — preview production bundle
```

## Running Tests

### Backend (169 tests)

From the project root:

```bash
src/backend/.venv/bin/pytest tests/backend/ -v
```

### Frontend (31 tests)

```bash
cd src/frontend
npm run test
```

### Production build check

```bash
cd src/frontend
npm run build
```

See [test-results.md](test-results.md) for per-suite breakdown.

## API Documentation

With the backend running, interactive API docs are available at:

| Format | URL |
|--------|-----|
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| OpenAPI JSON | http://127.0.0.1:8000/openapi.json |

The written contract is in [api-contract.md](api-contract.md).

**Current user context:** Endpoints that create records or scope data require an `X-User-Id` header referencing a seeded user ID (e.g. `1` for Alice Agent). The frontend attaches this automatically via `userContext.js` (defaults to the first seeded user).

## Database Setup

| Item | Location |
|------|----------|
| SQLite file | `database/app.db` (default) |
| Schema creation | Automatic on app startup (`Base.metadata.create_all`) |
| Seed script | `python database/seeds/seed.py` |
| Migrations | Not used — schema managed via SQLAlchemy `create_all` |

Full instructions: [database/setup-notes.md](database/setup-notes.md).

## Screenshots

> Screenshots are not included in this repository. Add images to a `docs/screenshots/` folder and reference them here if desired.

| Screen | Placeholder |
|--------|-------------|
| Ticket list with filters | `docs/screenshots/ticket-list.png` |
| Ticket detail (status + comments) | `docs/screenshots/ticket-detail.png` |
| Create ticket form | `docs/screenshots/create-ticket.png` |
| CSV export feedback | `docs/screenshots/csv-export.png` |

## Known Limitations

| Limitation | Notes |
|------------|-------|
| No authentication | Current user is simulated via `X-User-Id` header; no login UI |
| No user selector in UI | Nav shows a static "User" placeholder; defaults to first seeded user |
| Search uses `title` param only | UI does not use API `q` keyword search across title + description |
| CSV export scope not labeled | Export includes only tickets **created by** the current user |
| Dashboard is a placeholder | `/dashboard` has no workflow content; core flows use `/tickets` |
| No Alembic migrations | Schema changes require table recreation or manual migration |
| No browser E2E tests | Page flows validated via API integration tests and manual checklist |

See [test-results.md](test-results.md#known-issues) and [debugging-notes.md](debugging-notes.md) for details.

## Future Enhancements

- Map UI search field to API `q` parameter for keyword search across title and description
- Add user selector wired to `X-User-Id` for multi-user testing
- Show CSV export scope hint on the Export button
- Implement dashboard with ticket metrics or recent activity
- Add Alembic migrations for production schema evolution
- Add Playwright or Cypress E2E tests for full page flows
- Role-based access control using seeded `admin` / `agent` roles
- Pagination for large ticket lists

## Documentation Index

| Document | Purpose |
|----------|---------|
| [requirements-analysis.md](requirements-analysis.md) | Product requirements |
| [acceptance-criteria.md](acceptance-criteria.md) | Testable feature checklists |
| [api-contract.md](api-contract.md) | REST API specification |
| [data-model.md](data-model.md) | Database schema |
| [ui-flow.md](ui-flow.md) | UI pages and components |
| [implementation-plan.md](implementation-plan.md) | Phased build plan and status |
| [design-notes.md](design-notes.md) | Architecture decisions |
| [test-strategy.md](test-strategy.md) | Testing approach |
| [test-results.md](test-results.md) | Test outcomes |
| [debugging-notes.md](debugging-notes.md) | Issues encountered and resolved |
| [tool-workflow.md](tool-workflow.md) | AI-assisted development workflow |
| [ai-prompts/](ai-prompts/) | Prompt history by phase |
