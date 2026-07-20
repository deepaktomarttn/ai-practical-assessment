# Architecture Prompt History

This document records the architecture and setup decisions made during initialization of the Support Ticket Management System. It draws on prompts from the planning, design, and implementation phases documented in `ai-prompts/planning.md`, `ai-prompts/design.md`, and `ai-prompts/implementation.md`.

---

## Prompt 1

### Objective
Establish shared project organization — repository layout, supporting directories, and the separation of frontend and backend inside a single monorepo before any application code is written.

### Prompt
```
I'm starting a new project "Support Ticket Management System".

The application will use:

Frontend
- React (Vite)
- React Router
- Axios

Backend
- FastAPI
- SQLAlchemy
- SQLite

Testing
- pytest

I'd like to organize the repository before implementing any code.

Please review the following repository structure and recommend any improvements while keeping it as close as possible to the proposed layout.

Repository structure:

README.md
candidate-info.md
tool-workflow.md
requirements-analysis.md
acceptance-criteria.md
implementation-plan.md
design-notes.md
api-contract.md
data-model.md
ui-flow.md
test-strategy.md
test-results.md
debugging-notes.md
code-review-notes.md
review-fixes.md
pr-description.md
reflection.md
final-ai-usage-summary.md

src/
tests/
database/
ai-prompts/
tool-specific/

Inside src, recommend a clean structure for separating the React frontend and FastAPI backend.

Do not implement application code yet and create this inside current folder.

Explain the purpose of every directory.
```

### AI Response Summary
- Kept the proposed root layout largely unchanged, adding `.gitignore`, `tests/backend/`, `tests/integration/`, `database/migrations/`, and `database/seeds/`.
- Placed application code under `src/frontend/` and `src/backend/` with conventional subfolders for each stack.
- Kept planning and process documents at the repository root for assessment traceability.
- Externalized database artifacts (`database/`) and test suites (`tests/`) outside application packages.
- Created `ai-prompts/` for documenting AI-assisted workflow artifacts.

### Architecture Decisions Adopted
- **Monorepo** — single repository for frontend, backend, tests, database artifacts, and documentation.
- **Root-level planning docs** — requirements, API contract, data model, and UI flow live at the repo root for easy discovery.
- **`src/` as application root** — all runnable code under `src/frontend/` and `src/backend/`.
- **`database/` for persistence artifacts** — migrations and seeds separated from backend application code.
- **`tests/` mirroring concerns** — `tests/backend/` for unit tests, `tests/integration/` for API-level tests.
- **`ai-prompts/` and `tool-specific/`** — workflow and tooling artifacts isolated from application code.

### Alternatives Considered
- **Separate frontend and backend repositories** — rejected; unnecessary overhead for a small assessment project.
- **`docs/` folder for planning markdown** — deferred; kept at root to match the proposed layout.
- **`scripts/` for dev helpers** — deferred until implementation needs them.

### Modifications Made
- Additive improvements only (`.gitignore`, subdirectory splits); no major structural changes to the user's proposed layout.

### Final Decision
```
/
├── README.md, *.md          # Planning & process docs
├── src/
│   ├── frontend/            # React (Vite) SPA
│   └── backend/             # FastAPI application
├── tests/
│   ├── backend/
│   └── integration/
├── database/
│   ├── migrations/
│   └── seeds/
├── ai-prompts/
└── tool-specific/
```

### Reasoning
A monorepo with clear top-level boundaries keeps planning documents, application code, persistence artifacts, and tests co-located without mixing concerns. Externalizing `database/` and `tests/` prevents the backend package from owning migration scripts and test infrastructure, which improves long-term maintainability as the project grows.

---

## Prompt 2

### Objective
Define backend folder organization and a layered FastAPI architecture inside `src/backend/app/`.

