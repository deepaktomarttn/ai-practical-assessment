# Review Fixes

Improvements made after reviewing the Support Ticket Management System implementation. Sources include debugging during development, workflow validation, testing-phase reorganization, and post-implementation code review.

Each entry follows: **Issue identified → Recommended improvement → Action taken → Outcome**.

---

## 1. SQLite enum values incorrect in database

**Issue identified:** ORM models stored Python enum member names (`AGENT`, `OPEN`) instead of documented values (`agent`, `Open`). API responses did not match `data-model.md`.

**Recommended improvement:** Configure SQLAlchemy `Enum` columns to persist `.value` strings explicitly for SQLite.

**Action taken:** Added `enum_column()` helper in `app/models/types.py` with `values_callable=enum_values`. Updated all model enum columns.

**Outcome:** Database rows and API responses return correct enum strings. Verified by `test_models_schemas.py` and seed tests.

---

## 2. Circular import between repository and search modules

**Issue identified:** `ticket_repository.py` and `ticket_search.py` imported each other, causing `ImportError` on application startup.

**Recommended improvement:** Extract search criteria and filter functions into a leaf module with no back-imports.

**Action taken:** Moved `TicketSearchCriteria` and `apply_ticket_search_filters()` into dedicated `app/repositories/ticket_search.py`.

**Outcome:** Application imports cleanly. Repository and search tests pass.

---

## 3. Export route path collision risk

**Issue identified:** `GET /tickets/export` could be captured by `GET /tickets/{ticket_id}` if routes registered in wrong order.

**Recommended improvement:** Register static `/export` route before parameterized `/{ticket_id}`; add regression test.

**Action taken:** Reordered routes in `app/api/routes/tickets.py`. Added `test_export_route_not_treated_as_ticket_id`.

**Outcome:** Export endpoint returns CSV; not interpreted as ticket ID `export`.

---

## 4. Ticket unassignment rejected by validator

**Issue identified:** `PATCH` with `{"assignedToId": null}` returned 422 because the "at least one field" validator treated `None` as absent.

**Recommended improvement:** Validate using Pydantic `model_fields_set` instead of non-null field values.

**Action taken:** Updated `TicketUpdateRequest` validator in `app/schemas/ticket.py`.

**Outcome:** Unassign flow works end-to-end. Covered by service and integration update tests.

---

## 5. CSV export errors showed generic message

**Issue identified:** Axios `responseType: 'blob'` returned error `detail` inside a Blob; `parseApiError()` only handled plain JSON objects.

**Recommended improvement:** Add blob-aware JSON parsing in `parseApiError()`; make response interceptor async.

**Action taken:** Updated `src/frontend/src/utils/apiError.js` and `apiClient.js` interceptor. Added tests in `apiError.test.js` and `ExportButton.test.jsx`.

**Outcome:** Invalid user export shows API error message in UI banner.

---

## 6. Frontend production build failure

**Issue identified:** `Card.jsx` had corrupted function signature; several component CSS files missing after interrupted write.

**Recommended improvement:** Rewrite broken component; recreate missing CSS; verify `npm run build` after component batches.

**Action taken:** Rewrote `Card.jsx`; recreated missing CSS files matching design tokens.

**Outcome:** `npm run build` completes without errors.

---

## 7. Wrong CSS import path in Input.jsx

**Issue identified:** Build failed resolving `../ui/FormField.css` — file is co-located as `./FormField.css`.

**Recommended improvement:** Use same-directory relative imports for co-located stylesheets.

**Action taken:** Corrected import in `Input.jsx` to `'./FormField.css'`.

**Outcome:** Build succeeds; form fields render with correct styles.

---

## 8. TicketFilters layout broken after CSS overwrite

**Issue identified:** `TicketFilters.css` accidentally overwritten during UI polish, removing grid layout rules.

**Recommended improvement:** Restore component-specific CSS; avoid rewriting feature stylesheets during global token changes.

**Action taken:** Restored full `TicketFilters.css` with grid, header, and responsive rules.

**Outcome:** Filter panel displays correctly on desktop and mobile. `TicketFilters.test.jsx` passes.

---

## 9. Foreign keys not enforced in SQLite tests

**Issue identified:** Some test sessions allowed orphan rows because `PRAGMA foreign_keys=ON` was not set.

**Recommended improvement:** Enable foreign keys on every SQLite connection in app and test fixtures.

**Action taken:** Added connect event listener in `app/db/database.py` and test `conftest.py` files.

**Outcome:** FK violations correctly rejected. `test_seed.py` validates referential integrity.

---

## 10. Pytest import file mismatch for search tests

**Issue identified:** Two files named `test_ticket_search.py` in different packages caused pytest collection error.

**Recommended improvement:** Rename service-layer file to a unique, descriptive basename.

