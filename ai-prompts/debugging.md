# Debugging Prompt History

This document records debugging-related prompts and interactions from the Support Ticket Management System project. It spans backend foundation, API integration, frontend build/runtime issues, test failures during the dedicated testing phase, and workflow-level error investigation.

Issues are also captured in detail in `debugging-notes.md` (14 issues). Backend and frontend feature prompts in `ai-prompts/backend-development.md` and `ai-prompts/frontend-development.md` document challenges encountered inline; this file focuses on prompts where diagnosis and fixing defects were the primary outcome.

**Outputs:** `debugging-notes.md`, fixes across `app/models/types.py`, `app/repositories/ticket_search.py`, `src/frontend/src/utils/apiError.js`, `tests/backend/services/`, `src/frontend/src/test/setup.js`, and related test/component files.

---

## Prompt 1

### Objective
Diagnose and fix incorrect enum persistence in SQLite during domain model implementation (backend debugging).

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
* Create separate request and response schemas using Pydantic v2.
* Align field names and enum values with data-model.md and api-contract.md.
* Enforce foreign key relationships and referential integrity.
```

### AI Response Summary
- Implemented ORM models (`User`, `Ticket`, `Comment`) and Pydantic request/response schemas with `CamelModel` and camelCase aliases.
- During verification, discovered SQLite stored enum **member names** (`AGENT`, `OPEN`) instead of documented **values** (`agent`, `Open`).
- Traced the issue to SQLAlchemy's default `Enum` behavior with `native_enum=False` persisting names unless `values_callable` is configured.
- Added `enum_column()` helper in `app/models/types.py` with `values_callable=enum_values` so all enum columns store `.value` strings.
- Updated all model enum columns to use `enum_column()`.

### What Was Accepted
- Custom `enum_column()` helper as the single pattern for all enum-backed columns.
- Enum values matching `data-model.md` (`Open`, `High`, `agent`, etc.).
- Separate request and response schemas per API contract.

### What Was Modified
- Initial raw `SAEnum` columns replaced with `enum_column()` after inspecting actual database row values.
- Pydantic Settings `populate_by_name=True` applied in the same phase so env aliases work in config tests.

### Outcome
API responses and seed data match the documented contract. Model/schema tests in `tests/backend/test_models_schemas.py` confirm serialized values. Issue documented as **Issue 1** in `debugging-notes.md`.

---

## Prompt 2

### Objective
Fix a validation bug preventing ticket unassignment (`assignedToId: null`) in the service layer (validation issue).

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
- Created `TicketService`, `CommentService`, and `UserService` with business rules, state machine integration, and response mapping.
- Discovered `TicketUpdateRequest` validator rejected `{"assignedToId": null}` because the "at least one field" check treated `None` as "field not provided."
- Changed validator to inspect `model_fields_set` instead of non-null field values, so explicit `null` correctly unassigns a ticket.
- Added service tests covering assign, reassign, and unassign flows.

### What Was Accepted
- Services return Pydantic response schemas, not raw ORM objects.
- `assignedToId: null` is a valid partial update meaning "remove assignee."
- State machine enforced in `TicketService.update_status()`, not in routes.

### What Was Modified
- `TicketUpdateRequest` validator logic changed from checking non-null values to checking which fields were explicitly set in the request body.

### Outcome
Ticket unassignment works end-to-end via `PATCH /api/v1/tickets/{id}`. Frontend `toTicketUpdatePayload()` can send `assignedToId: null` without 422 errors. Covered by service and integration update tests.

---

## Prompt 3

### Objective
Resolve a circular import blocking ticket search implementation (backend debugging).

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
- Refactored search into composable filter registry in `app/repositories/ticket_search.py`.
- Hit `ImportError` on startup: `ticket_repository.py` and `ticket_search.py` imported each other circularly when adding composable filters to `TicketRepository.list_with_summary()`.
- Moved `TicketSearchCriteria` dataclass and `apply_ticket_search_filters()` into dedicated `ticket_search.py` as a leaf module.
- `TicketRepository` imports from `ticket_search` without exporting types back into the search module.

### What Was Accepted
- AND logic when multiple filters are combined.
- `title` filters title only; `q` searches title and description.
- Extensible `TICKET_SEARCH_FILTERS` tuple pattern for new filters.

### What Was Modified
- Repository search logic extracted from inline methods into the dedicated filter module to break the import cycle.

### Outcome
Application imports cleanly; search and list endpoints return filtered results. Repository and search tests pass. Issue documented as **Issue 2** in `debugging-notes.md`.

---

## Prompt 4

### Objective
Prevent `/tickets/export` from being captured by the `/{ticket_id}` route (API integration issue).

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
- Added `GET /api/v1/tickets/export` returning `text/csv` with `Content-Disposition: attachment`.
- Identified route-ordering risk: FastAPI matches `/{ticket_id}` before static segments if registered in the wrong order, treating `"export"` as a ticket ID.
- Registered `@router.get("/export")` **above** `@router.get("/{ticket_id}")` in `tickets.py`.
- Added integration test `test_export_route_not_treated_as_ticket_id` to prevent regression.

### What Was Accepted
- Export scoped to tickets where `createdBy` matches `X-User-Id` header.
- Human-readable CSV column headers per user requirements.
- Header-only CSV when user has no tickets.

### What Was Modified
- Route registration order explicitly set to protect the static `/export` path.

### Outcome
`GET /tickets/export` returns `200` with CSV content. Export is not interpreted as ticket ID `export`. Issue documented as **Issue 3** in `debugging-notes.md`.

---

## Prompt 5

### Objective
Fix frontend production build failures caused by corrupted UI component files (frontend debugging).

### Prompt
```
Create reusable React components for the application.

