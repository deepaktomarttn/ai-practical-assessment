# Debugging Notes

Significant debugging activities performed during implementation of the Support Ticket Management System. Issues are ordered roughly by when they were encountered (backend foundation → API → frontend → testing).

---

## Issue 1

### Problem

SQLite stored Python enum **member names** (e.g. `AGENT`, `OPEN`) instead of the display **values** defined in `data-model.md` (e.g. `agent`, `Open`). API responses and seed data did not match the documented contract.

### Investigation

After creating ORM models and running initial inserts, database rows contained `AGENT` rather than `agent`. SQLAlchemy's default `Enum` behavior with `native_enum=False` still persisted enum names unless `values_callable` was configured. Compared stored values against `UserRole`, `TicketPriority`, and `TicketStatus` definitions in `app/models/enums.py` and the schema in `data-model.md`.

### Resolution

Added `enum_column()` helper in `app/models/types.py` with `values_callable=enum_values` so SQLite columns store enum `.value` strings. Updated all model columns to use `enum_column()` instead of raw `SAEnum`.

### Verification

- Model and schema tests in `tests/backend/test_models_schemas.py` confirm serialized values match camelCase API output.
- Seed script and repository tests insert and read correct enum strings.
- API responses return `"Open"`, `"High"`, `"agent"` as documented.

### Lessons Learned

SQLite has no native enum type; SQLAlchemy enum persistence must be configured explicitly. Always verify what is actually stored in the database, not just what the Python enum displays in code.

---

## Issue 2

### Problem

Application failed to start with an `ImportError` when loading ticket repository and search modules. `ticket_repository.py` and `ticket_search.py` imported each other circularly.

### Investigation

Python import traceback showed the cycle: `ticket_repository` → `ticket_search` → `ticket_repository`. Occurred when adding composable search filters to `TicketRepository.list_with_summary()`.

### Resolution

Moved `TicketSearchCriteria` dataclass and filter functions into a dedicated `app/repositories/ticket_search.py` module. `TicketRepository` imports criteria and `apply_ticket_search_filters` without exporting types back into the search module.

### Verification

- Application imports cleanly; `pytest tests/backend/test_repositories.py` and `test_ticket_search.py` pass.
- Search and list endpoints return filtered results.

### Lessons Learned

Extract shared query types into a leaf module when repository and search logic grow together. Keep filter composition separate from CRUD methods to avoid import cycles.

---

## Issue 3

### Problem

`GET /api/v1/tickets/export` was at risk of being captured by `GET /api/v1/tickets/{ticket_id}` if route registration order was wrong, treating `"export"` as a ticket ID.

### Investigation

Reviewed FastAPI route matching in `app/api/routes/tickets.py`. Static path segments must be registered **before** parameterized `/{ticket_id}` routes. Confirmed by attempting requests to `/tickets/export` during route setup.

### Resolution

Registered `@router.get("/export")` above `@router.get("/{ticket_id}")` in `tickets.py`. Added integration test `test_export_route_not_treated_as_ticket_id` in `tests/backend/integration/test_export_tickets_csv.py`.

### Verification

- `GET /tickets/export` returns `200` with `text/csv` content type.
- `GET /tickets/export` is not interpreted as ticket ID `export`.
- Integration and export route tests pass.

### Lessons Learned

In FastAPI/Starlette, route declaration order matters for static vs dynamic segments. Add a regression test whenever a static path shares a prefix with a path parameter.

---

## Issue 4

### Problem

CSV export download failed silently or showed a generic error when the API returned a JSON error body (e.g. `404` for unknown user) because Axios used `responseType: 'blob'` and the error `detail` was inside a `Blob`, not parsed JSON.

### Investigation

Reproduced by calling `GET /tickets/export` with an invalid `X-User-Id`. Network tab showed `404` with a blob response body. `parseApiError()` in `apiClient.js` only handled `error.response.data` as a plain object; blob responses fell through to the generic unexpected-error message.

### Resolution

Updated `parseApiError()` in `src/frontend/src/utils/apiError.js` to detect `data instanceof Blob`, call `await data.text()`, and `JSON.parse()` the result before extracting `detail`. Made the Axios response interceptor `async` to await parsed errors. `ExportButton` surfaces the normalized message in an `ErrorMessage` banner.

### Verification

- `src/frontend/src/utils/apiError.test.js` includes a blob error body test.
- `ExportButton.test.jsx` confirms error feedback on rejected export.
- Manual export with valid user downloads CSV; invalid user shows API error message.

### Lessons Learned