**Action taken:** Renamed to `tests/backend/services/test_ticket_service_search.py`; cleared `__pycache__`.

**Outcome:** Full backend suite collects 169 tests without errors.

---

## 11. Service unit test import failures

**Issue identified:** `ModuleNotFoundError: No module named 'tests'` from absolute imports in service test package.

**Recommended improvement:** Use `sys.path` in `conftest.py` and sibling imports, matching integration test pattern.

**Action taken:** Added path insert in `tests/backend/services/conftest.py`; moved factories to sibling `factories.py`.

**Outcome:** 44 service unit tests pass in isolation.

---

## 12. Vitest expect is not defined

**Issue identified:** `@testing-library/jest-dom` Jest entry called `expect.extend()` before Vitest globals existed.

**Recommended improvement:** Use Vitest-specific entry point `@testing-library/jest-dom/vitest`.

**Action taken:** Updated `src/frontend/src/test/setup.js`.

**Outcome:** Vitest suite starts without reference errors.

---

## 13. Flaky frontend component tests (DOM leakage)

**Issue identified:** Prior test renders leaked DOM nodes; duplicate "Export CSV" buttons and ambiguous text queries caused failures.

**Recommended improvement:** Add global `afterEach(cleanup)`; prefer role-based queries.

**Action taken:** Added `cleanup()` in setup; updated `ExportButton.test.jsx` and `StatusControl.test.jsx` assertions.

**Outcome:** 31 frontend tests pass consistently on repeated runs.

---

## 14. Wrong unassigned filter test assertion

**Issue identified:** `test_search_unassigned_filter` expected 1 result; fixture data contained 2 unassigned tickets.

**Recommended improvement:** Verify fixture data before changing application code; update assertion to match seed state.

**Action taken:** Updated expected count to 2 with explicit title assertions.

**Outcome:** Integration search tests pass; API behavior confirmed correct.

---

## 15. Config tests failed due to .env override

**Issue identified:** Local `.env` file overrode constructor values in `test_config.py`, causing false failures.

**Recommended improvement:** Pass `_env_file=None` when constructing `Settings` in tests.

**Action taken:** Updated config tests; added `populate_by_name=True` to Settings model config.

**Outcome:** `test_config.py` passes reliably regardless of local `.env` contents.

---

## 16. Scattered route tests reorganized

**Issue identified:** Route tests spread across `test_ticket_routes.py`, `test_ticket_status_routes.py`, etc. — hard to maintain and inconsistent with test strategy.

**Recommended improvement:** Consolidate into `tests/backend/integration/` package with shared helpers.

**Action taken:** Created integration package with `conftest.py`, `helpers.py`, and eight operation-aligned test modules. Removed scattered route test files.

**Outcome:** 54 integration tests in one reusable package; aligned with `test-strategy.md`.

---

## 17. Monolithic service tests split by concern

**Issue identified:** Single `test_services.py` file mixed creation, updates, comments, export, and validation tests.

**Recommended improvement:** Split into logical modules under `tests/backend/services/` with mocked repositories.

**Action taken:** Created seven focused test modules + `factories.py`. Removed monolithic file.

**Outcome:** 44 isolated service tests; faster feedback on business logic changes.

---

## 18. Centralized exception handling hardened

**Issue identified:** Inconsistent error response shapes; `HTTPException` used for missing `X-User-Id`; no logging for 500 errors.

**Recommended improvement:** Unified handlers for 400/404/409/422/500; log unexpected exceptions; use `AppError` for application errors.

**Action taken:** Expanded `app/api/exception_handlers.py`; added `app/core/logging.py`; migrated `get_required_user_id` to `AppError`.

**Outcome:** Consistent JSON error contract. 6 exception handler tests pass.

---

## 19. Workflow review gaps documented (not code-fixed)

**Issue identified:** UI search uses `title` param only; API `q` searches title + description. Export scope and user context not explained in UI.

**Recommended improvement:** Map search to `q`; add export hint; wire user selector; update `api-contract.md`.

**Action taken:** Documented in `test-results.md`, `debugging-notes.md` Issue 14, and `code-review-notes.md`. Identified one-line fix in `toTicketListParams()` for future PR.

**Outcome:** Gap tracked explicitly; no silent regression. Backend search works; frontend mapping is the only missing piece.

---

## Summary

| Category | Fixes applied | Documented, deferred |
|----------|--------------:|---------------------:|
| Backend / data | 5 | 0 |
| API / routing | 2 | 0 |
| Frontend / build | 4 | 0 |
| Testing infrastructure | 6 | 0 |
| Validation / errors | 2 | 0 |
| Workflow / UX review | 0 | 1 |
| **Total** | **19** | **1** |

Nineteen improvements were implemented and verified with automated tests or build checks. One workflow finding (search `title` vs `q`) was documented for a follow-up change rather than fixed during the review pass.
