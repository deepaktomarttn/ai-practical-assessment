# Planning Prompt History

This document records the planning-related prompts used during Volume 1 of the Support Ticket Management System project, before any application code was implemented.

---

## Prompt 1

### Objective
Organize the repository structure before writing application code, and define how the React frontend and FastAPI backend should be separated inside `src/`.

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
- Reviewed the proposed layout and kept it largely unchanged, adding only minimal improvements (`.gitignore`, `tests/backend/` and `tests/integration/`, `database/migrations/` and `database/seeds/`).
- Proposed `src/frontend/` and `src/backend/app/` with conventional subfolders for React (components, pages, services, routes, hooks, utils) and FastAPI (api/routes, core, db, models, schemas, services).
- Created the full directory tree with placeholder markdown files and `.gitkeep` files in empty directories.
- Documented the purpose of every root-level file and directory.
- Did not add dependency manifests, config files, or application code.

### What Was Accepted
- Root-level planning and process markdown files at the repository root.
- `src/frontend/` and `src/backend/` split inside `src/`.
- Supporting directories: `tests/`, `database/`, `ai-prompts/`, `tool-specific/`.
- Added `.gitignore` for Python, Node, SQLite, and IDE artifacts.
- Subdivision of `tests/` into `backend/` and `integration/`.
- Subdivision of `database/` into `migrations/` and `seeds/`.

### What Was Modified
- No major structural changes to the user's proposed layout; improvements were additive only.
- Root `.gitkeep` created by mistake during setup was removed as unnecessary.

### What Was Deferred
- Root `pyproject.toml`, `requirements.txt`, and `src/frontend/package.json` (dependency manifests).
- `scripts/` folder for dev helpers (e.g. `run-dev.sh`, `seed-db.py`).
- Moving planning docs into a `docs/` folder to declutter the root.

### Outcome
Established the project skeleton and folder conventions that all later planning and implementation work follows. The repository was ready to receive requirements, design documents, and code without ad-hoc restructuring.

---

## Prompt 2

### Objective
Analyze raw product requirements and organize them into a structured document to guide development.

### Prompt
```
I'm starting work on a Support Ticket Management System

Before implementing anything, I'd like to organize the product requirements into a structured document that can guide development.

Please analyze the following requirements and organize them into:

- Functional requirements
- Non-functional requirements
- Business rules
- Assumptions
- Edge cases
- Open questions or areas that may require clarification

Present the result in Markdown with clear headings and concise explanations.

Requirements:

Support Ticket Management System
Business Context
A small application for managing support tickets. Internal users create, update, comment on, search, and progress tickets through a defined lifecycle.
Core (Mandatory)
Entities
User        (seeded only — no user-management UI required)
- id, name, email, role
 
Ticket
- id, title, description, priority, status,
  assignedTo, createdBy, createdAt, updatedAt
 
Comment
- id, ticketId, message, createdBy, createdAt
Features
1. Create a ticket.
2. List tickets.
3. View ticket details.
4. Update ticket fields (title, description, priority, assignee).
5. Change ticket status through the enforced state machine.
6. Add comments to a ticket.
7. Persist all data; data survives restart.
8. Validate required fields; reject invalid input at the backend.
9. Show meaningful error states in the UI.
10. User can export all self-generated tickets with details as csv.



Status state machine
  This is the signature judgment area.


  Allowed transitions:
  - Open -> In Progress
  - In Progress -> Resolved
  - Resolved -> Closed
  - Open -> Cancelled
  - In Progress -> Cancelled


Invalid transitions must be rejected by the backend and handled clearly in the frontend. 
Mandatory test requirement
  Integration tests must prove the state-machine rules:
  - valid transitions succeed
  - invalid transitions are rejected
Stretch (Optional — evidence toward C1.1)
Richer data model
Full user CRUD with basic user roles
Authentication, protected routes, API authorization checks
API documentation (Swagger / OpenAPI)
Docker setup
Reusable prompt templates, rules, or specs

Core Acceptance Criteria

1. A user can create a ticket via the UI.
2. A user can view all tickets from the database.
3. A user can open a ticket detail view.
4. A user can update ticket fields and reassign.
5. A user can add comments.
6. Status changes only through valid transitions; invalid ones are rejected.
7. Data remains available after restart.
8. Backend validation prevents invalid records.
9. No secrets committed to the repo.
10. User can export all self-generated tickets with details as csv
11. State-machine integration tests pass.
```

### AI Response Summary
- Organized requirements into 10 functional requirements (FR-1 through FR-10) and 6 non-functional requirements (persistence, validation, error handling, security, testability, tech stack).
- Documented the status state machine as a core business rule with a transition table and explicit terminal states (`Closed`, `Cancelled`).
- Captured 8 assumptions (e.g. seeded users, no auth in core scope, optional assignee, comment immutability).
- Identified 10 edge cases and 10 open questions (current user selection, priority values, search scope, CSV comment inclusion).
- Saved the full analysis to `requirements-analysis.md` with an acceptance criteria mapping table.

