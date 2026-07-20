# Reflection

Post-implementation reflection on the Support Ticket Management System — an AI-assisted full-stack assessment project completed in July 2026.

---

## What Was Built

A **Support Ticket Management System** monorepo with:

| Layer | Deliverable |
|-------|-------------|
| **Backend** | FastAPI REST API — 9 endpoints, layered architecture (routes → services → repositories → ORM), status state machine, composable search, CSV export, centralized error handling |
| **Frontend** | React (Vite) SPA — 6 pages, 24+ components, Axios API client, plain CSS, debounced filters, blob CSV download |
| **Database** | SQLite — 3 tables (`users`, `tickets`, `comments`), idempotent JSON seed (3 users, 6 tickets, 6 comments) |
| **Tests** | **200 automated tests** — 169 backend (unit + integration) + 31 frontend (Vitest + RTL) |
| **Documentation** | 25+ markdown artifacts including API contract, data model, test strategy, prompt histories, debugging notes, and code review |

Core user journey works end-to-end: create → view → edit → change status → add comments → search/filter → export CSV.

---

## How AI Was Used Throughout the Project Lifecycle

AI (Cursor Agent) was the primary development assistant across every phase:

| Phase | AI role | Key outputs |
|-------|---------|-------------|
| **Planning** | Structured requirements, acceptance criteria, repository layout | `requirements-analysis.md`, `acceptance-criteria.md`, folder scaffold |
| **Design** | Schema, API contract, UI flow before any code | `data-model.md`, `api-contract.md`, `ui-flow.md` |
| **Scaffolding** | Backend/frontend skeleton, config, SQLAlchemy setup | `src/backend/`, `src/frontend/`, Pydantic Settings |
| **Backend** | Models, repos, services, routes, search, export, seed | Full REST API, 169 backend tests |
| **Frontend** | Components, pages, API integration, UI polish | Complete SPA, 31 frontend tests |
| **Testing** | Strategy, test reorganization, workflow validation | `test-strategy.md`, `tests/backend/services/`, `tests/backend/integration/` |
| **Debugging** | Diagnosis and fixes for 14 issues | `debugging-notes.md`, enum fix, blob parsing, Vitest setup |
| **Documentation** | README, design notes, prompt histories, PR description | All root docs + `ai-prompts/*.md` |
| **Code review** | Architecture review, gap analysis, fix tracking | `code-review-notes.md`, `review-fixes.md` |

Prompt histories are preserved in `ai-prompts/` — one file per phase — so decisions remain auditable.

---

## What AI Helped With Most

1. **Boilerplate and scaffolding speed** — FastAPI project structure, React/Vite setup, pytest fixtures, and repository patterns were generated quickly with correct conventions.

2. **Design artifact generation** — Turning raw requirements into structured `data-model.md`, `api-contract.md`, and `ui-flow.md` before coding reduced rework. Implementation followed these artifacts closely.

3. **Test authoring** — AI wrote 200 tests including parametrized status machine tests, integration tests with DB assertions, and Vitest component tests. Reorganizing into `services/` and `integration/` packages was also AI-driven.

4. **Debugging obscure issues** — SQLite enum storage, pytest import collisions, Vitest `expect is not defined`, and Axios blob error parsing were diagnosed faster with AI tracing imports and suggesting targeted fixes.

5. **Documentation at scale** — Maintaining consistent markdown across README, test results, debugging notes, prompt histories, and PR description would have been tedious manually; AI kept cross-references and test counts accurate.

**Less impactful areas:** AI occasionally generated corrupted files (`Card.jsx`) or wrong import paths during batch component creation — requiring human verification via `npm run build`.

---

## Situations Where AI Suggestions Were Modified or Rejected

| AI suggestion | Action | Reason |
|---------------|--------|--------|
| Store enums with default SQLAlchemy behavior | **Modified** — added `enum_column()` | SQLite stored member names, not contract values |
| Merge status update into `PATCH /tickets/{id}` | **Rejected** | API contract separates field updates from status transitions |
| Add JWT authentication | **Rejected** | Out of assessment scope; `X-User-Id` header sufficient |
| Add Playwright E2E immediately | **Rejected** | 200 existing tests + workflow smoke test adequate for scope |
| Add Redux/global state | **Rejected** | Page-level state sufficient; no prop-drilling pain |
| Fix search `title` → `q` during workflow review | **Deferred** | Documented as known issue; one-line fix reserved for follow-up PR |
| Add user selector in workflow review pass | **Deferred** | UX scope expansion; static default sufficient for demo |
| Use `tests.*` absolute imports in service tests | **Modified** — `sys.path` in conftest | `tests` package not on PYTHONPATH |
| Jest-style `@testing-library/jest-dom` import | **Modified** — use `/vitest` entry | `expect is not defined` in Vitest |
| CSV columns from early `api-contract.md` draft | **Modified** | User prompt specified 7 columns; implementation prompt took precedence |

