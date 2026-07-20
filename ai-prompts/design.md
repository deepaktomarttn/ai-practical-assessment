# Design Prompt History

This document records the design-related AI interactions from Volume 1 of the Support Ticket Management System project. All prompts occurred before application code was written. Outputs are saved in `data-model.md`, `api-contract.md`, `ui-flow.md`, and the repository folder structure under `src/`.

---

## Prompt 1

### Objective
Define folder organization for the React frontend and FastAPI backend inside `src/`, establishing the structural foundation for both applications.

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
- Kept the proposed root layout largely unchanged, adding only `.gitignore`, `tests/backend/`, `tests/integration/`, `database/migrations/`, and `database/seeds/`.
- Proposed `src/frontend/` for the React (Vite) app with subfolders: `public/`, `src/components/`, `pages/`, `routes/`, `services/`, `hooks/`, `utils/`, `assets/`.
- Proposed `src/backend/app/` for FastAPI with subfolders: `api/routes/`, `core/`, `db/`, `models/`, `schemas/`, `services/`.
- Created the full directory tree with placeholder files and documented the purpose of every directory.
- Deferred dependency manifests (`package.json`, `requirements.txt`) and dev scripts.

### Design Decisions Adopted
- **Monorepo-style layout** — frontend and backend coexist under `src/` with clear separation.
- **FastAPI layered backend** — routes stay thin; business logic in `services/`, persistence in `models/` and `db/`, validation in `schemas/`.
- **React feature-oriented frontend** — pages for routes, components grouped by domain (`tickets/`, `comments/`, `layout/`, `ui/`), API calls isolated in `services/`.
- **Externalized database artifacts** — migrations and seeds live in `database/`, not inside `src/backend/`.
- **Mirrored test structure** — `tests/backend/` for unit tests, `tests/integration/` for API-level tests.

### Alternatives Considered
- **Separate repositories for frontend and backend** — rejected; a single repo simplifies coordination for a small assessment project.
- **Flat `src/` without subfolders** — rejected; would mix concerns and scale poorly.
- **`src/client/` and `src/api/` naming** — not used; `frontend/` and `backend/` are more explicit.
- **`docs/` folder for planning markdown** — suggested as optional later; kept at root to stay close to the proposed layout.

### Modifications Made
- No user-requested modifications to the folder structure.
- An accidental root `.gitkeep` file created during setup was removed.

### Final Decision
```
src/
├── frontend/
│   ├── public/
│   └── src/
│       ├── assets/
│       ├── components/
│       ├── pages/
│       ├── routes/
│       ├── services/
│       ├── hooks/
│       └── utils/
└── backend/
    └── app/
        ├── api/routes/
        ├── core/
        ├── db/
        ├── models/
        ├── schemas/
        └── services/
```

### Reasoning
Separating frontend and backend under `src/` while sharing a single repository keeps the project simple to navigate and deploy. The backend follows standard FastAPI project conventions (routes → services → models), and the frontend mirrors that separation with dedicated service modules for Axios calls. Database migrations and test suites are kept outside application code to avoid coupling.

---

## Prompt 2

### Objective
Design a normalized relational database schema for users, tickets, and comments, suitable for SQLite and SQLAlchemy.

### Prompt
```
I'm designing the persistence layer for a Support Ticket Management System.

The application manages users, support tickets, and comments.

I'd like to design a relational database that is simple, normalized, and easy to maintain.

Please propose a schema suitable for SQLite and SQLAlchemy.

For each table include:

- Columns
- Data types
- Primary keys
- Foreign keys
- Constraints
- Recommended indexes

Explain any design decisions or trade-offs, especially around relationships and referential integrity.
```

### AI Response Summary
- Designed three tables (`users`, `tickets`, `comments`) in third normal form with an ER diagram.
- Defined enums for priority, status, and role using `TEXT` + `CHECK` constraints.
- Specified foreign key behaviors: `RESTRICT` on creator references, `SET NULL` on assignee, `CASCADE` on comments → tickets.
- Recommended indexes on `created_by_id`, `assigned_to_id`, `status`, `priority`, `created_at`, and a composite `(ticket_id, created_at)` on comments.
- Documented 11 design trade-offs and saved the full schema to `data-model.md` with DDL and SQLAlchemy mapping examples.