Include:

* Button
* Input
* TextArea
* Select
* Card
* Badge
* Modal
* Loading Spinner
* Empty State
* Error Message
* Confirmation Dialog

Requirements:

* Use functional components.
* Keep styling simple with plain CSS.
* Components should be reusable throughout the application.

Do not implement page-specific logic.
```

### AI Response Summary
- Created 11 UI components under `components/ui/` with co-located CSS.
- `npm run build` failed: `Card.jsx` had a corrupted function declaration from an interrupted write pass.
- Several referenced CSS files (`Card.css`, form field styles) were missing from disk.
- Rewrote `Card.jsx` with valid function component and default/named exports; recreated missing CSS files matching design token patterns from `styles/global.css`.
- Fixed `Input.jsx` import path from `'../ui/FormField.css'` to `'./FormField.css'` (build could not resolve the stylesheet).

### What Was Accepted
- Plain CSS with shared `FormField.css` for form controls.
- Co-located `./` imports for component stylesheets.
- Barrel `index.js` for clean component imports.

### What Was Modified
- `Card.jsx` fully rewritten after syntax error blocked the bundle.
- `Input.jsx` import path corrected to match `Select.jsx` and `TextArea.jsx` pattern.
- Missing CSS files recreated in a follow-up pass.

### Outcome
`npm run build` completes without errors. Card-based layouts render on list, detail, filters, and status panels. Issues documented as **Issues 5 and 6** in `debugging-notes.md`.

---

## Prompt 6

### Objective
Fix silent CSV export errors when the API returns JSON inside a blob response (API integration + frontend debugging).

### Prompt
```
Implement CSV export from the frontend.

Requirements:

* Add an Export button.
* Call the backend CSV export endpoint.
* Download the generated CSV file.
* Display success or error feedback to the user.
```

### AI Response Summary
- Implemented `ticketService.exportTicketsCsv()` with `responseType: 'blob'` and `ExportButton` in the navigation header.
- Reproduced failure: invalid `X-User-Id` returned `404` with error `detail` inside a `Blob`, not parsed JSON.
- `parseApiError()` only handled `error.response.data` as a plain object; blob responses fell through to a generic message.
- Updated `parseApiError()` in `utils/apiError.js` to detect `data instanceof Blob`, `await data.text()`, and `JSON.parse()` before extracting `detail`.
- Made the Axios response interceptor `async` to await parsed errors. `ExportButton` surfaces normalized messages via `ErrorMessage` banner.

### What Was Accepted
- Blob download pattern with `URL.createObjectURL` and `Content-Disposition` filename parsing.
- `X-User-Id` from `userContext` scopes export to current user's created tickets.
- Async error normalization in the shared API client layer.

### What Was Modified
- `parseApiError()` extended with blob-aware JSON parsing path.
- Response interceptor changed from synchronous to async error handling.

### Outcome
Valid user downloads CSV; invalid user sees the API error message in the UI. `apiError.test.js` and `ExportButton.test.jsx` cover blob error handling. Issue documented as **Issue 4** in `debugging-notes.md`.

---

## Prompt 7

### Objective
Resolve pytest collection and import failures when creating backend service unit tests (test failures).

### Prompt
```
Create backend unit tests using pytest.