### Prompt
```
Create the initial FastAPI backend project inside src/backend using the existing repository structure.

Use:

- FastAPI
- SQLAlchemy
- SQLite
- Pydantic

Generate:

- project folders
- configuration files
- requirements.txt
- application entry point
- environment configuration

Do not implement application features yet.
```

### AI Response Summary
- Scaffolded `app/` with packages: `core/`, `db/`, `api/routes/`, `models/`, `schemas/`, `services/`.
- Created `app/main.py` as the FastAPI entry point with CORS middleware and API router mounting.
- Added `requirements.txt` with FastAPI, Uvicorn, SQLAlchemy, Pydantic, pydantic-settings, and python-dotenv.
- Implemented initial `app/core/config.py` and `.env.example` for environment-driven settings.
- Added a health check route at `GET /api/v1/health` as a bootstrap verification endpoint.

### Architecture Decisions Adopted
- **Layered backend** — `api/routes/` (HTTP) → `services/` (business logic) → `models/` (ORM) → `db/` (persistence infrastructure).
- **`core/` for cross-cutting concerns** — configuration, paths, and shared dependencies.
- **`schemas/` for Pydantic models** — request/response validation separated from ORM models.
- **Versioned API prefix** — `/api/v1` configured via settings and applied in `main.py`.
- **Thin route handlers** — routes delegate to services; no business logic in route files.
- **Application factory pattern** — single `app` instance in `main.py` with lifespan hooks.

### Alternatives Considered
- **Flat `app/` without subpackages** — rejected; would not scale as features are added.
- **`routers/` at top level instead of `api/routes/`** — rejected; `api/` namespace groups all HTTP concerns.
- **Django-style monolithic `views.py`** — rejected; FastAPI convention favors modular routers.

### Modifications Made
- Database engine initially lived in `session.py`; later moved to `database.py` during centralized configuration (Prompt 4).

### Final Decision
```
src/backend/
├── requirements.txt
├── .env.example
└── app/
    ├── main.py              # FastAPI entry point
    ├── core/
    │   ├── config.py        # Pydantic Settings
    │   └── paths.py         # Project path constants
    ├── db/
    │   ├── base.py          # DeclarativeBase
    │   ├── database.py      # Engine
    │   ├── session.py       # SessionLocal, get_db
    │   └── init.py          # init_db()
    ├── api/
    │   ├── router.py        # Route aggregation
    │   └── routes/          # Endpoint modules
    ├── models/              # SQLAlchemy ORM
    ├── schemas/             # Pydantic schemas
    └── services/            # Business logic
```

### Reasoning
The layered structure enforces separation of concerns: routes handle HTTP, services enforce business rules (including the status state machine), models map to the database, and schemas validate I/O. This aligns with FastAPI best practices and makes each layer independently testable — critical for the mandatory state-machine integration tests.

---

## Prompt 3

### Objective
Design the database architecture and persistence layer configuration for SQLite with SQLAlchemy.

### Prompt
```
Configure SQLAlchemy and SQLite.

Create:

- Engine
- Session
- Base model
- Database initialization

Do not create entities yet.
```

### AI Response Summary
- Split database concerns into four modules: `base.py`, `database.py`, `session.py`, and `init.py`.
- Configured SQLite engine with `check_same_thread=False` and `PRAGMA foreign_keys=ON` on every connection.
- Implemented `SessionLocal` factory and `get_db()` FastAPI dependency for per-request sessions.
- Added `init_db()` for directory creation and `Base.metadata.create_all()`.
- Added `check_database_connection()` for startup verification; left `app/models/` as an empty placeholder.

### Architecture Decisions Adopted
- **Infrastructure-only `db/` package** — engine, session, and initialization decoupled from entity models.
- **Single `DeclarativeBase` subclass** — all ORM models will inherit from `app.db.base.Base`.
- **Engine/session split** — `database.py` owns the engine; `session.py` owns the session factory and dependency.
- **SQLite at project root** — database file at `database/app.db`, outside `src/backend/`.
- **Foreign key enforcement** — `PRAGMA foreign_keys=ON` via SQLAlchemy connect event listener.
- **Lazy model registration** — entity models must be imported before `init_db()` so tables are registered on `Base.metadata`.