Any Axios request using `responseType: 'blob'` needs parallel error-handling for blob-encoded JSON. Error parsing utilities should be tested with both JSON and blob payloads.

---

## Issue 5

### Problem

Frontend production build (`npm run build`) failed. `Card.jsx` had a corrupted function declaration, and several co-located CSS files were missing after an interrupted write during the UI component pass.

### Investigation

Vite build reported a syntax error in `src/frontend/src/components/ui/Card.jsx`. Inspecting the file showed a broken `function Card` signature. Several `*.css` files referenced by components (`Card.css`, form field styles, etc.) were absent from disk.

### Resolution

Rewrote `Card.jsx` with a valid function component and default/named exports. Recreated missing CSS files to match the design token patterns used elsewhere in `src/frontend/src/styles/global.css`.

### Verification

- `npm run build` completes without errors.
- Card-based layouts render on ticket list, detail, filters, and status panels.

### Lessons Learned

When batch-creating many component files, verify the production build after each logical group. Syntax errors in shared primitives block the entire frontend bundle.

---

## Issue 6

### Problem

`Input.jsx` failed to resolve its stylesheet at build time. Import path pointed to a non-existent location.

### Investigation

Build error referenced `../ui/FormField.css` from `Input.jsx`. `FormField.css` lives alongside `Input.jsx` in `components/ui/`, not in a parent `ui` re-export folder.

### Resolution

Corrected import in `Input.jsx` from `'../ui/FormField.css'` to `'./FormField.css'`. Applied the same co-located import pattern used by `Select.jsx` and `TextArea.jsx`.

### Verification

- `npm run build` succeeds.
- Form fields on create/edit ticket pages render labels, errors, and focus styles.

### Lessons Learned

Co-located CSS should use relative same-directory imports (`./`). Grep for `../ui/` imports after adding new form components.

---

## Issue 7

### Problem

Ticket filter panel layout broke on the list page — filter grid styles were missing or incorrect after a UI polish pass.

### Investigation

Compared rendered output against `TicketFilters.jsx` markup. `TicketFilters.css` had been accidentally overwritten with unrelated content during a global style refinement, removing grid and header rules.

### Resolution

Restored `TicketFilters.css` with the full grid layout, header, refreshing indicator, and responsive stacking rules intended for the search/filter card.

### Verification

- Filter controls display in a multi-column grid on desktop and stack on narrow viewports.
- `TicketFilters.test.jsx` passes; list page layout verified in browser.

### Lessons Learned

When editing shared or feature CSS during a cross-cutting polish, diff feature-specific stylesheets before committing. Prefer additive token changes over rewriting component CSS files in place.

---

## Issue 8

### Problem

SQLite foreign key constraints appeared not to enforce in tests — orphan rows could be inserted in some test sessions, causing misleading pass/fail behavior.

### Investigation

Repository tests inserting invalid `created_by_id` values sometimes succeeded without `PRAGMA foreign_keys=ON`. SQLite disables foreign keys by default for each connection unless explicitly enabled.

### Resolution

Added an SQLAlchemy `connect` event listener in test fixtures (`tests/conftest.py` and per-module fixtures) that executes `PRAGMA foreign_keys=ON` on every in-memory connection.

### Verification

- Repository tests confirm FK violations are rejected.
- `tests/backend/test_seed.py` validates referential integrity across users, tickets, and comments.

### Lessons Learned

Always enable `PRAGMA foreign_keys=ON` for SQLite in tests and development. Do not assume SQLAlchemy `ForeignKey` declarations enforce constraints without it.

---

## Issue 9

### Problem

Pytest failed during test collection with `import file mismatch` — module `test_ticket_search` was loaded from two different file paths.

### Investigation

Error message showed collision between:
- `tests/backend/test_ticket_search.py` (repository-level search tests)
- `tests/backend/services/test_ticket_search.py` (service-layer search tests, later renamed)

Both files shared the same module name `test_ticket_search`, and `__pycache__` retained stale bytecode.

### Resolution

Renamed service-layer file to `tests/backend/services/test_ticket_service_search.py` to reflect its scope and avoid basename collision. Cleared `__pycache__` directories under `tests/`.

### Verification

- `pytest tests/backend/` collects and runs 169 tests without collection errors.
- Both repository and service search suites execute independently.

### Lessons Learned

Pytest module names derive from filenames; duplicate basenames across packages cause import conflicts. Use descriptive, unique test file names (e.g. `test_ticket_service_search.py` vs `test_ticket_search.py`).

---

## Issue 10

### Problem

New service unit tests in `tests/backend/services/` failed at import time with `ModuleNotFoundError: No module named 'tests'`.