### Design Decisions Adopted
- **Three tables, no junction tables** — one creator and one optional assignee per ticket; no many-to-many relationships.
- **App-layer state machine** — `CHECK` constraints validate status values; transition rules enforced in FastAPI services and integration tests.
- **Nullable `assigned_to_id`** — `NULL` means unassigned; no sentinel user row.
- **`TEXT` + `CHECK` for enums** — SQLite has no native `ENUM`; SQLAlchemy uses `Enum(native_enum=False)`.
- **Integer primary keys** — `INTEGER PRIMARY KEY AUTOINCREMENT` on all tables.
- **Timestamps** — `created_at` and `updated_at` on tickets; `created_at` only on comments (immutable).
- **`PRAGMA foreign_keys = ON`** — required on every SQLite connection for referential integrity.
- **Index filter columns** — indexes on status, priority, assignee, and creator support list filtering and CSV export.

### Alternatives Considered
- **DB triggers for state machine** — rejected; harder to maintain and test; opaque error messages.
- **Transition lookup table + triggers** — rejected as over-engineered for three entities.
- **Dedicated "Unassigned" user row** — rejected; pollutes the user table and complicates dropdowns.
- **UUID primary keys** — rejected; larger storage, awkward in SQLite, no natural sort order.
- **Soft-delete (`deleted_at`)** — deferred; tickets are not deleted in core scope.
- **SQLite FTS5 for text search** — deferred; table scans acceptable at small data volumes.
- **Priority/status lookup tables** — rejected; enum values stored directly on tickets with `CHECK` constraints.

### Modifications Made
- No user-requested modifications to the schema design.

### Final Decision
Three-table schema with snake_case columns (`created_by_id`, `assigned_to_id`, `ticket_id`), enum values enforced at both the database (`CHECK`) and application (Pydantic/SQLAlchemy) layers, and state machine transition rules owned by the backend service layer.

### Reasoning
The schema matches the entity model from requirements (User, Ticket, Comment) without over-normalizing enum values into lookup tables. App-layer state machine enforcement trades absolute database-level integrity for testability and clear error messages — a deliberate choice given the mandatory integration test requirement for transition rules. Foreign key `ON DELETE` behaviors protect audit trails (RESTRICT on creators) while allowing graceful handling of optional assignees (SET NULL).

---

## Prompt 3

### Objective
Design a consistent REST API that the React frontend can consume for all ticket management features.

### Prompt
```
I'm planning the REST API for a Support Ticket Management System.

The application should allow users to:

- Create support tickets
- View tickets
- Update ticket information
- Change ticket status
- Add comments
- Search tickets
- Export tickets created by a user as CSV

Please design a REST API that is consistent and easy to consume from a React frontend.

For each endpoint include:

- HTTP method
- Route
- Purpose
- Request body
- Response body
- Validation rules
- Common error responses

Return the result as Markdown.
```

### AI Response Summary
- Designed 9 endpoints under `/api/v1` with camelCase JSON and shared response types.
- Introduced `X-User-Id` header for current user context on create, comment, and export operations.
- Separated status changes into `PATCH /tickets/{id}/status` returning `409 Conflict` for invalid transitions.
- Combined list and search into `GET /tickets` with query parameters.
- Defined CSV export as `GET /tickets/export` returning `text/csv` with `Content-Disposition`.
- Documented error contract, 10 design decisions, and Axios usage examples. Saved to `api-contract.md`.

### Design Decisions Adopted
- **Base path `/api/v1`** — versioned API for future compatibility.
- **camelCase JSON** — aligns with JavaScript/React conventions; Pydantic aliases map to snake_case internally.
- **Separate status endpoint** — `PATCH /tickets/{id}/status` isolates state machine logic from field updates.
- **`PATCH` for partial updates** — clients send only changed fields.
- **`TicketSummary` vs `TicketDetail`** — list endpoint omits description and comments to reduce payload size.
- **Embedded `UserSummary` objects** — assignee and creator returned as nested objects, not raw IDs.
- **`X-User-Id` header** — identifies the acting user without authentication in core scope.
- **Search via query parameters** — `GET /tickets?q=...&status=...` keeps the API RESTful and cacheable.
- **Consistent `detail` error field** — FastAPI standard format for both validation (422 array) and business rules (409 string).
- **No delete endpoints** — comments are immutable; tickets are not deletable in core scope.