Focus on testing the service layer.

Include tests for:

- Ticket creation
- Ticket updates
- Comment creation
- Ticket search
- CSV export generation
- Ticket status transition rules
- Validation failures

Requirements:

- Keep tests isolated.
- Mock persistence where appropriate.
- Follow pytest best practices.
- Organize tests into logical modules.

Explain the purpose of each test module.
```

### AI Response Summary
- Created `tests/backend/services/` with seven test modules and shared `conftest.py` / `factories.py`.
- **Failure 1:** `ModuleNotFoundError: No module named 'tests'` — test files used `from tests.backend.services...` but `tests` is not on `PYTHONPATH`. Fixed with `sys.path.insert` in `conftest.py` and sibling `from factories import ...` imports.
- **Failure 2:** `import file mismatch` for `test_ticket_search` — basename collision between `tests/backend/test_ticket_search.py` (repository) and `tests/backend/services/test_ticket_search.py` (service). Renamed service file to `test_ticket_service_search.py` and cleared `__pycache__`.
- **Failure 3:** SQLite foreign keys not enforced in some fixtures — added `PRAGMA foreign_keys=ON` connect listener in test fixtures.
- **44 service unit tests**, all passing after fixes.

### What Was Accepted
- Mock persistence on service instances (`service._tickets`, `service._users`) after construction.
- One test module per service concern with factory helpers.
- Repository-level search tests kept separate in `tests/backend/test_ticket_search.py`.

### What Was Modified
- Invalid absolute `tests.*` imports replaced with conftest `sys.path` pattern matching `integration/helpers.py`.
- Service search test file renamed to avoid pytest module name collision.
- FK pragma added to in-memory SQLite fixtures.

### Outcome
Service-layer tests run in isolation without HTTP or database I/O. Full backend suite reached **169 tests**, all passing. Issues documented as **Issues 8–10** in `debugging-notes.md`.

---

## Prompt 8

### Objective
Fix a failing integration test assertion for unassigned ticket search (test failures + API integration).

### Prompt
```
Create integration tests for the FastAPI application.

Use FastAPI TestClient and pytest.

Cover:

- Create Ticket
- List Tickets
- View Ticket
- Update Ticket
- Add Comment
- Change Ticket Status
- Search Tickets
- Export Tickets as CSV

Verify:

- HTTP status codes
- Response payloads
- Database persistence
- Validation failures
- Invalid status transitions
- Error responses

Organize the tests into reusable modules.
```

### AI Response Summary
- Created `tests/backend/integration/` with eight test modules and shared helpers (`create_ticket_via_api`, `user_header`, `seed_sample_tickets`).
- **Failure:** `test_search_unassigned_filter` expected 1 unassigned ticket but API returned 2.
- Investigated fixture data: three seeded tickets include Bob's unassigned ticket and Alice's unassigned ticket — API behavior was correct; assertion was wrong.
- Updated expected count to `2` and asserted titles `{"Printer offline", "Email delivery delay"}` with `assignee is None` on all results.
- **54 integration tests**, all passing; combined with unit tests, **169 backend tests** total.

### What Was Accepted
- In-memory SQLite with `get_db` dependency override.
- Direct `db_session` assertions after API calls to confirm persistence.
- Shared Alice/Bob fixtures for search scenarios.

### What Was Modified
- `test_search_unassigned_filter` expected count corrected from 1 to 2 after reviewing seed fixture assignee state.
- Scattered route test files consolidated into the integration package.

### Outcome
All REST endpoints covered by reusable integration tests verifying HTTP contract and database persistence together. Issue documented as **Issue 12** in `debugging-notes.md`.

---

## Prompt 9

### Objective
Fix Vitest startup failures and flaky component tests when adding frontend automated tests (test failures + frontend debugging).

### Prompt
```
Review the React frontend and verify that the following functionality works correctly:

- Ticket listing
- Ticket creation
- Ticket editing
- Ticket details
- Status updates
- Comments
- Search
- CSV export

Where appropriate, add component or integration tests.

If automated tests are not implemented for a feature, document how it was manually verified.

