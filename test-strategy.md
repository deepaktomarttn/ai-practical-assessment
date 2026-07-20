# Test Strategy

Implementation-focused testing plan for the Support Ticket Management System. Backend coverage is enforced with **pytest**; frontend validation is primarily manual today, with a defined path to automated component and integration tests.

**Run backend tests:**

```bash
src/backend/.venv/bin/pytest tests/backend/ -v
```

**Test layout:** `tests/backend/` mirrors backend layers (`config`, `database`, `models`, `repositories`, `services`, `routes`). Shared path setup lives in `tests/conftest.py`.

---

## Test Scope

### In scope

| Area | What is verified |
|------|------------------|
| **Backend business logic** | Ticket lifecycle, status state machine, comment rules, user lookups, CSV export filtering |
| **API contract** | REST endpoints under `/api/v1`, camelCase JSON, `X-User-Id` header requirements, HTTP status codes |
| **Persistence** | SQLAlchemy models, repositories, and route handlers read/write SQLite correctly |
| **Validation** | Pydantic schemas (request bodies), service-layer guards, consistent error responses |
| **Data seeding** | Idempotent seed script, foreign-key integrity between users, tickets, and comments |
| **Frontend behavior** | Form validation, status transition UI, list filtering, navigation, API error display (manual + planned automated tests) |

### Out of scope (see [Tests Not Covered](#tests-not-covered))

Authentication/authorization beyond the `X-User-Id` header, multi-user concurrency, production deployment, browser E2E automation, and performance/load testing.

### Coverage goals

- **Backend:** Every service method and API route has at least one happy-path test and representative failure tests. State machine transitions are fully parametrized (allowed and disallowed).
- **Frontend:** Pure utility functions (`validateTicketForm`, `statusTransitions`, `ticketFilters`, `validateComment`) are unit-testable without a browser. Interactive flows are validated against `acceptance-criteria.md` until Vitest + React Testing Library are added.

---

## Backend Unit Tests

Unit tests exercise isolated logic with an in-memory SQLite database (`sqlite://` + `StaticPool`) and seeded Alice/Bob users. Foreign keys are enabled via `PRAGMA foreign_keys=ON`.

**Location:** `tests/backend/test_services.py`, `test_status_machine.py`, `test_models_schemas.py`, `test_repositories.py`, `test_config.py`, `test_database.py`

### Services

Instantiate services with a real `Session` and assert return values and side effects—no HTTP layer.

| Service | Test focus | File |
|---------|------------|------|
| `UserService` | `list_users`, `require_user` raises `NotFoundError` | `test_services.py` |
| `TicketService` | Create, list, get, update, status change, search filters, CSV export scoping | `test_services.py` |
| `CommentService` | Add comment, list by ticket, author resolution | `test_services.py` |

**Pattern:**

```python
service = TicketService(db_session)
ticket = service.create_ticket(alice.id, TicketCreateRequest(...))
assert ticket.status == TicketStatus.OPEN
```

Assert domain exceptions (`NotFoundError`, `ConflictError`) with `pytest.raises` rather than HTTP codes at this layer.

### Business rules

| Rule | How it is tested |
|------|------------------|
| New tickets default to **Open** | `TestTicketService.test_create_ticket` |
| `createdBy` comes from the acting user ID, not the request body | Service and route tests |
| Status changes follow the state machine | `test_status_machine.py` (pure) + `TestTicketService` status methods |
| Terminal states (**Closed**, **Cancelled**) reject further transitions | Parametrized disallowed transitions in `test_status_machine.py` |
| Comments are tied to a ticket and author | `TestCommentService` |
| CSV export includes only tickets created by the requesting user | `TestTicketService.test_export_csv_only_includes_creator_tickets` |

### Validation

**Pydantic schemas** (`test_models_schemas.py`):

- Reject empty title on create
- Require at least one field on update
- Strip whitespace from comment messages
- Serialize responses in camelCase (`createdAt`, `assignedTo`, etc.)
- Accept enum values for status updates

**Service validation** (raises before DB write):

- Unknown `assignedTo` user → `NotFoundError`
- Invalid status transition → `ConflictError`
- Missing ticket or user → `NotFoundError`

Invalid records must never be persisted; route tests confirm the DB row count is unchanged after a 4xx response.

### CSV export

Tested at two levels:

1. **Service** (`test_services.py`): `TicketService.export_csv(user_id)` returns a string; parse with `csv.DictReader` and assert row count, column values, and creator scoping.
2. **Route** (`test_ticket_export_routes.py`): `GET /api/v1/tickets/export` returns `text/csv`, correct `Content-Disposition` filename, header row when empty, and `export` is not captured as a ticket ID path segment.

Assert unassigned tickets produce an empty assignee column in CSV output.

---

## API / Integration Tests

Integration tests spin up the full FastAPI app via `TestClient`, override the `get_db` dependency to inject the in-memory session, and exercise HTTP request/response cycles.

**Location:** `test_ticket_routes.py`, `test_ticket_status_routes.py`, `test_comment_routes.py`, `test_ticket_search.py`, `test_ticket_export_routes.py`, `test_user_routes.py`, `test_exception_handlers.py`

