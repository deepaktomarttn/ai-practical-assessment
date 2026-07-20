# Backend Development Prompt History

This document records the backend feature-development prompts used during the Support Ticket Management System project, after initial scaffolding and configuration (`ai-prompts/implementation.md`). It covers the evolution from ORM models through a complete REST API with search, export, validation, and seed data.

Prior work established the FastAPI skeleton, Pydantic Settings, SQLAlchemy engine/session infrastructure, and design artifacts (`data-model.md`, `api-contract.md`). Entity models were briefly added and later removed during scaffolding; this phase reintroduced them as the foundation for repositories, services, and routes.

---

## Prompt 1

### Objective
Implement the backend domain layer: SQLAlchemy 2.x ORM models and Pydantic request/response schemas for User, Ticket, and Comment — without repositories, services, or API routes.

### Prompt
```
We're ready to begin implementing the backend domain for the Support Ticket Management System.

Create the SQLAlchemy models and corresponding Pydantic schemas for the following entities:

**User**

* id
* name
* email
* role

**Ticket**

* id
* title
* description
* priority
* status
* assignedTo
* createdBy
* createdAt
* updatedAt

**Comment**

* id
* ticketId
* message
* createdBy
* createdAt

Requirements:

* Use SQLAlchemy 2.x style models.
* Create separate request and response schemas using Pydantic.
* Use Enum types for Ticket Priority and Ticket Status.
* Define all relationships between entities.
* Add appropriate field validation.
* Include helpful docstrings where appropriate.

Do not implement repositories, services, or API endpoints yet.

Explain any important modeling decisions.
```

### AI Response Summary
- Created SQLAlchemy models in `app/models/` (`User`, `Ticket`, `Comment`) with `Mapped`/`mapped_column` style, indexes, and foreign keys aligned to `data-model.md`.
- Added enums (`UserRole`, `TicketPriority`, `TicketStatus`) and `enum_column()` helper so SQLite stores enum **values** (e.g. `"Open"`) not Python member names.
- Defined relationships: creator/assignee on tickets, comments on tickets with authors.
- Created Pydantic schemas with `CamelModel` base for camelCase JSON serialization (`TicketCreateRequest`, `TicketUpdateRequest`, `TicketSummaryResponse`, `TicketDetailResponse`, `CommentCreateRequest`, `CommentResponse`, `UserSummary`).
- Added field validators (strip whitespace, reject empty strings) and `email-validator` dependency.
- Added `tests/backend/test_models_schemas.py` (10 tests).

### What Was Accepted
- Three-table schema matching the data model design.
- Separate request and response schemas per API contract.
- `CamelModel` with `alias_generator=to_camel` and `populate_by_name=True`.
- FK behaviors: `RESTRICT` on creators, `SET NULL` on assignee, `CASCADE` on comments → tickets.
- `TicketStatus.is_terminal` property for later state machine use.

### What Was Modified
- Enum storage fixed via `values_callable` in `enum_column()` after initial SQLite stored enum names incorrectly.
- Pydantic Settings `populate_by_name=True` applied so environment variable aliases work correctly (discovered during same phase).

### Challenges Encountered
- SQLite does not support native PostgreSQL-style enums; required custom `Enum` column type storing string values.
- Pydantic v2 field aliases required careful configuration for both request parsing and response serialization.

### Outcome
Established the typed domain layer shared by all subsequent backend work. Models and schemas became the contract between persistence, business logic, and API layers. **10 tests** covered model registration, relationships, and schema validation.

---

## Prompt 2

### Objective
Implement the repository layer with separate repositories for users, tickets, and comments — persistence only, no business rules.

### Prompt
```
Implement the repository layer for the backend.

Create separate repositories for:

* UserRepository
* TicketRepository
* CommentRepository

Responsibilities:

* Database CRUD operations only
* Query helper methods
* Search support where appropriate

Repositories should not contain business rules or validation beyond persistence concerns.

Follow a clean and reusable repository pattern.
```

### AI Response Summary
- Created `BaseRepository[ModelT]` with generic `get_by_id`, `list_all`, `add`, `delete`, `exists`.
- Implemented `UserRepository` (`get_by_email`, `list_ordered_by_name`).
- Implemented `TicketRepository` with `TicketSearchCriteria`, `get_by_id_with_details`, `list_with_summary`, `list_by_created_by`, `touch_updated_at`, and keyword/status/priority/assignee/creator filters.
- Implemented `CommentRepository` (`get_by_id_with_author`, `list_by_ticket_id`).
- Added eager loading via `joinedload`/`selectinload` for list and detail queries.
- Added `tests/backend/test_repositories.py` (11 tests).

