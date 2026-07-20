# Final AI Usage Summary

Chronological summary of AI assistance across the Support Ticket Management System project (July 2026). AI tool: **Cursor Agent**. Prompt histories: `ai-prompts/*.md`.

---

## Timeline Overview

```
Planning (6 prompts) → Design (5) → Scaffolding (6+) → Backend (10) → Frontend (13)
    → Testing (6) → Debugging (11) → Documentation (12+) → Code Review (4)
```

**Total:** ~70+ distinct user prompts across the project lifecycle.  
**Outputs:** Full-stack application, 200 passing tests, 25+ documentation files.

---

## Planning

**When:** Project start (July 20–21, 2026)  
**Prompt history:** [ai-prompts/planning.md](ai-prompts/planning.md)

| Prompt | Impact |
|--------|--------|
| Repository structure review | Established monorepo layout: `src/frontend/`, `src/backend/`, `tests/`, `database/`, `ai-prompts/` |
| Requirements analysis | `requirements-analysis.md` — 10 functional requirements, business rules, edge cases |
| Acceptance criteria | `acceptance-criteria.md` — testable checklists per feature |
| Data model design | `data-model.md` — 3-table schema, enums, FK behaviors |
| API contract design | `api-contract.md` — 9 endpoints, error contract, `X-User-Id` |
| UI flow design | `ui-flow.md` — pages, components, user flows |

**Major decisions:** Monorepo with documentation at root; header-based user context (no auth); SQLite for persistence; camelCase JSON API.

**Evaluation:** Requirements mapped to acceptance criteria before coding. Repository changes (`.gitignore`, `tests/backend/`, `database/seeds/`) accepted with documented rationale.

---

## Design

**When:** Before application code  
**Prompt history:** [ai-prompts/design.md](ai-prompts/design.md)

AI produced the three design artifacts that guided all implementation:

- **Database:** users, tickets, comments in 3NF with CHECK constraints on enums
- **API:** REST under `/api/v1`, separate status endpoint, CSV export scoped to creator
- **UI:** 3 core pages (list, create, detail+edit+status+comments), 24 components, plain CSS

**Greatest impact:** `api-contract.md` — every backend route and frontend service method was validated against it.

**Evaluation:** Cross-referenced API endpoints against UI flows. Open questions (search scope, user selector) documented rather than assumed.

---

## Project Scaffolding

**When:** After design, before features  
**Prompt history:** [ai-prompts/implementation.md](ai-prompts/implementation.md), [ai-prompts/architecture.md](ai-prompts/architecture.md)

| Area | AI output |
|------|-----------|
| Backend | FastAPI skeleton, Pydantic Settings, SQLAlchemy engine/session, health endpoint |
| Frontend | Vite + React Router, AppLayout, Axios stub, placeholder pages |
| Config | `.env.example` files, CORS, database URL resolution, Vite proxy |

**Major decisions:**

- Layered backend: `api/routes/` → `services/` → `repositories/` → `models/`
- `config/api.js` + `services/apiClient.js` separation on frontend
- `PRAGMA foreign_keys=ON` on SQLite connections

**Evaluation:** App import and startup verified. Config tests written with `_env_file=None` to avoid `.env` override issues.

---

## Backend Implementation

**When:** Core development phase  
**Prompt history:** [ai-prompts/backend-development.md](ai-prompts/backend-development.md)

10 feature prompts in sequence:

1. Domain models + Pydantic schemas
2. Repository layer
3. Service layer + state machine
4. Ticket CRUD APIs
5. Comment APIs
6. Status workflow API
7. Ticket search
8. CSV export
9. Validation + exception handling
10. Sample data seeding

**Greatest impact prompts:**

- **Service layer** — centralized business rules; `assignedToId: null` validator fix
- **Status workflow** — `_ALLOWED_TRANSITIONS` table reused across services and tests
- **Search** — composable filter registry (after circular import fix)
- **Exception handling** — consistent 400/404/409/422/500 JSON contract

**Evaluation:** `pytest` after each prompt; grew from ~10 to **169 backend tests**.

---

## Frontend Implementation

**When:** After backend API available  
**Prompt history:** [ai-prompts/frontend-development.md](ai-prompts/frontend-development.md)

13 prompts: scaffold → routing → API client → UI components → 8 feature pages → UI refinement.

**Greatest impact prompts:**

- **API configuration** — `parseApiError()`, `ApiError` class, `X-User-Id` interceptor
- **UI components** — 11 reusable primitives (required build-fix pass after corrupted `Card.jsx`)
- **Status management** — `statusTransitions.js` mirroring backend
- **CSV export** — blob download + async blob error parsing

**Evaluation:** `npm run build` after component batches; `npm run dev` with backend for spot checks.

---

## Testing

**When:** After feature development  
**Prompt history:** [ai-prompts/testing.md](ai-prompts/testing.md)

6 dedicated testing prompts:

1. `test-strategy.md`
2. Backend service unit tests (44 tests, mocked repos)
3. API integration tests (54 tests, TestClient)
4. Frontend review + Vitest (31 tests)
5. Workflow validation (8-step smoke test)
6. `test-results.md`

**Greatest impact:** Integration test package — consolidated scattered route tests into `tests/backend/integration/` with shared helpers.

**Evaluation:** All 200 tests must pass before documenting results. Workflow review identified search gap without blocking release.

---

## Debugging

**When:** Throughout implementation and testing  
**Prompt history:** [ai-prompts/debugging.md](ai-prompts/debugging.md)