Keep the testing approach simple and consistent with the project.
```

### AI Response Summary
- Added Vitest + React Testing Library + jsdom; created 9 test files (31 tests).
- **Failure 1:** `ReferenceError: expect is not defined` — `setup.js` imported `@testing-library/jest-dom` (Jest entry) which calls `expect.extend()` before Vitest globals exist. Fixed with `import '@testing-library/jest-dom/vitest'`.
- **Failure 2:** DOM leakage between tests — duplicate "Export CSV" buttons and "Change status to" labels from prior renders. Added `afterEach(cleanup)` in setup; switched to role-based queries (`getByRole('alert')`, `toBeDisabled()`).
- **Failure 3:** `parseApiError` blob test required manual `blob.text()` mock in jsdom.
- Configured `pool: 'forks'` in `vite.config.js` for worker stability.
- `npm run test` — 31 passed; `npm run build` — pass.

### What Was Accepted
- Vitest integrated via existing Vite config (not Jest).
- Component and utility tests only; page flows documented for manual verification in `frontend-verification.md`.
- Mock `ticketService` in `StatusControl` and `ExportButton` tests.

### What Was Modified
- Test setup changed to Vitest-specific jest-dom entry point with global `cleanup()`.
- Ambiguous `getByText` assertions replaced with role-based queries.
- `TicketFilters` test uses `fireEvent.change` for controlled inputs without local state.

### Outcome
Frontend has automated coverage for validation utilities and key interactive components. All 31 tests pass consistently on repeated runs. Issues documented as **Issues 11 and 13** in `debugging-notes.md`.

---

## Prompt 10

### Objective
Investigate frontend/backend integration inconsistencies across the full user journey (error investigation + API integration).

### Prompt
```
Review the complete application workflow.

Validate the following user journey:

1. Create a ticket.
2. View the ticket.
3. Edit the ticket.
4. Change ticket status using valid transitions.
5. Attempt an invalid status transition.
6. Add comments.
7. Search for the ticket.
8. Export tickets to CSV.

Verify that the frontend and backend work together correctly.

Identify any inconsistencies and suggest low-risk improvements without changing the overall architecture.
```

### AI Response Summary
- Traced each journey step through frontend pages/services and backend API routes.
- Ran ad-hoc API workflow smoke test via `TestClient` covering all 8 steps — all passed.
- Confirmed status machine alignment between `statusTransitions.js` and `status_machine.py`.
- **Identified inconsistencies (not blocking):**
  - UI search sends `title` param (title-only) while API `q` searches title + description — users cannot find tickets by description-only keywords.
  - Invalid status transition not triggerable via UI (dropdown shows only valid options).
  - CSV export scope (creator-only) not explained in UI.
  - Static user context placeholder; no user selector wired.
  - `api-contract.md` missing `title` query param documentation.
- Suggested low-risk fixes: map search field to `q`, add export scope hint, update contract, show current user name in nav.
- Referenced **169 backend + 31 frontend tests** all passing.

### What Was Accepted
- API-level smoke test as workflow validation (no browser E2E).
- Document open issues rather than fix all UX gaps immediately.
- Core journey functionally correct; search semantics gap is the main functional inconsistency.

### What Was Modified
- No code changes requested — review-only prompt.
- Findings fed into `test-results.md` Known Issues and `debugging-notes.md` Issue 14.

### Outcome
End-to-end workflow validated at the API layer. One functional gap documented (search `title` vs `q`); no blocking defects found. Low-risk fix identified for a future change in `toTicketListParams()`.

---

## Prompt 11

### Objective
Consolidate all significant debugging activities into a structured project artifact (bug fixes documentation).

### Prompt
```
Create or update:

debugging-notes.md

Document the debugging activities performed during implementation.

Use the following structure:

# Debugging Notes

## Issue <Number>

### Problem

Describe the observed issue.

### Investigation

Explain how the issue was diagnosed.

### Resolution

Describe the implemented fix.

### Verification

Explain how the fix was verified.

### Lessons Learned

Summarize what was learned from resolving the issue.

