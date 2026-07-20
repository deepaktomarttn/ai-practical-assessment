# Tool Workflow

How AI-assisted development was used to build the Support Ticket Management System, and how AI output was reviewed before acceptance.

---

## Overview

Development followed a **plan → design → implement → test → document** cycle. Cursor (AI agent) was the primary assistant for code generation, documentation, and test authoring. Human review happened at each phase before moving forward.

Prompt history is preserved in [ai-prompts/](ai-prompts/) by phase.

| Phase | Prompt history file | Key outputs |
|-------|---------------------|-------------|
| Planning | [ai-prompts/planning.md](ai-prompts/planning.md) | Repository layout, requirements, acceptance criteria |
| Design | [ai-prompts/design.md](ai-prompts/design.md) | `data-model.md`, `api-contract.md`, `ui-flow.md` |
| Architecture & scaffolding | [ai-prompts/architecture.md](ai-prompts/architecture.md), [ai-prompts/implementation.md](ai-prompts/implementation.md) | Backend/frontend skeleton, config |
| Backend development | [ai-prompts/backend-development.md](ai-prompts/backend-development.md) | Models, repos, services, API routes |
| Frontend development | [ai-prompts/frontend-development.md](ai-prompts/frontend-development.md) | Pages, components, API integration |
| Testing | [ai-prompts/testing.md](ai-prompts/testing.md) | Test suites, `test-strategy.md`, `test-results.md` |
| Debugging | [ai-prompts/debugging.md](ai-prompts/debugging.md) | `debugging-notes.md`, bug fixes |

---

## Planning

**AI role:** Structured raw requirements into `requirements-analysis.md` and `acceptance-criteria.md`. Reviewed proposed repository layout and recommended minor additions (`.gitignore`, `tests/backend/`, `database/seeds/`).

**Validation before acceptance:**

- Requirements mapped to testable acceptance criteria per feature.
- Repository structure kept close to the original proposal with documented rationale for each addition.
- Open questions (user context, search scope, CSV columns) recorded explicitly rather than assumed.

**Artifacts:** `requirements-analysis.md`, `acceptance-criteria.md`, `README.md` scaffold.

---

## Design

**AI role:** Produced `data-model.md` (3-table schema, enums, FK behaviors), `api-contract.md` (9 REST endpoints, error contract, `X-User-Id`), and `ui-flow.md` (3 core pages, 24 components, user flows).

**Validation before acceptance:**

- Schema checked against functional requirements (ticket lifecycle, comments, seeded users).
- API field names aligned to camelCase JSON with snake_case ORM mapping.
- UI flows cross-referenced against API endpoints to ensure every feature had a backend counterpart.
- Design decisions with trade-offs documented (no auth, header-based user context, combined detail page).

**Artifacts:** `data-model.md`, `api-contract.md`, `ui-flow.md`.

---

## Backend Development

**AI role:** Implemented the full backend in layered increments — models → repositories → services → routes → search → export → exception handling → seed data. Tests were added alongside each feature.

**Validation before acceptance:**

- `pytest` run after each major feature prompt; failures diagnosed and fixed before proceeding.
- Enum storage verified against actual SQLite row values (not just Python display).
- Status machine rules tested with parametrized unit tests matching business requirements.
- API responses compared against `api-contract.md` field names and HTTP status codes.
- Route ordering verified for `/tickets/export` vs `/{ticket_id}`.

**Typical review loop:**

1. AI generates code and tests.
2. Run `pytest tests/backend/ -v`.
3. Inspect failures (import errors, wrong assertions, FK pragma).
4. Accept fix or request revision.
5. Proceed to next feature prompt.

**Artifacts:** `src/backend/app/`, `tests/backend/`, 169 passing backend tests.

---

## Frontend Development

**AI role:** Scaffolded Vite + React Router app, built reusable UI components, configured Axios with error normalization, and implemented all feature pages (list, create, detail, edit, status, comments, filters, export).

**Validation before acceptance:**

- `npm run build` after UI component batch to catch syntax errors and missing CSS early.
- `npm run dev` with backend running for manual spot checks.
- Frontend status transition table compared against `status_machine.py`.
- Error handling tested for blob responses on CSV export (`parseApiError`).
- Component behavior verified with Vitest + React Testing Library.

**Typical review loop:**

1. AI generates components and services.
2. Run `npm run build` (catches import/CSS issues).
3. Run `npm run dev` and exercise the feature in browser.
4. Add or fix component tests.
5. Proceed to next page/feature.

**Artifacts:** `src/frontend/src/`, 31 passing frontend tests, `frontend-verification.md`.

---

## Testing

**AI role:** Authored `test-strategy.md`, reorganized backend tests into `services/` and `integration/` packages, added Vitest frontend tests, ran workflow smoke test, and produced `test-results.md`.

**Validation before acceptance:**

- All 200 automated tests must pass before documenting results.
- Integration tests verify HTTP status, response shape, and database persistence together.
- Service tests use mocked repositories to isolate business logic.
- Workflow review traced each user journey step through frontend and backend code.
- Known gaps documented explicitly (search `title` vs `q`, no E2E) rather than hidden.

**Commands used for validation:**

```bash
src/backend/.venv/bin/pytest tests/backend/ -v    # 169 passed
cd src/frontend && npm run test                    # 31 passed
cd src/frontend && npm run build                   # pass
```

**Artifacts:** `test-strategy.md`, `test-results.md`, `frontend-verification.md`.

---

## Documentation

**AI role:** Maintained project documentation alongside implementation — debugging notes, prompt histories, test results, and final README/design/implementation docs.

**Validation before acceptance:**

- Documentation references actual file paths, commands, and test counts from the codebase.
- Known limitations match `test-results.md` and `debugging-notes.md`.
- Prompt history files use actual user prompts from conversation transcripts.
- Setup instructions verified by following them from a clean state.

**Artifacts:** All root-level `.md` files, `ai-prompts/*.md`, `database/setup-notes.md`.

---

## How AI Suggestions Were Reviewed

| Review method | When applied |
|---------------|--------------|
| **Automated tests** | Every backend and frontend change |
| **Production build** | After frontend component batches |
| **Contract comparison** | API responses vs `api-contract.md` |
| **Acceptance criteria** | Feature completion checklists |
| **Manual browser check** | Page flows documented in `frontend-verification.md` |
| **Workflow smoke test** | End-to-end API journey via `TestClient` |
| **Code review** | Architecture alignment with layered design |

AI suggestions were **not merged blindly**. When tests failed, the failure was diagnosed first (fixture data, import paths, Vitest setup) before accepting either a code fix or a test correction. When AI proposed architecture changes, they were evaluated against the existing layered pattern and rejected if they introduced unnecessary complexity.

---

## What Was Not AI-Automated

- Git branching and commit decisions (manual).
- Environment-specific configuration values (`.env` files, not committed).
- Final candidate personal information in `candidate-info.md`.
- Screenshot capture (placeholders only in README).
- Production deployment (out of scope).