14 significant issues resolved; documented in `debugging-notes.md`:

| Category | Examples |
|----------|----------|
| Backend | Enum storage, circular import, route ordering |
| Frontend | Blob errors, build failures, CSS overwrite |
| Testing | FK pragma, import collisions, Vitest setup, wrong assertions |

**Greatest impact:** `enum_column()` fix — without it, entire API contract would have been wrong.

**Evaluation:** Each fix verified by targeted test or build command before proceeding.

---

## Documentation

**When:** Continuous + final sweep  
**Prompt history:** [ai-prompts/documentation.md](ai-prompts/documentation.md)

Documentation produced across the project:

| Phase | Files |
|-------|-------|
| Planning/Design | `requirements-analysis.md`, `acceptance-criteria.md`, `data-model.md`, `api-contract.md`, `ui-flow.md` |
| Testing | `test-strategy.md`, `test-results.md`, `frontend-verification.md` |
| Debugging | `debugging-notes.md` |
| Meta | `ai-prompts/*.md` (8 phase histories) |
| Final | `README.md`, `tool-workflow.md`, `implementation-plan.md`, `design-notes.md`, `database/setup-notes.md`, `candidate-info.md` |

**Greatest impact:** Prompt history files — made final reflection and this summary accurate and auditable.

**Evaluation:** Documentation references actual test counts, file paths, and commands verified against the codebase.

---

## Code Review

**When:** Post-implementation  
**Prompt history:** [ai-prompts/code-review.md](ai-prompts/code-review.md)

| Review | Output |
|--------|--------|
| Backend hardening | Centralized exception handlers |
| Frontend feature review | Vitest tests + `frontend-verification.md` |
| Workflow validation | Search gap, export scope, user context documented |
| Full code review | `code-review-notes.md`, `review-fixes.md`, `pr-description.md` |

**Greatest impact:** Workflow review — caught `title` vs `q` search mismatch that unit tests alone missed.

**Evaluation:** Review-only prompts documented gaps in `test-results.md` rather than silently fixing everything.

---

## Major Architectural Decisions (AI-Influenced)

| Decision | AI role | Final choice |
|----------|---------|--------------|
| Layered monorepo | Recommended in planning prompt | Accepted |
| No authentication | Designed in API contract | Accepted (assessment scope) |
| Separate status endpoint | API design prompt | Accepted |
| `create_all` vs Alembic | Scaffolding suggestion | Accepted; migrations deferred |
| Plain CSS vs UI library | UI flow prompt | Accepted |
| Vitest vs Jest | Testing strategy | Accepted (Vite-native) |
| Service tests with mocked repos | Testing prompt | Accepted |
| Composable search filters | Search implementation | Accepted after import refactor |

---

## Prompts With Greatest Impact

| Rank | Prompt | Why |
|------|--------|-----|
| 1 | Repository structure + folder organization | Foundation for entire project |
| 2 | API contract design | Contract for all backend/frontend work |
| 3 | Service layer + state machine | Business rules centralized and testable |
| 4 | API client + error normalization | Frontend reliability for all features |
| 5 | Integration test package | 54 tests verifying HTTP + DB together |
| 6 | Workflow validation review | Caught frontend/API search mismatch |
| 7 | Domain models (enum fix) | Correct data contract with SQLite |
| 8 | test-strategy.md | Defined testing approach for 200 tests |

---

## How AI Recommendations Were Evaluated

| Criterion | Application |
|-----------|-------------|
| **Tests pass** | Required before accepting any code change |
| **Build succeeds** | Required for frontend changes |
| **Matches design artifacts** | API/schema/UI compared to planning docs |
| **Minimal scope** | Rejected over-engineering (Redux, JWT, E2E now) |
| **Documented gaps** | Open issues recorded, not hidden |
| **Reproducible** | Prompt histories preserve decision context |

Human judgment applied when AI output was syntactically correct but semantically wrong (wrong test assertions, wrong enum storage, wrong CSS imports).

---

## Overall Benefits of Using AI

1. **Speed** — Full-stack app with 200 tests and 25+ docs in a compressed timeline
2. **Consistency** — Layered patterns applied uniformly across backend and frontend
3. **Documentation** — Prompt histories, test results, and debugging notes maintained alongside code
4. **Test coverage** — Parametrized tests, integration fixtures, and component tests generated efficiently
5. **Debugging** — Faster root-cause analysis for import cycles, SQLite quirks, Vitest setup

---

## Overall Limitations of Using AI

1. **Batch write failures** — Corrupted `Card.jsx`, missing CSS files required build verification
2. **Subtle contract drift** — UI `title` param vs API `q` not caught until workflow review
3. **Over-confidence** — Wrong integration test assertion initially accepted; required fixture review
4. **Scope creep temptation** — AI suggested auth, E2E, Redux; human rejected to stay focused
5. **No substitute for manual UX** — User selector, export scope labeling need human product judgment
6. **Context limits** — Long conversations required summarization; prompt history files mitigated this

---

## Conclusion

AI was **essential for velocity and documentation** but **insufficient without automated verification**. The combination of pytest (169), Vitest (31), production build checks, and structured workflow review produced a reliable result. Prompt histories in `ai-prompts/` and process docs in `tool-workflow.md` make the AI-assisted workflow reproducible for future projects.

**Final status:** 200/200 tests passing. Core workflow functional. Minor UX gaps documented for follow-up.