### What Was Accepted
- Generic base repository pattern for shared CRUD.
- `TicketSearchCriteria` dataclass for filter/sort parameters.
- Search keyword `q` matches title and description (case-insensitive `ilike`).
- Repositories flush but do not commit (session lifecycle managed by caller).

### What Was Modified
- No user-requested modifications at this stage.

### Challenges Encountered
- None significant; repository tests required in-memory SQLite with `PRAGMA foreign_keys=ON`.

### Outcome
Introduced a clean persistence layer isolating SQLAlchemy queries from business logic. Ticket search infrastructure was in place before the dedicated search prompt refined it. **34 total backend tests** after this prompt.

---

## Prompt 3

### Objective
Implement the service layer with `TicketService`, `CommentService`, and `UserService` — business rules, validation, and response mapping separated from routes and repositories.

### Prompt
```
Implement the service layer.

Create dedicated services for:

* TicketService
* CommentService
* UserService

Responsibilities:

* Coordinate repository operations
* Apply business rules
* Perform validation before persistence
* Prepare responses for API routes

Keep business logic separate from API routes and repositories.
```

### AI Response Summary
- Created `app/exceptions.py` with `NotFoundError` and `ConflictError`.
- Created `app/services/status_machine.py` with allowed transition table and `assert_valid_status_transition()`.
- Created `app/services/mappers.py` for ORM → Pydantic response mapping.
- Implemented `UserService` (list users, `require_user`).
- Implemented `TicketService` (create, list/search, get, update, update_status, export_csv).
- Implemented `CommentService` (`add_comment`).
- Enforced: new tickets default to Open; assignee/creator must exist; state machine on status changes; CSV scoped to creator.
- Added `tests/backend/test_services.py` (15 tests).

### What Was Accepted
- State machine rules in dedicated module, enforced by `TicketService.update_status()`.
- Services return Pydantic response schemas, not raw ORM objects.
- `UserService.require_user()` reused across ticket and comment services.
- Services call `session.commit()` after write operations.

### What Was Modified
- `TicketUpdateRequest` validator changed from checking non-null field values to `model_fields_set`, so `assignedToId: null` correctly unassigns a ticket.

### Challenges Encountered
- `TicketUpdateRequest` initially rejected `{"assignedToId": null}` because the "at least one field" validator treated `None` as "no field provided."

### Outcome
Business logic was centralized in services, ready for thin API route handlers. Status machine, user existence checks, and response mapping were all testable independent of HTTP. **49 total backend tests** after this prompt.

---

## Prompt 4

### Objective
Implement REST API endpoints for ticket CRUD (create, list, get, update) following `api-contract.md`, using dependency injection and service classes.

### Prompt
```
Implement REST API endpoints for ticket management.

Include:

* Create Ticket
* List Tickets
* View Ticket by ID
* Update Ticket

Requirements:

* Follow the previously defined API contract.
* Use dependency injection.
* Use service classes.
* Return appropriate HTTP status codes.
* Return consistent JSON responses.
* Validate request payloads.

Do not implement status transitions or comments yet.
```

### AI Response Summary
- Created `app/api/deps.py` with `get_ticket_service` and `get_required_user_id`.
- Created `app/api/routes/tickets.py` with `POST /tickets`, `GET /tickets`, `GET /tickets/{id}`, `PATCH /tickets/{id}`.
- Created `TicketListQueryParams` for query validation (status, priority, assignee, creator, sort, order).
- Added `extra="forbid"` on `TicketCreateRequest` and `TicketUpdateRequest` to reject unknown fields like `status` in body.
- Registered `app/api/exception_handlers.py` for `NotFoundError` → 404.
- Added `httpx` to `requirements.txt` for FastAPI `TestClient`.
- Added `tests/backend/test_ticket_routes.py` (17 tests).

### What Was Accepted
- `X-User-Id` header required on create (400 if missing, 404 if user not found).
- camelCase JSON via `response_model_by_alias=True`.
- Thin route handlers delegating to `TicketService`.
- HTTP status codes: 201 create, 200 read/update, 400/404/422 per contract.