### Alternatives Considered
- **In-memory SQLite for development** — rejected as default; file-based persistence required by acceptance criteria (data survives restart).
- **Async SQLAlchemy (`asyncpg`, `aiosqlite`)** — rejected; sync sessions are simpler for this project scale and pytest setup.
- **Repository pattern / unit of work** — deferred; direct session usage in services is sufficient for core scope.
- **Alembic migrations from day one** — deferred; `create_all()` used initially; migrations folder reserved at `database/migrations/`.

### Modifications Made
- Entity models created in an earlier implementation step were removed to keep only infrastructure, per the "no entities yet" requirement.
- Seed logic removed from startup; `database/seeds/seed.py` now calls `init_db()` only.

### Final Decision
```
database/
├── app.db                   # SQLite database file (gitignored)
├── migrations/              # Future Alembic scripts
└── seeds/                   # Seed data scripts

app/db/
├── base.py                  # Base = DeclarativeBase
├── database.py              # engine + PRAGMA + check_connection
├── session.py               # SessionLocal + get_db()
└── init.py                  # init_db()
```

### Reasoning
Separating engine creation, session management, and initialization into distinct modules makes each concern testable in isolation. Keeping the database file and migration scripts outside `src/backend/` allows database operations (seed, migrate) to run without importing the full FastAPI application. SQLite was chosen for zero-configuration persistence appropriate to a single-instance internal tool.

---

## Prompt 4

### Objective
Implement centralized environment and application configuration for the backend using Pydantic Settings.

### Prompt
```
Implement centralized backend configuration.

Configure:

- environment variables
- database connection
- application settings

Use Pydantic Settings.

Do not create database models yet.
```

### AI Response Summary
- Expanded `Settings` into a comprehensive Pydantic Settings class with `populate_by_name=True` for field/alias compatibility.
- Added `app/core/paths.py` for `BACKEND_DIR`, `PROJECT_ROOT`, and `DEFAULT_DATABASE_PATH`.
- Introduced computed properties: `resolved_database_url`, `is_sqlite`, `cors_origins_list`, environment helpers.
- Split engine configuration into `database.py`, driven entirely by settings.
- Added 7 configuration unit tests covering defaults, env loading, path resolution, and directory creation.

### Architecture Decisions Adopted
- **Single `Settings` class** — all backend config in one place, loaded from `.env` and environment variables.
- **`@lru_cache` on `get_settings()`** — settings instantiated once; safe for FastAPI dependency injection.
- **Path resolution in settings** — relative SQLite paths resolved against `PROJECT_ROOT`, not the backend directory.
- **`.env.example` as template** — documents all variables; `.env` gitignored.
- **CORS origins as comma-separated string** — parsed into a list via computed property for FastAPI middleware.
- **`DATABASE_ECHO` flag** — toggles SQLAlchemy query logging without code changes.

### Alternatives Considered
- **Multiple settings classes with `env_prefix`** — rejected; flat env vars (`DATABASE_URL`, `CORS_ORIGINS`) are simpler for this project.
- **Hardcoded configuration in `main.py`** — rejected; environment-driven config supports dev/test/prod without code changes.
- **python-decouple or dynaconf** — rejected; pydantic-settings integrates natively with FastAPI and Pydantic schemas.

### Modifications Made
- Replaced the basic `config.py` from backend initialization with the expanded Settings class.
- Moved `resolve_database_url()` from a method to a `@computed_field` property (`resolved_database_url`).