### Alternatives Considered
- **`PUT` for full ticket replacement** — rejected; `PATCH` better matches partial React form updates.
- **Status change via general `PATCH /tickets/{id}`** — rejected; mixing field updates and state transitions complicates validation and error codes.
- **`POST /tickets/search` for search** — rejected; query parameters on `GET` are more RESTful and work naturally with Axios `params`.
- **Raw user IDs in responses** — rejected; would require extra frontend round-trips to resolve names.
- **snake_case JSON** — rejected for API responses; camelCase is idiomatic for React consumption.
- **JWT authentication** — deferred to stretch goal; `X-User-Id` header is a simpler interim approach.
- **Pagination on list endpoint** — deferred; not required in core scope.

### Modifications Made
- No user-requested modifications to the API contract.

### Final Decision
Nine endpoints with clear separation of concerns: field updates (`PATCH /tickets/{id}`), status transitions (`PATCH /tickets/{id}/status`), and CSV export (`GET /tickets/export` registered before `GET /tickets/{ticketId}` to avoid route conflicts). All create/export/comment operations require `X-User-Id`.

### Reasoning
The API is shaped for direct consumption by Axios service modules in the React frontend. Separating status changes enables distinct HTTP status codes (`409` for invalid transitions vs `422` for validation), which the UI can handle differently. Embedded user objects and two ticket response shapes reduce frontend complexity and over-fetching. The `X-User-Id` header provides a clean upgrade path to JWT authentication without changing endpoint shapes.

---

## Prompt 4

### Objective
Design a simple React user interface with pages, navigation, reusable components, and user flows using plain CSS.

### Prompt
```
Help me design a simple user interface for a Support Ticket Management System.

The application should support:

- Listing tickets
- Creating tickets
- Viewing ticket details
- Editing ticket information
- Changing ticket status
- Adding comments
- Searching tickets
- Exporting self-generated tickets to CSV

Suggest:

- Pages
- Navigation
- Reusable React components
- User flow

Keep the design simple and suitable for React with plain CSS.

Return the result as Markdown and save to ui-flow.md
```

### AI Response Summary
- Proposed 3 routes plus Not Found: `/` (list), `/tickets/new` (create), `/tickets/:ticketId` (detail).
- Designed a persistent header with nav links, user selector, and Export CSV button.
- Identified 24 reusable components across layout, tickets, comments, UI primitives, and services.
- Documented 8 user flows with mermaid diagrams.
- Specified plain CSS with co-located stylesheets, CSS variables, badge colors, and responsive behavior.
- Included ASCII wireframes, component tree, error handling patterns, and page-to-API mapping. Saved to `ui-flow.md`.

### Design Decisions Adopted
- **Three pages, no separate edit route** — detail page uses inline edit mode toggled by an Edit button.
- **`UserProvider` context + `UserSelector`** — persistent header dropdown sets current user for `X-User-Id`.
- **`StatusControl` with transition buttons** — only valid next statuses shown; terminal states hide buttons.
- **Shared `TicketForm`** — reused for both create and edit flows.
- **Plain CSS, no UI framework** — co-located `.css` files per component with shared CSS variables.
- **Service layer modules** — `apiClient`, `ticketService`, `commentService`, `userService` separate API calls from components.
- **Consistent error handling** — 422 mapped to field errors, 409 to `ErrorAlert`, 404 to not-found state.
- **Responsive layout** — table on desktop, stacked cards on mobile.

### Alternatives Considered
- **Separate edit page (`/tickets/:id/edit`)** — rejected; inline edit on the detail page reduces routing complexity.
- **CSS framework (Bootstrap, Tailwind)** — rejected per requirement for plain CSS.
- **Global state library (Redux, Zustand)** — rejected; React context for user, local state per page for data.
- **Dedicated search page** — rejected; search/filter integrated into the ticket list page.
- **Status change via dropdown showing all statuses** — rejected; buttons for valid transitions only, matching backend rules.
- **URL-synced filters** — noted as optional enhancement via `useSearchParams`; not required for core scope.

### Modifications Made
- No user-requested modifications to the UI design.

### Final Decision
A three-page SPA with a shared `AppLayout`, domain-grouped components under `components/tickets/` and `components/comments/`, Axios services in `services/`, and plain CSS with variables defined in `styles/global.css`. The detail page is the hub for view, edit, status change, and comments.