### What Was Modified
- No user-requested modifications at this stage.

### Challenges Encountered
- FastAPI `TestClient` required `httpx` package, which was not initially in `requirements.txt`.

### Outcome
Ticket CRUD was exposed as a working REST API matching the contract. List endpoint supported query-parameter search (keyword, filters, sort) via `TicketListQueryParams`. **66 total backend tests** after this prompt.

---

## Prompt 5

### Objective
Implement REST API endpoints for ticket comments: add comment and list comments for a ticket.

### Prompt
```
Implement REST API endpoints for ticket comments.

Support:

* Add Comment
* List Comments for a Ticket

Requirements:

* Validate all input.
* Ensure referenced ticket and user exist.
* Return meaningful error responses.
* Reuse the existing service and repository layers.
```

### AI Response Summary
- Added `CommentService.list_comments()` with ticket existence check.
- Created `app/api/routes/comments.py` with `GET /tickets/{id}/comments` and `POST /tickets/{id}/comments`.
- Added `get_comment_service` dependency.
- Registered comments router under `/tickets` prefix in `app/api/router.py`.
- Added `tests/backend/test_comment_routes.py` (9 tests) and 2 service tests for `list_comments`.

### What Was Accepted
- `POST` requires `X-User-Id`; returns 201 with `CommentResponse`.
- `GET` returns ordered comment list (empty array when no comments).
- 404 for missing ticket or user; 422 for empty/missing message.
- Reused existing `NotFoundError` handlers for consistent `{"detail": "..."}` responses.

### What Was Modified
- Added `list_comments` to `CommentService` (API contract documented POST only; user explicitly requested list endpoint).

### Challenges Encountered
- None significant.

### Outcome
Comment read and write operations were available via REST, completing the ticket detail page data requirements alongside `GET /tickets/{id}`. **77 total backend tests** after this prompt.

---

## Prompt 6

### Objective
Implement the ticket status workflow with enforced state machine transitions and a dedicated API endpoint.

### Prompt
```
Implement the ticket status workflow.

Allowed transitions:

* Open → In Progress
* In Progress → Resolved
* Resolved → Closed
* Open → Cancelled
* In Progress → Cancelled

Requirements:

* Enforce transitions within the service layer.
* Reject invalid transitions.
* Return clear API error messages.
* Keep transition rules centralized and reusable.
```

### AI Response Summary
- Service-layer state machine already existed; added reusable helpers `is_valid_transition()` and `get_allowed_target_statuses()` to `status_machine.py`.
- Added `PATCH /api/v1/tickets/{ticketId}/status` route calling `TicketService.update_status()`.
- Invalid transitions return 409 via `ConflictError` handler with message: `"Invalid status transition from '{current}' to '{requested}'."`
- Added `extra="forbid"` on `TicketStatusUpdateRequest`.
- Added `tests/backend/test_status_machine.py` (15 parametrized tests) and `tests/backend/test_ticket_status_routes.py` (11 API tests).

### What Was Accepted
- Dedicated status endpoint separate from field update (`PATCH /tickets/{id}` still rejects `status` in body).
- Terminal states (`Closed`, `Cancelled`) reject all further transitions.
- Full lifecycle test: Open → In Progress → Resolved → Closed.

### What Was Modified
- Enhanced `status_machine.py` with query helpers for potential frontend reuse.

### Challenges Encountered
- None; service method `update_status()` was implemented in Prompt 3 but had no API route until this prompt.

### Outcome
Status lifecycle was fully enforced server-side with clear 409 errors for invalid transitions, satisfying a core business rule from `requirements-analysis.md`. **103 total backend tests** after this prompt.

---

## Prompt 7

### Objective
Implement ticket search with combinable filters for title, priority, status, assigned user, and created user.

### Prompt
```
Implement ticket search functionality.

Support filtering by:

* Title
* Priority
* Status
* Assigned User
* Created User

Allow multiple filters to be combined.

Keep the implementation efficient and easy to extend.
```

### AI Response Summary
- Refactored search into composable filter registry in `app/repositories/ticket_search.py` with `TICKET_SEARCH_FILTERS` tuple and `apply_ticket_search_filters()`.
- Moved `TicketSearchCriteria` to `ticket_search.py` to avoid circular imports.
- Added dedicated `title` query parameter (title-only match) alongside existing `q` keyword search (title + description).
- Added `TicketService.search_tickets()` accepting `TicketListQueryParams`; route simplified to pass params object.
- Added `tests/backend/test_ticket_search.py` (9 tests) and 2 combined-filter API tests.