### Final Decision
| Variable | Purpose |
|----------|---------|
| `APP_NAME` | FastAPI application title |
| `APP_ENV` | `development` \| `testing` \| `production` |
| `DEBUG` | Debug mode flag |
| `API_V1_PREFIX` | API route prefix (`/api/v1`) |
| `DATABASE_URL` | SQLAlchemy connection string |
| `DATABASE_ECHO` | SQL query logging |
| `CORS_ORIGINS` | Comma-separated allowed origins |

### Reasoning
Centralized, typed configuration prevents scattered magic strings and makes the application testable — tests can instantiate `Settings(_env_file=None)` with explicit overrides. Using Pydantic Settings aligns with FastAPI's native Pydantic integration and provides validation and documentation for free.

---

## Prompt 5

### Objective
Define frontend folder organization and the React application structure using Vite.

### Prompt
```
Create the initial React frontend inside src/frontend using Vite.

Install and configure:

- React
- React Router
- Axios

Organize the project into:

src/
    assets/
    components/
    layouts/
    pages/
    routes/
    services/
    hooks/
    styles/
    utils/

Configure routing with placeholder pages for:

- Dashboard
- Tickets
- Ticket Details
- Create Ticket

Do not implement business logic.

Explain the folder structure.
```

### AI Response Summary
- Created Vite + React 18 project with `package.json`, `vite.config.js`, and `index.html`.
- Scaffolded the full folder structure under `src/frontend/src/`.
- Implemented placeholder pages for Dashboard, Tickets, Ticket Details, and Create Ticket.
- Added Vite dev server proxy: `/api` → `http://127.0.0.1:8000`.
- Configured `.env.example` with `VITE_API_BASE_URL` and verified production build.

### Architecture Decisions Adopted
- **Vite over Create React App** — faster dev startup and modern ESM-based build tooling.
- **Feature-oriented folders** — `pages/` for routes, `components/` for reusable UI, `services/` for HTTP, `layouts/` for shells.
- **`layouts/` for app shell** — persistent header/navigation wrapping page content via React Router `<Outlet />`.
- **`config/` for API settings** — environment-driven API configuration separate from the Axios instance.
- **Plain CSS** — no UI framework; co-located stylesheets and shared CSS variables in `styles/`.
- **Placeholder pages only** — no API calls, forms, or business logic during scaffolding.

### Alternatives Considered
- **Next.js** — rejected; client-side SPA with React Router matches project requirements and `ui-flow.md`.
- **CSS framework (Tailwind, Bootstrap)** — rejected per plain CSS requirement in `ui-flow.md`.
- **TypeScript** — not specified in requirements; JavaScript used for simplicity.
- **Redux / Zustand for state** — deferred; local state and React context sufficient for core scope.

### Modifications Made
- Added `layouts/` folder (user-specified) in addition to `components/layout/` introduced in Prompt 6.
- Root `/` redirects to `/dashboard` rather than `/tickets` as in `ui-flow.md`, because the prompt explicitly requested a Dashboard page.

### Final Decision
```
src/frontend/
├── index.html
├── package.json
├── vite.config.js
├── .env.example
└── src/
    ├── main.jsx
    ├── App.jsx
    ├── assets/
    ├── components/
    │   └── layout/          # Navigation, PageHeader
    ├── config/
    │   └── api.js           # API settings from env
    ├── layouts/
    │   └── AppLayout.jsx    # App shell
    ├── pages/               # Route-level components
    ├── routes/
    │   ├── routes.js        # Path constants
    │   └── AppRoutes.jsx    # Route definitions
    ├── services/
    │   ├── apiClient.js     # Axios instance
    │   └── index.js
    ├── hooks/
    ├── styles/
    │   ├── global.css
    │   └── layout.css
    └── utils/
```

### Reasoning
The frontend structure mirrors the backend's separation of concerns: pages orchestrate UI, components render reusable pieces, services handle HTTP, and config holds environment settings. This makes it straightforward to add `ticketService.js`, `userService.js`, etc., without restructuring when API integration begins.

---

## Prompt 6

