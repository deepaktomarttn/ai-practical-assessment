# Design Notes

Architecture decisions, implementation patterns, and design rationale for the completed Support Ticket Management System.

**Related documents:** [data-model.md](data-model.md), [api-contract.md](api-contract.md), [ui-flow.md](ui-flow.md), [test-strategy.md](test-strategy.md)

---

## System Overview

```mermaid
flowchart LR
    subgraph Frontend
        Pages[Pages]
        Components[Components]
        Services[API Services]
        Client[Axios Client]
    end

    subgraph Backend
        Routes[API Routes]
        Svc[Services]
        Repo[Repositories]
        ORM[SQLAlchemy Models]
    end

    DB[(SQLite)]

    Pages --> Components
    Pages --> Services
    Services --> Client
    Client -->|HTTP /api/v1| Routes
    Routes --> Svc
    Svc --> Repo
    Repo --> ORM
    ORM --> DB
```

A **monorepo** houses the React frontend and FastAPI backend. The frontend proxies API calls to the backend in development. SQLite provides file-based persistence at `database/app.db`.

---

## Backend Architecture

### Layered design

| Layer | Location | Responsibility |
|-------|----------|----------------|
| Routes | `app/api/routes/` | HTTP mapping, dependency injection, status codes |
| Services | `app/services/` | Business rules, validation, response mapping |
| Repositories | `app/repositories/` | SQLAlchemy queries, CRUD, search filters |
| Models | `app/models/` | ORM entities and enum definitions |
| Schemas | `app/schemas/` | Pydantic request/response DTOs |

**Rule:** Routes are thin — they delegate to services. Repositories contain no business logic. Services call `session.commit()` after writes.

### Key modules

| Module | Purpose |
|--------|---------|
| `app/services/status_machine.py` | Single source of truth for allowed status transitions |
| `app/repositories/ticket_search.py` | Composable filter registry (`TICKET_SEARCH_FILTERS`) |
| `app/api/exception_handlers.py` | Centralized 400/404/409/422/500 JSON responses |
| `app/core/config.py` | Pydantic Settings for env vars, CORS, database URL |
| `app/models/types.py` | `enum_column()` for SQLite-compatible enum storage |

### API design

- **Base prefix:** `/api/v1`
- **JSON naming:** camelCase in request/response bodies; snake_case internally
- **User context:** `X-User-Id` header (no JWT/session auth in core scope)
- **Error shape:** `{"detail": "message"}` for single errors; `{"detail": [{loc, msg, type}]}` for 422 validation
- **Route ordering:** Static paths (e.g. `/export`) registered before parameterized paths (`/{ticket_id}`)

### Status state machine

```
Open ──→ In Progress ──→ Resolved ──→ Closed
  │            │
  └──→ Cancelled ←──┘
```

Enforced in `TicketService.update_status()` via `assert_valid_status_transition()`. Invalid transitions return `409 Conflict`. Terminal states (`Closed`, `Cancelled`) reject all further changes.

---

## Frontend Architecture

### Structure

| Area | Location | Responsibility |
|------|----------|----------------|
| Pages | `src/pages/` | Route-level containers, data fetching, navigation |
| Components | `src/components/` | Reusable UI (`ui/`), layout (`layout/`), ticket widgets (`tickets/`) |
| Services | `src/services/` | Domain API calls (`ticketService`, `userService`, `commentService`) |
| Utils | `src/utils/` | Validation, filter mapping, status helpers, error parsing |
| Config | `src/config/` | API base URL and timeout from env vars |

### Routing

| Route | Page | Purpose |
|-------|------|---------|
| `/` | Redirect → `/dashboard` | Entry point |
| `/dashboard` | `DashboardPage` | Placeholder (no workflow content) |
| `/tickets` | `TicketsPage` | List, search, filter |
| `/tickets/new` | `CreateTicketPage` | Create form |
| `/tickets/:ticketId` | `TicketDetailsPage` | View, status, comments |
| `/tickets/:ticketId/edit` | `EditTicketPage` | Edit form |
| `*` | `NotFoundPage` | 404 fallback |

The detail page combines view, status change, and comments on one screen (per `ui-flow.md`).

### API integration

- **Axios instance** (`apiClient.js`) with request interceptor attaching `X-User-Id` from `userContext.js`
- **Response interceptor** normalizes FastAPI errors into `ApiError` with `status`, `message`, `fieldErrors`
- **Blob handling** — CSV export uses `responseType: 'blob'`; `parseApiError()` reads JSON from blob error bodies
- **Vite proxy** — `/api` → `http://127.0.0.1:8000` in development

### UI approach

- **No UI framework** — plain CSS with design tokens in `styles/global.css`
- **Co-located styles** — each component has a matching `.css` file
- **Shared form styling** — `FormField.css` used by Input, TextArea, Select
- **State patterns** — page-level `useState`/`useEffect`; no global state library
- **Frontend status mirror** — `statusTransitions.js` mirrors backend rules for dropdown options

---

## Database Design

### Schema

Three tables in third normal form:

- **`users`** — seeded application users (`agent`, `admin` roles)
- **`tickets`** — support tickets with priority, status, assignee, creator, timestamps
- **`comments`** — messages linked to tickets and authors

Foreign keys:

| Relationship | On delete |
|--------------|-----------|
| `tickets.created_by_id` → `users.id` | RESTRICT |
| `tickets.assigned_to_id` → `users.id` | SET NULL |
| `comments.ticket_id` → `tickets.id` | CASCADE |
| `comments.created_by_id` → `users.id` | RESTRICT |

### SQLite specifics

- **No native enums** — stored as `TEXT` via `enum_column()` with `values_callable`
- **Foreign keys** — `PRAGMA foreign_keys=ON` on every connection (app and tests)
- **Schema management** — `Base.metadata.create_all()` on startup; no Alembic migrations
- **Default location** — `database/app.db` (configurable via `DATABASE_URL`)

### Seed data

Idempotent seeding from JSON files in `database/seeds/`:

- Users matched by `email`
- Tickets matched by `title` + `createdByEmail`
- Comments matched by ticket + `authorEmail` + `message`

See [database/setup-notes.md](database/setup-notes.md).

---

## Validation Strategy

### Backend

| Layer | Mechanism |
|-------|-----------|
| Request parsing | Pydantic v2 schemas with `Field` constraints, `extra="forbid"` |
| Business rules | Service methods (`require_user`, state machine, creator scoping) |
| Persistence | SQLAlchemy FK constraints + CHECK constraints on enums |

Examples:

- Empty title/description → 422 from Pydantic
- Unknown assignee → 404 from `UserService.require_user()`
- Invalid status transition → 409 from `ConflictError`
- Missing `X-User-Id` on create/comment/export → 400 from `AppError`

### Frontend

| Layer | Mechanism |
|-------|-----------|
| Client-side | `validateTicketForm()`, `validateComment()` before submit |
| Server-side | `ApiError.fieldErrors` mapped to form field errors |
| Status | Dropdown shows only valid transitions (backend enforces on submit) |

Client validation improves UX; backend validation is authoritative.

---

## Error Handling Strategy

### Backend

```
Request → Pydantic validation (422)
       → Service raises NotFoundError (404) / ConflictError (409) / AppError (400)
       → exception_handlers.py → consistent JSON response
       → Unhandled Exception → log + 500 (no internal details leaked)
```

Logging configured in `app/core/logging.py`; unexpected errors logged with method and path.

### Frontend

```
Axios error → response interceptor → parseApiError()
           → ApiError thrown
           → Page/component catches → ErrorMessage banner or field errors
```

Special cases:

- Network/timeout → user-friendly message
- 422 → field-level errors on forms
- Blob error bodies (CSV export) → async JSON parse before display

---

## Testing Approach

Three-layer backend testing plus targeted frontend tests:

| Layer | Tooling | Location | Count |
|-------|---------|----------|------:|
| Service unit | pytest + mocked repos | `tests/backend/services/` | 44 |
| Infrastructure unit | pytest + in-memory SQLite | `tests/backend/test_*.py` | 71 |
| API integration | pytest + TestClient | `tests/backend/integration/` | 54 |
| Frontend unit/component | Vitest + RTL | `src/frontend/src/**/*.test.{js,jsx}` | 31 |

**Not covered:** Browser E2E (Playwright/Cypress), page-level React tests, performance/load testing.

Workflow validated via ad-hoc `TestClient` smoke test and manual browser checklist in `frontend-verification.md`.

---

## Security & Scope Decisions

| Decision | Rationale |
|----------|-----------|
| No authentication | Assessment scope; user simulated via `X-User-Id` header |
| No RBAC | Roles seeded but not enforced; documented as stretch goal |
| CORS restricted to dev origins | `localhost:5173` in settings |
| No secrets in repo | `.env` gitignored; `.env.example` documents variables |
| CSV scoped to creator | Business rule FR-9; prevents cross-user data export |

---

## Known Design Gaps

| Gap | Impact | Proposed fix |
|-----|--------|--------------|
| UI search uses `title` not `q` | Description-only keywords not findable | Map search field to `q` in `toTicketListParams()` |
| No user selector | Multi-user scenarios need manual header override | Wire dropdown to `userContext.js` |
| Dashboard placeholder | Extra route with no content | Add metrics or remove redirect |
| No migrations | Schema changes require manual handling | Add Alembic for production |
| `api-contract.md` drift | `title` query param undocumented | Update contract |

See [test-results.md](test-results.md#known-issues) and [debugging-notes.md](debugging-notes.md#issue-14).

---

## Trade-offs Accepted

1. **`create_all` over Alembic** — faster setup for assessment; acceptable for SQLite dev database.
2. **Combined detail page** — fewer routes, simpler navigation; edit is a separate page.
3. **Header-based user context** — simple API contract; no session management complexity.
4. **No E2E tests** — pytest + Vitest + manual checklist sufficient for scope; E2E deferred.
5. **Plain CSS over component library** — no dependency overhead; more manual styling work.

These trade-offs kept the implementation focused and fully testable within the assessment timeline.