### What Was Accepted
- AND logic when multiple filters are combined.
- `title` filters title only; `q` searches title and description (per API contract).
- Extensible pattern: new filters added by appending functions to `TICKET_SEARCH_FILTERS`.
- Existing query params retained: `assignedToId`, `unassigned`, `createdById`, `sort`, `order`.

### What Was Modified
- Repository search logic extracted from inline `_apply_search_criteria` into dedicated filter module.

### Challenges Encountered
- Circular import between `ticket_repository.py` and `ticket_search.py` resolved by moving `TicketSearchCriteria` into the search module.

### Outcome
Search was formalized as an extensible, composable filter pipeline with comprehensive test coverage for individual and combined filters. **114 total backend tests** after this prompt.

---

## Prompt 8

### Objective
Implement CSV export of tickets created by a specified user, returned as a downloadable file.

### Prompt
```
Implement CSV export functionality.

Create an endpoint that exports all tickets created by a specified user.

Include the following columns:

* Ticket ID
* Title
* Priority
* Status
* Assigned User
* Created Date
* Updated Date

Return the data as a downloadable CSV file with appropriate response headers.
```

### AI Response Summary
- Added `GET /api/v1/tickets/export` route (registered before `/{ticket_id}` to avoid route conflicts).
- Updated `TicketService.export_csv()` column set to match user requirements (removed description and assignee email from earlier draft).
- Returns `Content-Type: text/csv` and `Content-Disposition: attachment; filename="tickets-export.csv"`.
- Requires `X-User-Id` header; exports only tickets where `createdBy` matches header user.
- Added `tests/backend/test_ticket_export_routes.py` (6 tests); updated service export test.

### What Was Accepted
- Human-readable CSV headers: `Ticket ID`, `Title`, `Priority`, `Status`, `Assigned User`, `Created Date`, `Updated Date`.
- ISO 8601 UTC timestamps with `Z` suffix.
- Empty assignee rendered as blank string.
- Header-only CSV when user has no tickets.

### What Was Modified
- CSV columns differ from `api-contract.md` (which included `description`, `assigneeName`, `assigneeEmail`); user-specified column set took precedence.

### Challenges Encountered
- None significant; `export_csv()` existed in service layer from Prompt 3.

### Outcome
CSV export was available for frontend download via Axios `responseType: 'blob'`. **120 total backend tests** after this prompt.

---

## Prompt 9

### Objective
Review and harden backend error handling: request validation, centralized exceptions, consistent JSON errors, and logging for unexpected failures.

### Prompt
```
Review the backend implementation.

Implement:

* Request validation
* Centralized exception handling
* Consistent API error responses
* Logging for unexpected exceptions

Ensure all validation failures return clear and consistent error messages.
```

### AI Response Summary
- Expanded `app/api/exception_handlers.py` to handle `HTTPException`, `RequestValidationError`, and generic `Exception` (500).
- Added `app/core/logging.py` with `configure_logging()` called on app startup.
- Unexpected exceptions logged with `logger.exception()` including method and path; clients receive `{"detail": "Internal server error"}`.
- Moved `X-User-Id` missing header from `HTTPException` to `AppError` for centralized 400 handling.
- Added `extra="forbid"` on `CommentCreateRequest` and `TicketStatusUpdateRequest`.
- Normalized validation errors to `{loc, msg, type}` array format per API contract.
- Added `tests/backend/test_exception_handlers.py` (6 tests).

### What Was Accepted
- Single-error responses: `{"detail": "message"}` for 400/404/409/500.
- Validation responses: `{"detail": [{loc, msg, type}, ...]}` for 422.
- No internal error details leaked to clients on 500.
- Logging configured from `settings.debug`.

### What Was Modified
- `get_required_user_id` dependency now raises `AppError` instead of `HTTPException`.

### Challenges Encountered
- None significant.

### Outcome
All error paths flowed through centralized handlers with consistent JSON shapes. Production-safe 500 handling with server-side logging was in place. **126 total backend tests** after this prompt.

---

## Prompt 10

### Objective
Create reusable, idempotent database seed scripts for users, tickets, and comments with documentation.