### Objective
Configure frontend routing, navigation, Axios client, API configuration, and global CSS — completing the React application architecture without API integration.

### Prompt
```
Configure the frontend application.

Implement:

- React Router
- Layout component
- Navigation
- Axios instance
- API configuration
- Global CSS

Create placeholder pages only.

No API integration yet.
```

### AI Response Summary
- Extracted `Navigation` and `PageHeader` into `components/layout/` with co-located CSS.
- Centralized route paths in `routes/routes.js` with a `ROUTES` constant object.
- Split API config (`config/api.js`) from HTTP client (`services/apiClient.js`) with request/response interceptors (stubbed).
- Refactored `App.jsx` to own `BrowserRouter`; `AppRoutes.jsx` defines nested routes under `AppLayout`.
- Expanded global CSS with design tokens, button styles, and placeholder card components.

### Architecture Decisions Adopted
- **Nested routes with layout** — `AppLayout` wraps all pages; child routes render in `<Outlet />`.
- **Route constants** — `ROUTES` object prevents hardcoded path strings across components.
- **Config vs. client separation** — `config/api.js` reads env vars; `apiClient.js` creates the Axios instance.
- **Axios interceptors stubbed** — request interceptor ready for `X-User-Id`; response interceptor ready for error normalization.
- **Vite env convention** — `VITE_*` prefixed variables exposed via `import.meta.env`.
- **Navigation with placeholder actions** — disabled User selector and Export CSV button in header (no API calls).

### Alternatives Considered
- **`POST /tickets/search` for search** — rejected at API design stage; query params on `GET /tickets` used instead (frontend will use Axios `params`).
- **React Router data loaders** — deferred; `useEffect` + service calls sufficient for core scope.
- **Separate edit route (`/tickets/:id/edit`)** — rejected; inline edit on detail page per `ui-flow.md`.
- **CSS Modules or styled-components** — rejected; plain CSS co-located with components per project convention.

### Modifications Made
- Navigation moved from inline `AppLayout` to dedicated `Navigation` component.
- Pages enhanced with `PageHeader` component for consistent title, description, and back links.

### Final Decision

**Route map:**

| Path | Component | Purpose |
|------|-----------|---------|
| `/` | Redirect → `/dashboard` | Entry point |
| `/dashboard` | `DashboardPage` | Overview placeholder |
| `/tickets` | `TicketsPage` | List placeholder |
| `/tickets/new` | `CreateTicketPage` | Create form placeholder |
| `/tickets/:ticketId` | `TicketDetailsPage` | Detail placeholder |
| `*` | `NotFoundPage` | 404 fallback |

**Axios architecture:**
```
config/api.js          → baseURL, timeout, headers (from VITE_* env)
services/apiClient.js  → axios.create() + interceptors
services/index.js      → barrel export
```

### Reasoning
Separating route constants, layout, navigation, and API configuration creates clear extension points. When features are implemented, developers add a service module and wire it into an existing page — no routing or layout changes required. Stubbed interceptors ensure the `X-User-Id` header pattern from `api-contract.md` can be added in one place.

---

## Prompt 7

### Objective
Document cross-cutting architectural decisions for the three-tier application — how frontend, backend, and database layers interact and enforce business rules.

### Prompt
No standalone prompt was issued. This entry synthesizes architecture decisions from the data model design, API contract design, and UI flow design prompts documented in `ai-prompts/design.md`, applied during project initialization.

### AI Response Summary
- **Three-tier architecture** — React SPA → FastAPI REST API → SQLite database.
- **Backend as source of truth** — validation and state machine rules enforced server-side; frontend provides UX guardrails.
- **REST over JSON** — versioned API at `/api/v1` with camelCase JSON for React consumption.
- **State machine in service layer** — not in the database (CHECK constraints for values only) or route handlers.
- **No authentication in core scope** — `X-User-Id` header pattern for interim user context.
- **Monorepo with independent runtimes** — frontend (Node/Vite) and backend (Python/Uvicorn) developed and deployed separately but versioned together.