### What Was Accepted
- Six-section structure: functional, non-functional, business rules, assumptions, edge cases, open questions.
- State machine documented as the primary business rule (BR-1).
- Priority assumed as enum (`Low`, `Medium`, `High`, `Critical`) pending clarification.
- Stretch goals listed separately from core scope.
- Output saved to `requirements-analysis.md`.

### What Was Modified
- No user modifications were requested; the analysis was accepted as written.

### What Was Deferred
- Resolution of open questions (current user mechanism, search UI scope, CSV comment inclusion, field updates on terminal tickets).
- Stretch goals: authentication, user CRUD, Docker, OpenAPI docs.
- Formal decision log in `design-notes.md` for resolved open questions.

### Outcome
Created the single source of truth for what the system must do. All subsequent design documents (data model, API contract, UI flow, acceptance criteria) were aligned to this analysis.

---

## Prompt 3

### Objective
Derive measurable, testable acceptance criteria from the requirements analysis, organized by feature.

### Prompt
```
Using the requirements analysis, create measurable acceptance criteria for each feature.

Organize the criteria by feature:

- Create Ticket
- List Tickets
- View Ticket
- Update Ticket
- Change Status
- Add Comment
- Search Tickets
- Export Self-Generated Tickets to CSV

Include backend validation, error handling, and persistence where relevant.

Write the result as Markdown checklists that can later be used during testing.

and save to acceptance-criteria.md
```

### AI Response Summary
- Created checkbox-style acceptance criteria for all 8 features, each grouped into Happy Path, Backend Validation, Error Handling (UI), and Persistence sections.
- Added a dedicated Integration Tests subsection under Change Status covering valid transitions, invalid transitions, and terminal states.
- Included a cross-cutting section for global backend validation, error handling, persistence, security, and seeded users.
- Produced roughly 120+ individual checklist items across all features.
- Saved the document to `acceptance-criteria.md`.

### What Was Accepted
- Feature-based organization matching the eight listed capabilities.
- Four recurring checklist categories per feature (happy path, validation, errors, persistence).
- Mandatory state-machine integration test criteria under Change Status.
- Cross-cutting criteria to avoid duplicating shared concerns in every feature.
- Markdown checkbox format for use during manual and automated testing.

### What Was Modified
- Search Tickets criteria were included even though the requirements analysis flagged search as implicit; criteria assume text search plus filters by status, priority, and assignee.

### What Was Deferred
- Mapping each checklist item to specific pytest test case names.
- Frontend E2E test criteria (only backend integration tests specified for state machine).
- Performance or load-testing criteria.

### Outcome
Translated requirements into verifiable conditions that can drive test writing and final acceptance review. The checklists directly support the mandatory state-machine integration test requirement.

---

## Prompt 4

### Objective
Design the persistence layer — a normalized relational schema for SQLite and SQLAlchemy — as a prerequisite for implementation.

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
- Defined enumerations for priority, status, and role using `TEXT` + `CHECK` constraints (SQLite has no native ENUM).
- Specified referential integrity: `RESTRICT` on creator references, `SET NULL` on assignee, `CASCADE` on comments → tickets.
- Recommended indexes on filter and export columns (`created_by_id`, `status`, `priority`, `assigned_to_id`, `created_at`).
- Documented 11 design trade-offs including app-layer state machine enforcement, `PRAGMA foreign_keys=ON`, and integer PKs over UUIDs.
- Saved to `data-model.md` with DDL reference and SQLAlchemy mapping examples.

### What Was Accepted
- Three-table schema with snake_case column names (`created_by_id`, `assigned_to_id`, etc.).
- Status state machine enforced in application code, not database triggers.
- Nullable `assigned_to_id` for unassigned tickets.
- Priority enum: `Low`, `Medium`, `High`, `Critical`.
- Status enum: `Open`, `In Progress`, `Resolved`, `Closed`, `Cancelled`.
- Composite index on `comments(ticket_id, created_at)` for ordered comment retrieval.

### What Was Modified
- No user modifications were requested; the schema was accepted as proposed.

### What Was Deferred
- Alembic migration scripts in `database/migrations/`.
- Seed data script in `database/seeds/`.
- SQLite FTS5 for full-text search on title/description.
- Soft-delete (`deleted_at`) column on tickets.

### Outcome
Provided the database foundation for backend models, API schemas, and integration tests. Foreign key behaviors and enum values became fixed contracts for the API layer.

---

## Prompt 5