### Investigation

Test modules used `from tests.backend.services.conftest import ...` and `from tests.backend.services.factories import ...`. The `tests` package is not on `PYTHONPATH`; only `src/backend` is added via root `tests/conftest.py`.

### Resolution

Moved shared factories to `tests/backend/services/factories.py`. Added `sys.path.insert(0, ...)` in `tests/backend/services/conftest.py` so test modules can `from factories import make_ticket`. Removed invalid absolute imports from test files.

### Verification

- `pytest tests/backend/services/` — 44 tests pass.
- Full backend suite: 169 passed.

### Lessons Learned

Keep test helpers in importable sibling modules and adjust `sys.path` in `conftest.py` rather than treating `tests` as an installable package. Follow patterns already established in `tests/backend/integration/helpers.py`.

---

## Issue 11

### Problem

Frontend Vitest suite failed on startup with `ReferenceError: expect is not defined` when loading `@testing-library/jest-dom`.

### Investigation

`src/frontend/src/test/setup.js` imported `@testing-library/jest-dom` (Jest-style entry), which calls `expect.extend()` at load time. Vitest does not expose global `expect` unless `globals: true` is set or the Vitest-specific entry point is used.

### Resolution

Changed setup to `import '@testing-library/jest-dom/vitest'`. Added `afterEach(cleanup)` from React Testing Library for test isolation. Configured `pool: 'forks'` in `vite.config.js` to avoid worker pool instability in some environments.

### Verification

- `npm run test` — 31 tests pass across 9 files.
- Component tests no longer leak DOM nodes between cases.

### Lessons Learned

Use `@testing-library/jest-dom/vitest` with Vitest, not the Jest entry point. Always add RTL `cleanup()` in setup when testing components that mount DOM trees.

---

## Issue 12

### Problem

Integration test `test_search_unassigned_filter` failed — expected one unassigned ticket but the API returned two.

### Investigation

Sample fixture seeds three tickets: one assigned to Bob, one created by Bob (unassigned), and one created by Alice (unassigned). The test incorrectly assumed only Alice's ticket lacked an assignee. API behavior was correct; the assertion was wrong.

### Resolution

Updated expected count to `2` and asserted titles `{"Printer offline", "Email delivery delay"}` with `assignee is None` on all results.

### Verification

- `pytest tests/backend/integration/test_search_tickets.py` passes.
- Manual API call `GET /tickets?unassigned=true` returns both unassigned tickets.

### Lessons Learned

When an integration test fails, verify fixture data before changing application code. Document seed/fixture assignee state in test comments when multiple unassigned rows exist.

---

## Issue 13

### Problem

Vitest component tests failed due to DOM leakage and ambiguous queries — multiple buttons or labels appeared after prior tests in the same file.

### Investigation

`ExportButton.test.jsx` found two "Export CSV" buttons. `StatusControl.test.jsx` found duplicate "Change status to" labels. Prior test renders were not unmounted; `getByText('Export failed')` matched both title and message nodes.

### Resolution

Added `afterEach(cleanup)` in `src/frontend/src/test/setup.js`. Updated assertions to use `getByRole('alert')`, `toBeDisabled()`, and `fireEvent.change` instead of ambiguous `getByText` where the UI duplicates strings.

### Verification

- All 31 frontend tests pass consistently on repeated runs.
- No duplicate-element query failures.

### Lessons Learned

Use RTL `cleanup()` globally. Prefer role-based queries (`getByRole('alert')`, `getByLabelText`) over raw text when components repeat strings in title and body.

---

## Issue 14

### Problem

Workflow review identified that the UI search filter sends `title` (title-only match) while the API supports `q` (keyword search across title and description). Users cannot find tickets by description-only keywords from the list page.

### Investigation

Traced `TicketFilters` → `toTicketListParams()` → `GET /tickets`. Backend `TicketSearchCriteria` applies `_filter_title` and `_filter_keyword` separately. API smoke test confirmed `?q=beta` matches description text but `?title=beta` does not. Acceptance criteria expect keyword search across title and description.

### Resolution

**Not yet fixed** — documented as a known issue in `test-results.md` and the workflow review. Low-risk fix identified: map the UI search field to `q` instead of `title` in `toTicketListParams()`.

### Verification

- Backend search tests confirm `q` works correctly.
- Frontend `ticketFilters.test.js` currently asserts `title` param mapping (will need update when fix is applied).

### Lessons Learned

Align UI filter parameters with API contract early. When the backend supports multiple search modes (`title` vs `q`), document which one the UI uses and add an integration test that mirrors the frontend param mapping.