### Architecture Decisions Adopted
- **Thin routes, fat services** — route handlers validate HTTP; services enforce business rules and orchestrate persistence.
- **Embedded user objects in API responses** — `UserSummary` nested in ticket responses to avoid N+1 frontend requests.
- **Separate status endpoint** — `PATCH /tickets/{id}/status` returns `409 Conflict` for invalid transitions.
- **Two ticket response shapes** — `TicketSummary` (list) and `TicketDetail` (detail with comments).
- **Immutable comments** — no edit/delete endpoints in core scope.
- **Dev proxy** — Vite proxies `/api` to FastAPI during development; production uses same-origin or configured base URL.

### Alternatives Considered
- **GraphQL** — rejected; REST specified in requirements and simpler for CRUD operations.
- **Microservices** — rejected; monolithic FastAPI app appropriate for project scale.
- **DB triggers for state machine** — rejected; app-layer enforcement is testable with pytest.
- **WebSockets for real-time updates** — rejected; not in requirements; polling/refresh sufficient.

### Modifications Made
- None; these decisions were applied consistently across `data-model.md`, `api-contract.md`, and `ui-flow.md` without contradiction.

### Final Decision
```
┌─────────────────────────────────────────────────┐
│  React SPA (Vite) — src/frontend/               │
│  Pages → Components → Services → config/api.js  │
│  Axios → JSON /api/v1/*                         │
└──────────────────────┬──────────────────────────┘
                       │  HTTP (dev proxy /api)
┌──────────────────────▼──────────────────────────┐
│  FastAPI — src/backend/app/                     │
│  routes → services → models → db                │
│  Pydantic validation, state machine in services   │
└──────────────────────┬──────────────────────────┘
                       │  SQLAlchemy ORM
┌──────────────────────▼──────────────────────────┐
│  SQLite — database/app.db                       │
│  users, tickets, comments (when models added)     │
└─────────────────────────────────────────────────┘
```

### Reasoning
A three-tier monolith balances simplicity with clear boundaries. Each tier can be developed, tested, and reasoned about independently. Business rules live in one place (backend services), the frontend is a thin presentation layer, and the database provides persistence with referential integrity. This architecture supports the mandatory state-machine integration tests and can evolve toward authentication, pagination, or PostgreSQL without structural changes.

---

## Architecture Summary

### Overall Application Structure

The Support Ticket Management System is a **monorepo** containing a React single-page application and a FastAPI REST API, connected via HTTP JSON and backed by SQLite. Planning documents, test suites, database artifacts, and AI workflow records live alongside application code at the repository root.

```
/
├── Planning docs (*.md)         # Requirements, API contract, data model, UI flow
├── src/
│   ├── frontend/                # React (Vite) — port 5173
│   └── backend/                 # FastAPI (Uvicorn) — port 8000
├── tests/                       # pytest suites
├── database/                    # SQLite file, migrations, seeds
└── ai-prompts/                  # AI workflow documentation
```

### Separation Between Frontend and Backend

| Concern | Frontend | Backend |
|---------|----------|---------|
| **Runtime** | Node.js (Vite dev server) | Python (Uvicorn) |
| **Entry point** | `src/frontend/src/main.jsx` | `src/backend/app/main.py` |
| **Configuration** | `config/api.js` + `VITE_*` env vars | `core/config.py` + Pydantic Settings |
| **HTTP role** | Consumer (Axios) | Provider (FastAPI) |
| **Routing** | React Router (client-side) | FastAPI routers (server-side) |
| **Validation** | Display errors from API | Pydantic schemas + service rules |
| **Persistence** | None (stateless SPA) | SQLAlchemy ORM + SQLite |

The two applications communicate exclusively through the REST API at `/api/v1`. During development, Vite proxies `/api` requests to the FastAPI server. No shared code exists between frontend and backend — the `api-contract.md` document serves as the integration contract.