### Reasoning
Keeping the UI to three routes minimizes navigation complexity while covering all eight features. Combining view and edit on the detail page avoids prop-drilling across routes and matches the API's separate endpoints for field updates and status changes. The `StatusControl` component mirrors the backend state machine by showing only valid transitions, providing defense in depth before API calls. Plain CSS keeps dependencies minimal and aligns with the project's simplicity goals.

---

## Prompt 5

### Objective
Capture cross-cutting architecture decisions that emerged across the design prompts — particularly how the layers interact and how the state machine is enforced end to end.

### Prompt
No standalone prompt was issued for architecture decisions. This entry documents decisions that emerged across Prompts 1–4 and the requirements analysis, as recorded in `data-model.md`, `api-contract.md`, `ui-flow.md`, and `requirements-analysis.md`.

### AI Response Summary
- **Three-tier architecture** — React frontend → FastAPI backend → SQLite database, communicating via REST JSON.
- **State machine enforced at two levels** — backend service layer (authoritative) and frontend `StatusControl` (user-facing guard); integration tests prove correctness.
- **Validation at backend** — Pydantic schemas reject invalid input; frontend displays errors but does not rely on client-only validation.
- **No authentication in core scope** — `X-User-Id` header and `UserSelector` dropdown provide interim user context.
- **Immutable comments** — no edit/delete in API or UI.
- **Persistence via SQLAlchemy ORM** — models map directly to the three-table schema; `database/migrations/` reserved for Alembic.

### Design Decisions Adopted
- **Backend as source of truth** — frontend prevents invalid actions where feasible, but the API is authoritative for validation and state machine rules.
- **Layered backend** — `routes` → `services` → `models` → `db`; state machine logic lives in `services/`.
- **Thin routes, fat services** — route handlers delegate to service functions for testability.
- **Separate concerns per endpoint** — field updates, status changes, and comments each have distinct API operations.
- **Consistent error contract** — `detail` field across all error responses simplifies frontend error parsing.
- **External test database** — integration tests in `tests/integration/` use a test SQLite instance.

### Alternatives Considered
- **GraphQL instead of REST** — not considered; REST was specified in requirements and is simpler for this CRUD application.
- **Client-side state machine only** — rejected; backend must reject invalid transitions per requirements.
- **Single-page with modals instead of routes** — rejected; React Router provides clearer navigation and bookmarkable URLs.
- **In-memory storage for development** — rejected; requirements mandate SQLite persistence surviving restarts.
- **Microservices** — rejected; monolithic FastAPI app is appropriate for the project scale.

### Modifications Made
- Architecture was not modified by the user; it emerged consistently across design documents without contradiction.

### Final Decision
Monolithic full-stack application with a React SPA frontend, FastAPI REST backend, and SQLite database. Business rules (especially the status state machine) are enforced in the backend service layer, validated by integration tests, and reflected in the frontend UI controls.

### Reasoning
This architecture balances simplicity with the project's requirements. A monorepo with separated `src/frontend/` and `src/backend/` folders supports independent development and testing without the overhead of multiple repositories or services. Placing state machine logic in the service layer (not the database or routes) makes it unit- and integration-testable, which directly addresses the mandatory test requirement.

---

## Design Summary

### Overall Architecture

The Support Ticket Management System follows a classic three-tier architecture:

```
┌─────────────────────────────────────────────────┐
│  React SPA (Vite)                               │
│  src/frontend/ — pages, components, services    │
│  Axios → JSON over HTTP                         │
└──────────────────────┬──────────────────────────┘
                       │  /api/v1/*
┌──────────────────────▼──────────────────────────┐
│  FastAPI Backend                                │
│  src/backend/app/ — routes → services → models  │
│  Pydantic validation, state machine in services   │
└──────────────────────┬──────────────────────────┘
                       │  SQLAlchemy ORM
┌──────────────────────▼──────────────────────────┐
│  SQLite Database                                │
│  users, tickets, comments                       │
│  database/migrations/, database/seeds/            │
└─────────────────────────────────────────────────┘
```

The frontend is a single-page application with three routes. The backend exposes a versioned REST API. The database stores all persistent state in three normalized tables. Integration tests in `tests/integration/` validate the API against a test database, with particular emphasis on state machine rules.