---

## How AI-Generated Output Was Validated

| Method | When applied |
|--------|--------------|
| **`pytest tests/backend/ -v`** | After every backend feature and test change (169 tests) |
| **`npm run test`** | After frontend components and Vitest setup (31 tests) |
| **`npm run build`** | After UI component batches — caught `Card.jsx` and CSS import errors |
| **Contract comparison** | API responses checked against `api-contract.md` field names and status codes |
| **Workflow smoke test** | 8-step `TestClient` journey covering create through export |
| **Acceptance criteria** | Features mapped to checklists in `acceptance-criteria.md` |
| **Manual browser checklist** | Documented in `frontend-verification.md` |
| **Code review pass** | Architecture, security, and gap analysis in `code-review-notes.md` |

**Rule followed:** No AI output was accepted without a verification step. When tests failed, fixture data and imports were checked before changing application code.

---

## Lessons Learned

### Technical

- **SQLite requires explicit configuration** — enum `values_callable`, `PRAGMA foreign_keys=ON`, and verifying actual stored values (not Python display).
- **FastAPI route order matters** — static `/export` must precede `/{ticket_id}`; add regression tests for path collisions.
- **Axios blob responses need special error handling** — `responseType: 'blob'` returns JSON errors inside Blobs.
- **Vitest ≠ Jest** — use `@testing-library/jest-dom/vitest` and global `cleanup()`.
- **Pytest module names derive from filenames** — duplicate basenames across packages cause import collisions.

### Process

- **Design before code pays off** — `api-contract.md` and `data-model.md` prevented API/schema drift during implementation.
- **Incremental prompts beat monolithic ones** — one feature per prompt (status workflow, search, export) kept changes reviewable.
- **Document gaps explicitly** — search `title` vs `q` mismatch tracked in `test-results.md` rather than silently ignored.
- **Prompt histories are valuable** — `ai-prompts/*.md` made final documentation and reflection accurate without relying on memory.
- **Build after component batches** — `npm run build` catches syntax errors that dev server might mask.

---

## What Would Be Improved in a Future Iteration

| Area | Improvement |
|------|-------------|
| **Search UX** | Map UI filter to API `q` for keyword search across title + description |
| **User context** | Wire user selector to `userContext.js` / `X-User-Id` |
| **Testing** | Add Playwright E2E for page-level flows; test create/edit/detail pages |
| **Database** | Add Alembic migrations instead of `create_all` |
| **Security** | Real authentication and role-based permissions |
| **Dashboard** | Implement metrics or redirect `/` to `/tickets` |
| **Pagination** | Server-side pagination for ticket list at scale |
| **CI pipeline** | GitHub Actions running pytest + vitest + build on every push |
| **Contract sync** | Automate or test that frontend `toTicketListParams()` matches API params |

---

## Reusable Prompts, Templates, and Workflows

### Prompt patterns that worked well

1. **Structured document prompts** — Provide exact markdown headings (used for `test-strategy.md`, `debugging-notes.md`, `test-results.md`). AI output matched the required format.

2. **Feature prompts with constraints** — "Implement X. Requirements: A, B, C. Do not implement Y." Kept scope bounded (e.g., status workflow, CSV export).

3. **Review prompts with journey steps** — 8-step workflow validation caught the search param mismatch.

4. **Meta-documentation prompts** — "Based on conversation history, create `ai-prompts/testing.md` with format X" produced accurate audit trails.

### Templates developed

| Template | Location | Purpose |
|----------|----------|---------|
| Prompt history format | `ai-prompts/*.md` | Objective, Prompt, Summary, Accepted, Modified, Outcome |
| Debugging issue format | `debugging-notes.md` | Problem → Investigation → Resolution → Verification → Lessons |
| Review fix format | `review-fixes.md` | Issue → Recommendation → Action → Outcome |
| Frontend verification matrix | `frontend-verification.md` | Automated vs manual per feature |
| Candidate info template | `candidate-info.md` | Assessment submission fields with placeholders |

### Workflows

| Workflow | Description |
|----------|-------------|
| **Plan → design → implement → test → document** | Documented in `tool-workflow.md` and `tool-specific/cursor-workflow/README.md` |
| **Feature + test loop** | Implement feature → run pytest → fix → proceed |
| **Frontend build gate** | Create components → `npm run build` → fix → add Vitest tests |
| **Documentation sweep** | Final pass updating README, design notes, PR description from actual codebase |

These artifacts make the project reproducible for future assessments or as a starter template for similar ticket systems.