### Objective
Design a consistent REST API consumable from the React frontend, covering all core features.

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
- Designed 9 endpoints under `/api/v1` with camelCase JSON and shared types (`UserSummary`, `TicketSummary`, `TicketDetail`, `Comment`).
- Introduced `X-User-Id` header for current user context (no auth in core scope).
- Separated status changes into `PATCH /tickets/{id}/status` returning `409 Conflict` for invalid transitions.
- Combined search and list into `GET /tickets` with query parameters (`q`, `status`, `priority`, `assignedToId`, etc.).
- Defined CSV export as `GET /tickets/export` with `text/csv` response and `Content-Disposition` header.
- Documented error contract, design decisions, and Axios usage examples. Saved to `api-contract.md`.

### What Was Accepted
- Base path `/api/v1` with JSON camelCase field names.
- `X-User-Id` header for create, comment, and export operations.
- Separate status endpoint distinct from general field updates.
- `TicketSummary` (list) vs `TicketDetail` (detail with comments) response shapes.
- Embedded `UserSummary` objects instead of raw user IDs in responses.
- Standard FastAPI `detail` error format for validation and business rules.

### What Was Modified
- No user modifications were requested; the API contract was accepted as proposed.

### What Was Deferred
- Authentication replacing `X-User-Id` header (stretch goal).
- Pagination parameters on `GET /tickets`.
- OpenAPI/Swagger auto-generated documentation (stretch goal).
- Ticket and comment deletion endpoints.

### Outcome
Defined the backend–frontend contract before any code was written. The API design directly informed the UI component structure and Axios service modules planned in `ui-flow.md`.

---

## Prompt 6

### Objective
Design a simple React UI with pages, navigation, reusable components, and user flows before implementation.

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
- Proposed 3 routes plus a Not Found fallback: `/` (list), `/tickets/new` (create), `/tickets/:ticketId` (detail with edit, status, comments).
- Designed a persistent header with nav links, user selector, and Export CSV button.
- Identified 24 reusable components across layout, tickets, comments, UI primitives, and services.
- Documented 8 user flows with mermaid diagrams (list, search, create, view, edit, status change, comment, export).
- Specified plain CSS approach with co-located stylesheets, CSS variables, status/priority badge colors, and responsive behavior.
- Included ASCII wireframes, component tree, error handling pattern, and page-to-API mapping. Saved to `ui-flow.md`.

### What Was Accepted
- Three-page structure with combined view/edit on the detail page.
- `UserProvider` context and `UserSelector` in the header for current user.
- `StatusControl` showing only valid next transitions as buttons.
- Plain CSS (no UI framework) with co-located `.css` files per component.
- Shared `TicketForm` for both create and edit flows.
- Optional URL-synced filters via `useSearchParams`.

### What Was Modified
- No user modifications were requested; the UI design was accepted as proposed.

### What Was Deferred
- Formal phased milestones in `implementation-plan.md` (file remains a placeholder).
- `design-notes.md` entries logging UI decisions.
- Dark mode or accessibility audit beyond basic responsive layout.
- E2E test flows tied to UI wireframes.

### Outcome
Completed the frontend blueprint aligned with the API contract. Together with the data model and API design, this effectively serves as implementation planning for the UI layer even though a separate phased `implementation-plan.md` was not yet authored.

---

## Planning Summary

The planning phase progressed in a deliberate sequence: **structure → requirements → acceptance criteria → technical design**.

1. **Repository structure (Prompt 1)** established where everything lives — planning docs at the root, application code under `src/frontend/` and `src/backend/`, tests and database artifacts in their own directories. This prevented structural churn during later work.

2. **Requirements analysis (Prompt 2)** converted raw feature descriptions into categorized, traceable requirements. The status state machine was identified as the core judgment area, and open questions were captured rather than silently assumed.

3. **Acceptance criteria (Prompt 3)** turned requirements into testable checklists organized by feature, with explicit coverage for backend validation, error handling, persistence, and mandatory state-machine integration tests.

4. **Technical design (Prompts 4–6)** produced implementation-ready specifications for the database (`data-model.md`), API (`api-contract.md`), and UI (`ui-flow.md`). These documents are internally consistent — shared enums, field names, error contracts, and user flows align across all three.

**What remains for a later phase:** `implementation-plan.md` still holds only a placeholder and was not the subject of a dedicated prompt. Formal phased milestones (e.g. backend first, then frontend, then integration tests) can be written when implementation begins. Several open questions from the requirements analysis (current user selection mechanism, search scope, CSV comment inclusion) are documented but not yet resolved in `design-notes.md`.

Overall, the planning phase produced a complete specification stack — requirements, acceptance criteria, data model, API contract, and UI flow — without writing application code. This gives implementation a clear, ordered foundation: backend models and routes can be built against the data model and API contract, while the frontend can follow the component tree and user flows in `ui-flow.md`, with acceptance criteria serving as the definition of done.