### Why FastAPI, React, SQLAlchemy, and SQLite Were Chosen

These technologies were specified in the project requirements, and the design phase confirmed they are well-suited to the application's scale and goals:

| Technology | Role | Why It Fits |
|------------|------|-------------|
| **React (Vite)** | Frontend UI | Component-based architecture maps directly to the designed component tree (24 components across tickets, comments, layout, and UI primitives). Vite provides fast dev startup. React Router handles the three-page navigation. |
| **Axios** | HTTP client | Works naturally with the REST API's query parameters, JSON bodies, `X-User-Id` header, and blob responses for CSV export. |
| **FastAPI** | Backend API | Automatic Pydantic validation aligns with the backend validation requirement. Native support for HTTP status codes (`409` for state machine conflicts, `422` for field validation). Route structure maps cleanly to the designed endpoints. |
| **SQLAlchemy** | ORM | Models map directly to the three-table schema. Relationships (`creator`, `assignee`, `comments`) mirror the ER diagram. `Enum(native_enum=False)` handles SQLite's lack of native enums. |
| **SQLite** | Database | Zero-configuration persistence that survives restarts, as required. Sufficient for a single-instance internal tool with seeded users and no concurrent write pressure. |
| **pytest** | Testing | Integration tests for the state machine run against the FastAPI test client and a test SQLite database. |

### How the Database, API, and UI Designs Complement Each Other

The three design artifacts are internally consistent — decisions in one layer propagate correctly to the others:

**Shared enums.** Priority (`Low`, `Medium`, `High`, `Critical`) and status (`Open`, `In Progress`, `Resolved`, `Closed`, `Cancelled`) are defined once in the data model, exposed through the API contract, and rendered as color-coded badges in the UI.

**Aligned field names.** Database columns use snake_case (`created_by_id`), API JSON uses camelCase (`createdBy`), and the UI displays user-readable labels. Pydantic aliases bridge the naming conventions.

**State machine end to end.** The data model stores status values with `CHECK` constraints. The API enforces transition rules in a dedicated `PATCH /tickets/{id}/status` endpoint returning `409 Conflict`. The UI's `StatusControl` component shows only valid transition buttons. Integration tests prove the rules at the API level.

**User context flow.** The database stores `created_by_id` on tickets and comments. The API reads `X-User-Id` from the request header. The UI's `UserSelector` in the header sets this header via an Axios interceptor in `apiClient.js`.

**Response shapes match UI needs.** `TicketSummary` (no description) powers the list page table. `TicketDetail` (with description and comments) powers the detail page. Embedded `UserSummary` objects eliminate extra API calls for assignee and creator names.

**Search and filter alignment.** Database indexes on `status`, `priority`, `assigned_to_id`, and `created_by_id` support the query parameters designed for `GET /tickets`. The `TicketFilters` component sends the same parameters the API expects.

**Error handling consistency.** The API returns FastAPI's `detail` field for all errors. The UI's error handling pattern maps 422 to field errors, 409 to `ErrorAlert`, and 404 to not-found states — matching the acceptance criteria.

### How These Design Decisions Prepare the Project for Implementation

The design phase produced a complete, consistent specification stack with no application code:

1. **Backend can be built top-down** — create SQLAlchemy models from `data-model.md`, Pydantic schemas and route handlers from `api-contract.md`, state machine service from the transition table in `requirements-analysis.md`.

2. **Frontend can be built page by page** — scaffold Vite in `src/frontend/`, create the component tree from `ui-flow.md`, wire Axios services to the API endpoints, implement the three routes.

3. **Tests have clear targets** — acceptance criteria checklists define done; integration tests focus on state machine transitions per the mandatory test requirement.

4. **No structural churn expected** — folder organization, naming conventions, and layer boundaries are settled. Implementation proceeds within the established structure.

5. **Stretch goals have upgrade paths** — `X-User-Id` can become JWT claims, SQLite can migrate to PostgreSQL, FTS5 can be added for search, and OpenAPI docs come free with FastAPI — all without redesigning the core architecture.

The design documents (`data-model.md`, `api-contract.md`, `ui-flow.md`) serve as the implementation blueprint. Each can be consulted independently, but together they form a coherent plan where every API endpoint has a corresponding UI flow, every UI action maps to a database operation, and every business rule has a defined enforcement point.