### Prompt
```
Create reusable database seed scripts.

Populate the database with:

* Sample users
* Sample tickets
* Sample comments

Requirements:

* Safe to execute multiple times without creating duplicate records.
* Keep the data realistic and suitable for local development and testing.
* Document how to run the seed process.
```

### AI Response Summary
- Created `app/db/seed.py` with `seed_users()`, `seed_tickets()`, `seed_comments()`, and `run_seed()` returning created/skipped counts.
- Added JSON seed data: `database/seeds/users.json` (3 users), `tickets.json` (6 tickets across all statuses), `comments.json` (6 comments).
- Updated `database/seeds/seed.py` CLI wrapper with summary output.
- Wrote `database/seeds/README.md` with prerequisites, usage, and idempotency explanation.
- Added seed section to root `README.md`.
- Idempotency via natural keys: email (users), title + creator email (tickets), ticket + author + message (comments).
- Added `tests/backend/test_seed.py` (5 tests).

### What Was Accepted
- CLI runnable from project root: `python database/seeds/seed.py`.
- Programmatic API: `from app.db.seed import run_seed`.
- Realistic sample data covering Open, In Progress, Resolved, Closed, and Cancelled tickets.
- No startup seeding in `main.py` (explicit CLI only).

### What Was Modified
- Replaced earlier `seed.py` that only called `init_db()` with full seed implementation.

### Challenges Encountered
- Initial seed module used function attributes for counts; refactored to return `(data, SeedCounts)` tuples for cleaner API.

### Outcome
Developers can populate a local database with one command, rerun safely, and use seeded user IDs for `X-User-Id` header testing. **131 total backend tests** after this prompt.

---

## Backend Development Summary

The backend evolved from a feature-empty FastAPI scaffold into a **complete, testable REST API** ready for frontend integration. Work proceeded in strict layers, each building on the previous:

```
api/routes/  →  services/  →  repositories/  →  models/  →  db/
                     ↓
               schemas/ (request/response validation)
```

### Phase 1: Domain Layer (Prompt 1)
SQLAlchemy models and Pydantic schemas established the typed contract for all entities. Enums, relationships, indexes, and camelCase JSON conventions were aligned to `data-model.md` and `api-contract.md` before any business logic was written.

### Phase 2: Persistence Layer (Prompt 2)
Repositories isolated database access behind `BaseRepository` and entity-specific query helpers. Ticket search criteria and eager loading were introduced early, reducing N+1 queries on list and detail endpoints.

### Phase 3: Business Layer (Prompt 3)
Services orchestrated repositories, enforced the status state machine, validated user references, and mapped ORM entities to API response schemas. Exceptions (`NotFoundError`, `ConflictError`) were introduced as the bridge between business rules and HTTP status codes.

### Phase 4: API Layer (Prompts 4–8)
Thin route handlers with FastAPI dependency injection exposed the full ticket lifecycle:

| Endpoint | Feature |
|----------|---------|
| `POST /tickets` | Create ticket |
| `GET /tickets` | List and search |
| `GET /tickets/{id}` | Ticket detail |
| `PATCH /tickets/{id}` | Update fields |
| `PATCH /tickets/{id}/status` | Status workflow |
| `GET/POST /tickets/{id}/comments` | Comments |
| `GET /tickets/export` | CSV download |

### Phase 5: Hardening (Prompts 9–10)
Centralized exception handling, structured validation errors, logging for unexpected failures, and idempotent seed scripts made the backend suitable for local development and manual QA.

### Final State

| Metric | Value |
|--------|-------|
| Backend test count | **131 passing** |
| API routes | Health + full ticket/comment/export CRUD |
| Layers | routes → services → repositories → models |
| Error format | Consistent `{"detail": ...}` per `api-contract.md` |
| Seed data | 3 users, 6 tickets, 6 comments (idempotent CLI) |

### Ready for Frontend Integration

The backend now supports all core API operations defined in `api-contract.md` except `GET /users` (service method exists; route not yet wired). The frontend can:

- Set `X-User-Id` from seeded users (IDs assigned on first seed run).
- Call ticket CRUD, search, status change, comment, and CSV export endpoints via Axios.
- Handle 400/404/409/422/500 errors using the consistent `detail` response format.

Recommended next steps: wire `GET /api/v1/users`, build frontend service modules (`ticketService.js`, `commentService.js`, `userService.js`), and add integration tests for the status state machine in `tests/integration/`.