**Shared fixtures per route file:**

- `db_session` — creates tables, seeds Alice and Bob
- `client` — `app.dependency_overrides[get_db]` + `TestClient(app)`
- `users` — tuple of seeded user ORM objects

### REST endpoints

| Endpoint | Test class | Key assertions |
|----------|------------|----------------|
| `POST /api/v1/tickets` | `TestCreateTicket` | 201, defaults, camelCase body |
| `GET /api/v1/tickets` | `TestListTickets` | 200, array shape, embedded assignee |
| `GET /api/v1/tickets/{id}` | `TestGetTicket` | 200 detail with comments; 404 for missing |
| `PUT /api/v1/tickets/{id}` | `TestUpdateTicket` | Partial updates, assignee changes, validation |
| `PATCH /api/v1/tickets/{id}/status` | `TestUpdateTicketStatus` | Valid/invalid transitions |
| `GET /api/v1/tickets` (query params) | `TestTicketSearch` | `title`, `priority`, `status`, `assignedToId`, `unassigned`, `createdById` |
| `GET /api/v1/tickets/{id}/comments` | `TestListComments` | Ordered list, 404 for missing ticket |
| `POST /api/v1/tickets/{id}/comments` | `TestAddComment` | 201, author from header |
| `GET /api/v1/tickets/export` | `TestExportTickets` | CSV headers, content type, scoping |
| `GET /api/v1/users` | `TestListUsers` | Seeded users for assignee dropdown |

### Status transitions

`test_ticket_status_routes.py` verifies each allowed transition returns **200** and persists the new status. Disallowed transitions return **409** with a message matching the state machine error. Re-fetch the ticket (or query the session) to confirm the status did not change on failure.

`test_status_machine.py` covers the transition table in isolation so route tests do not need to repeat every invalid pair.

### Database persistence

After a successful `POST` or `PUT`, query the SQLAlchemy session directly:

```python
ticket = db_session.scalar(select(Ticket).where(Ticket.id == body["id"]))
assert ticket.status == TicketStatus.IN_PROGRESS
```

Route tests confirm created/updated rows survive within the same session and match the JSON response. `test_repositories.py` covers lower-level CRUD and filter queries. `test_seed.py` verifies seed idempotency and referential integrity across restarts (run seed twice, counts stable).

### Error responses

Centralized handlers are tested in `test_exception_handlers.py`:

| Condition | Status | Body shape |
|-----------|--------|------------|
| `NotFoundError` | 404 | `{"detail": "..."}` |
| `ConflictError` | 409 | `{"detail": "..."}` |
| `AppError` (e.g. missing header) | 400 | `{"detail": "..."}` |
| Pydantic validation | 422 | `{"detail": [...]}` with `loc` / `msg` |
| Unhandled exception | 500 | Generic message; no stack trace leaked |

Route-level tests assert missing `X-User-Id` on protected endpoints returns **400**, unknown user IDs return **404**, and invalid JSON bodies return **422**.

---

## Frontend Testing

The React app (`src/frontend/`) currently has **no automated test runner** configured (`package.json` has `dev`, `build`, `preview` only). Validation relies on manual checks against `acceptance-criteria.md` and `ui-flow.md`.

### Planned tooling

Add **Vitest** + **React Testing Library** + **@testing-library/user-event** (no new E2E framework). Mock HTTP with `axios` module mocks or **MSW** so components never hit a live backend during unit tests.

```bash
cd src/frontend && npm run test   # after Vitest is configured
```

### Components

| Component / area | Test approach |
|------------------|---------------|
| `TicketList`, `TicketRow`, `StatusBadge`, `PriorityBadge` | Render with fixture ticket data; assert labels, badges, and links |
| `TicketDetailPanel`, `CommentsPanel` | Render with mock ticket + comments; assert author names and timestamps |
| `StatusControl` | Given status `Open`, assert only "Start Progress" and "Cancel" buttons render |
| `LoadingSpinner`, `EmptyState`, `ErrorMessage` | Assert visibility based on `loading` / `error` / `data.length` props |
| `ExportButton` | Mock `ticketService.exportTicketsCsv`; assert blob download helper is called |

Prefer testing behavior (visible text, enabled buttons) over implementation details (internal state variable names).

### Forms

| Form | Tests |
|------|-------|
| `TicketForm` (create/edit) | Empty submit shows field errors; valid submit calls `onSubmit` with trimmed payload; maps API 422 `fieldErrors` to inputs |
| `CommentForm` | Empty message blocked; successful submit clears input |
| `TicketFilters` | Select changes update filter state; debounced title triggers refetch (mock parent callback) |

**Pure functions** (test without DOM):

- `validateTicketForm`, `toTicketCreatePayload`, `toTicketUpdatePayload` — `src/utils/validateTicketForm.js`
- `validateCommentMessage`, `toCommentPayload` — `src/utils/validateComment.js`
- `getAvailableTransitions`, `isTerminalStatus` — `src/utils/statusTransitions.js` (must stay aligned with backend `status_machine.py`)
- `hasActiveFilters`, `toTicketListParams` — `src/utils/ticketFilters.js`
- `parseApiError` — `src/utils/apiError.js` (JSON and blob error bodies)