### Technology Selection

| Technology | Role | Why Selected |
|------------|------|--------------|
| **FastAPI** | Backend framework | Native Pydantic validation, automatic OpenAPI docs (stretch goal), clear HTTP status codes (`409` for state machine conflicts), async-capable |
| **React** | UI library | Component model maps to designed component tree; large ecosystem; specified in requirements |
| **Vite** | Frontend build tool | Fast dev server with HMR; modern ESM bundling; simpler config than Webpack/CRA |
| **SQLAlchemy** | ORM | Mature Python ORM; maps directly to the relational schema in `data-model.md`; sync sessions work well with FastAPI dependency injection |
| **SQLite** | Database | Zero-configuration persistence; data survives restarts; sufficient for single-instance internal tool; specified in requirements |
| **React Router** | Client routing | Standard SPA routing; supports nested layouts, URL parameters, and redirects; specified in requirements |
| **Axios** | HTTP client | Interceptor support for `X-User-Id` header; `params` for search/filter; `responseType: 'blob'` for CSV export; specified in requirements |

All technologies were specified in the project requirements. The architecture phase confirmed they are well-suited to the application's scale, the assessment constraints, and the designed component/layer structure.

### How Layered Architecture Improves Maintainability and Scalability

**Backend layers:**

1. **Routes** (`api/routes/`) — parse HTTP requests, call services, return responses. No business logic.
2. **Services** (`services/`) — enforce business rules (state machine, validation), orchestrate database operations. Unit-testable.
3. **Models** (`models/`) — SQLAlchemy ORM mapping. Database schema as code.
4. **Schemas** (`schemas/`) — Pydantic request/response shapes. API contract as code.
5. **DB** (`db/`) — engine, session, initialization. Persistence infrastructure.

Each layer depends only on layers below it. Changing the database (e.g., SQLite → PostgreSQL) requires changes only in `db/` and `core/config.py`. Changing API response shapes requires changes only in `schemas/`. Business rule changes are isolated to `services/`.

**Frontend layers:**

1. **Pages** (`pages/`) — route-level orchestration; call services, manage local state.
2. **Components** (`components/`) — reusable UI; no direct API calls.
3. **Services** (`services/`) — HTTP calls via Axios; no UI logic.
4. **Config** (`config/`) — environment-driven settings; no runtime logic.

Adding a new feature (e.g., ticket comments) means: add a service method, add a component, wire it into an existing page. No changes to routing, layout, or configuration.

### How the Project Structure Supports Future Feature Development

| Next Step | Where It Goes | Architecture Ready? |
|-----------|---------------|---------------------|
| ORM models (`User`, `Ticket`, `Comment`) | `app/models/` | Yes — `Base`, engine, session, `init_db()` in place |
| Pydantic schemas | `app/schemas/` | Yes — empty package scaffolded |
| API route handlers | `app/api/routes/` | Yes — router aggregation pattern established |
| Business logic / state machine | `app/services/` | Yes — empty package; design in `data-model.md` and `api-contract.md` |
| User seed data | `database/seeds/` | Yes — seed directory and CLI script exist |
| Frontend service modules | `services/ticketService.js`, etc. | Yes — `apiClient` and `config/api.js` ready |
| User context / `X-User-Id` | Axios request interceptor | Yes — interceptor stub in `apiClient.js` |
| Integration tests | `tests/integration/` | Yes — directory scaffolded; pytest configured |
| State machine tests | `tests/integration/` | Yes — design specifies service-layer enforcement |

The initialization phase produced a **stable, tested foundation** with 13 passing backend tests and a verified frontend production build. Feature development can proceed on both tiers in parallel, guided by the planning documents (`requirements-analysis.md`, `acceptance-criteria.md`) and design documents (`data-model.md`, `api-contract.md`, `ui-flow.md`) without further structural changes.