Include all significant debugging activities from the project.
```

### AI Response Summary
- Gathered debugging issues from conversation history, `ai-prompts/backend-development.md`, `ai-prompts/frontend-development.md`, and test-run failures.
- Wrote `debugging-notes.md` with **14 issues** in Problem → Investigation → Resolution → Verification → Lessons Learned format.
- Covered backend (enum storage, circular import, route ordering), frontend (blob errors, build failures, CSS import, filter layout), testing (FK pragma, import collisions, Vitest setup, wrong assertions, DOM leakage), and workflow review (search `title` vs `q` — open).
- Ordered issues chronologically: backend foundation → API → frontend → testing.

### What Was Accepted
- One issue per distinct root cause (not one per symptom).
- Verification tied to specific test files or commands.
- Open issues clearly marked as not yet fixed (Issue 14).

### What Was Modified
- Placeholder `debugging-notes.md` from repository scaffold replaced with full content.
- Issue 14 left as documented gap with proposed fix rather than implemented change.

### Outcome
`debugging-notes.md` provides a single reference for all significant debugging work, cross-linked from `test-results.md` and `ai-prompts/testing.md`. Serves as the detailed companion to this prompt history.

---

## Debugging Summary

Debugging occurred across four layers — persistence, API routing, frontend runtime/build, and test infrastructure — plus one workflow-level integration review. **13 issues were fixed**; **1 remains open** (UI search `title` vs API `q`).

### Most significant issues and resolutions

| Area | Issue | Root cause | Fix | Verified by |
|------|-------|------------|-----|-------------|
| Backend | Enum values wrong in DB/API | SQLAlchemy stored enum names, not `.value` strings | `enum_column()` with `values_callable` | `test_models_schemas.py`, seed tests |
| Backend | App failed to import | Circular import between repository and search | Extract `ticket_search.py` leaf module | Import + repository/search tests |
| API | Export route broken/misrouted | Static `/export` after `/{ticket_id}` | Register `/export` first | `test_export_route_not_treated_as_ticket_id` |
| Validation | Cannot unassign ticket | Validator treated `null` as absent field | Check `model_fields_set` | Service + integration update tests |
| Frontend | Build failed | Corrupted `Card.jsx`, missing CSS | Rewrite component + recreate CSS | `npm run build` |
| Frontend | Form styles missing | Wrong `FormField.css` import path | `./FormField.css` co-located import | `npm run build`, form pages |
| Frontend | CSV errors silent/generic | Blob error bodies not parsed | Async `parseApiError()` blob handling | `apiError.test.js`, `ExportButton.test.jsx` |
| Testing | pytest collection errors | Duplicate `test_ticket_search` basename | Rename to `test_ticket_service_search.py` | `pytest tests/backend/` — 169 passed |
| Testing | Service test import errors | `tests` package not on PYTHONPATH | `sys.path` in `conftest.py` | `pytest tests/backend/services/` — 44 passed |
| Testing | Vitest `expect` undefined | Jest jest-dom entry with Vitest | `@testing-library/jest-dom/vitest` | `npm run test` — 31 passed |
| Testing | Flaky RTL queries | DOM leakage between tests | `afterEach(cleanup)` + role queries | Repeated `npm run test` runs |
| Integration | Wrong unassigned count | Test assertion didn't match fixture | Expected count 1 → 2 | `test_search_tickets.py` |
| Workflow | Search doesn't match description | UI maps to `title`, not `q` | **Open** — documented, fix identified | API smoke test + code trace |

### Verification approach

Fixes were verified through a layered strategy:

1. **Targeted unit tests** — enum schemas, service validation, `parseApiError` blob path, status machine rules.
2. **Integration tests** — route ordering (`/export`), search filters, status transitions, persistence after API calls.
3. **Build and test commands** — `pytest tests/backend/ -v` (169 passed), `npm run test` (31 passed), `npm run build` (pass).
4. **Workflow smoke test** — ad-hoc `TestClient` script covering all 8 user-journey steps.
5. **Documentation** — open gaps recorded in `test-results.md` and `debugging-notes.md` Issue 14 rather than left implicit.

### Patterns learned

- **SQLite specifics:** Enable `PRAGMA foreign_keys=ON` in tests; configure enum storage explicitly — do not assume ORM defaults match API contract values.
- **FastAPI routing:** Register static path segments before parameterized routes; add regression tests for path collisions.
- **Axios blobs:** Any `responseType: 'blob'` request needs parallel error parsing for blob-encoded JSON bodies.
- **Frontend primitives:** Verify `npm run build` after batch-creating shared components; use co-located `./` CSS imports.
- **Test infrastructure:** Avoid duplicate pytest module basenames; use `conftest.py` `sys.path` patterns instead of treating `tests` as an installable package; use Vitest-specific jest-dom entry points.
- **Integration debugging:** When a test fails, verify fixture/seed data before changing application code.

The debugging phase left the application in a healthy state — **200 automated tests passing** — with one documented frontend/API search semantics gap and several minor UX/documentation improvements identified for future work.