### Navigation

Test `AppRoutes` with `MemoryRouter`:

| Route | Assertion |
|-------|-----------|
| `/tickets` | Renders `TicketsPage` |
| `/tickets/new` | Renders `CreateTicketPage` |
| `/tickets/:id` | Renders `TicketDetailsPage` |
| `/tickets/:id/edit` | Renders `EditTicketPage` |
| Unknown path | Renders `NotFoundPage` |

Verify `Navigation` highlights the active link and `Button` with `to` prop renders a React Router `Link`.

### API integration

Service modules (`ticketService.js`, `commentService.js`, `userService.js`) should be tested with mocked `apiClient`:

- Correct HTTP method, URL, and query params
- `X-User-Id` header attached via `userContext.js`
- CSV export uses `responseType: 'blob'` and surfaces errors through `parseApiError`

Page-level integration tests render with mocked services and assert loading → success and loading → error transitions.

---

## Edge Case Tests

### Backend (covered or required)

| Edge case | Expected behavior | Where |
|-----------|-------------------|-------|
| Missing `X-User-Id` on create/comment/export | 400 | Route tests |
| Unknown `X-User-Id` | 404 | Route tests |
| Whitespace-only title or description | 422, no DB row | Schema + route tests |
| Title at 255-character boundary | Accept at 255; reject at 256 | Schema test (add if missing) |
| Update ticket with empty body | 422 | Route test |
| Assignee set to `null` (unassign) | Persists, list shows unassigned | Route test |
| Assign to non-existent user | 404 | Service + route |
| Status jump (e.g. Open → Resolved) | 409, status unchanged | Status machine + route |
| Transition from Closed or Cancelled | 409 | Parametrized status machine |
| Comment on non-existent ticket | 404 | Comment route |
| Empty comment message | 422 | Schema + route |
| Search `title` partial match | Case-insensitive substring | `test_ticket_search.py` |
| Filter `unassigned=true` | Only tickets with no assignee | Search tests |
| Export with zero tickets | CSV header row only | Export route |
| Export route vs `GET /tickets/{id}` | `/export` is not parsed as numeric ID | Export route |
| Seed run twice | No duplicate users; stable counts | `test_seed.py` |
| SQLite foreign keys | Orphan rows rejected | Repository tests with FK enforcement |

### Frontend (manual / planned automated)

| Edge case | Expected behavior |
|-----------|-------------------|
| API unreachable on list load | `ErrorMessage` with retry affordance |
| Empty ticket list | `EmptyState`, not a broken table |
| Ticket not found (404) | Error state on detail page |
| Status change rejected (409) | Error shown; buttons remain for valid transitions |
| Debounced search | Rapid typing does not spam API; final value wins |
| CSV export failure | Error message; button re-enabled |
| Terminal status | `StatusControl` renders no action buttons |
| Edit form pre-fill | Fields match ticket detail response |
| Navigate away during loading | No state-update-on-unmounted errors |

---

## Tests Not Covered

| Exclusion | Reason |
|-----------|--------|
| **End-to-end browser tests** (Playwright, Cypress) | Out of scope for this assessment; backend integration tests + manual UI checks provide sufficient confidence. Add E2E only if regressions become costly. |
| **Frontend automated tests** | Not yet implemented; Vitest setup is deferred. Pure utils and service mocks are the first candidates when adding a runner. |
| **Real file-based SQLite in CI** | Tests use in-memory SQLite for speed and isolation. File-path and `init_db` behavior is covered in `test_database.py` with `tmp_path`. |
| **Authentication and RBAC** | App uses a simple `X-User-Id` header with no login flow. Role-based restrictions are not enforced and are not tested. |
| **Concurrent writes** | SQLite single-writer model; no optimistic locking. Race conditions between two users editing the same ticket are not tested. |
| **Pagination** | Ticket list returns all matching rows. No page/limit API exists to test. |
| **Rate limiting and security hardening** | No middleware for throttling, CORS is configuration-only (`test_config.py`). Penetration or fuzz testing is out of scope. |
| **Performance and load** | No benchmarks for large ticket counts or CSV export at scale. |
| **Visual/regression testing** | CSS and responsive layout verified manually. |
| **Third-party dependency failures** | Axios/network errors are handled in UI code but not simulated in CI without frontend test infrastructure. |

### Manual verification checklist

Until frontend automation lands, complete the checklists in `acceptance-criteria.md` after each feature change. Map each checklist item to an existing pytest test where possible; items marked UI-only remain manual.

### Adding new tests

1. **New API endpoint** → Add route integration test file or class following the `client` / `db_session` fixture pattern in `test_ticket_routes.py`.
2. **New business rule** → Add service unit test first, then a thin route test for the HTTP contract.
3. **New frontend util** → Add Vitest spec co-located as `*.test.js` next to the module.
4. **New UI flow** → Add RTL test for the page component with mocked services; update `acceptance-criteria.md`.
