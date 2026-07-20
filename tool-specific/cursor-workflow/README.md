# Cursor Workflow — Support Ticket Management System

How [Cursor](https://cursor.com) was used to build this project: planning, prompting, development, testing, documentation, and git practices.

**Related docs:** [tool-workflow.md](../../tool-workflow.md), [ai-prompts/](../../ai-prompts/), [reflection.md](../../reflection.md)

---

## Overview

```
┌─────────────┐    ┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   Plan &    │───▶│   Design    │───▶│  Implement   │───▶│    Test     │
│  Scaffold   │    │  (docs)     │    │  (code)      │    │  & Debug    │
└─────────────┘    └─────────────┘    └──────────────┘    └──────┬──────┘
                                                                   │
                    ┌─────────────┐    ┌─────────────┐            │
                    │   Reflect   │◀───│  Document   │◀───────────┘
                    │  & Review   │    │  & PR prep  │
                    └─────────────┘    └─────────────┘
```

Cursor Agent was the primary AI assistant. Each phase produced both **code artifacts** and **prompt history** in `ai-prompts/`.

---

## Planning Workflow

### How it worked

1. **Start with structure** — First prompt defined the full repository layout and documentation files before any code.
2. **Requirements before design** — Raw requirements → `requirements-analysis.md` → `acceptance-criteria.md`.
3. **Design before implementation** — Schema, API, and UI flow documented as markdown artifacts.
4. **One concern per prompt** — Repository structure, requirements, acceptance criteria, and each design doc were separate prompts.

### Cursor usage

- Used Cursor Agent in the project root with full repo context.
- Accepted minor scaffold additions (`.gitignore`, `tests/backend/`, `database/seeds/`) with documented rationale.
- Deferred formal `implementation-plan.md` until final documentation sweep.

### Outputs

| File | Purpose |
|------|---------|
| `requirements-analysis.md` | What to build |
| `acceptance-criteria.md` | How to verify |
| `data-model.md` | Database design |
| `api-contract.md` | API design |
| `ui-flow.md` | UI design |
| `ai-prompts/planning.md` | Prompt audit trail |

---

## Prompt Organization

### Directory structure

```
ai-prompts/
├── planning.md              # Pre-code: requirements, structure
├── design.md                # Schema, API, UI design
├── implementation.md        # Scaffolding, config
├── architecture.md          # Cross-cutting setup decisions
├── backend-development.md   # 10 feature prompts
├── frontend-development.md  # 13 feature prompts
├── testing.md               # 6 testing prompts
├── debugging.md             # 11 debugging prompts
├── documentation.md         # Documentation prompts
└── code-review.md           # 4 review prompts
```

### Prompt format (standardized)

Each entry in `ai-prompts/*.md` follows:

```markdown
## Prompt N
### Objective
### Prompt          ← full user prompt text preserved
### AI Response Summary
### What Was Accepted
### What Was Modified
### Outcome
```

Phase-specific sections added where relevant (e.g., Challenges Encountered, Design Decisions Adopted).

### Prompt writing principles

| Principle | Example |
|-----------|---------|
| **Provide constraints** | "Do not implement page-specific logic" (UI components) |
| **Specify output file** | "Save to acceptance-criteria.md" |
| **List requirements explicitly** | Status transitions table in workflow prompt |
| **Request format** | Exact markdown headings for `test-strategy.md` |
| **Scope boundaries** | "Without changing the overall architecture" (workflow review) |
| **Meta-documentation** | "Based on conversation history, create ai-prompts/testing.md" |

---

## Development Workflow

### Backend

```
Prompt → AI generates code + tests → pytest → fix failures → next prompt
```

| Step | Action |
|------|--------|
| 1 | Feature prompt (e.g., "Implement ticket search functionality") |
| 2 | AI creates/modifies files in `src/backend/app/` |
| 3 | Run `src/backend/.venv/bin/pytest tests/backend/ -v` |
| 4 | Diagnose failures (imports, fixtures, assertions) |
| 5 | Fix or request AI revision |
| 6 | Proceed to next feature |

**Layer order:** models → repositories → services → routes → search → export → exception handling → seed.

### Frontend

```
Prompt → AI generates components → npm run build → npm run dev → next prompt
```

| Step | Action |
|------|--------|
| 1 | Feature prompt (e.g., "Implement the Ticket List page") |
| 2 | AI creates pages, components, services |
| 3 | Run `npm run build` (catches syntax/CSS errors) |
| 4 | Run `npm run dev` with backend for spot check |
| 5 | Proceed to next feature |

**Build order:** scaffold → routing → API client → UI primitives → feature pages → refinement.

### Key Cursor practices

- **Keep context in repo** — Design docs (`api-contract.md`) referenced in prompts so AI aligns with contracts.
- **Incremental prompts** — One feature per prompt, not "build the entire frontend."
- **Verify before proceeding** — Never skip pytest/build after a feature prompt.
- **Branch safety** — Cloud agent rules: work on separate branch, never push to main directly.

---

## Testing Workflow

### When testing happened

1. **Alongside features** — Route and service tests added with each backend prompt (~126 tests before dedicated testing phase).
2. **Dedicated testing phase** — 6 prompts reorganized and expanded coverage.
3. **After debugging** — Fixes verified before moving on.

### Testing prompts sequence

| # | Prompt | Output |
|---|--------|--------|
| 1 | Create `test-strategy.md` | Testing plan |
| 2 | Backend service unit tests | `tests/backend/services/` (44 tests) |
| 3 | API integration tests | `tests/backend/integration/` (54 tests) |
| 4 | Review React frontend + Vitest | 31 frontend tests, `frontend-verification.md` |
| 5 | Workflow validation | Smoke test, known issues |
| 6 | `test-results.md` | Pass/fail audit trail |

### Verification commands

```bash
# Backend (run from project root)
src/backend/.venv/bin/pytest tests/backend/ -v

# Frontend
cd src/frontend && npm run test

# Build gate
cd src/frontend && npm run build
```

### Test failure handling

| Failure type | Resolution |
|--------------|------------|
| Import collision | Rename test file (`test_ticket_service_search.py`) |
| Wrong assertion | Check fixture data before changing app code |
| Vitest setup | Use `@testing-library/jest-dom/vitest` |
| FK not enforced | Add `PRAGMA foreign_keys=ON` to fixtures |

---

## Documentation Workflow

### Continuous documentation

Documentation was not deferred to the end. Each phase produced docs alongside code:

| Phase | Documentation |
|-------|---------------|
| Planning | Requirements, acceptance criteria |
| Design | Data model, API contract, UI flow |
| Implementation | Seed README, inline code comments |
| Testing | Test strategy, results, frontend verification |
| Debugging | Debugging notes (14 issues) |
| Meta | `ai-prompts/*.md` prompt histories |
| Final | README, design notes, implementation plan, PR description |

### Final documentation sweep

Two batch prompts updated all remaining docs:

1. **Implementation docs** — README, tool-workflow, implementation-plan, design-notes, setup-notes
2. **Review docs** — code-review-notes, review-fixes, pr-description
3. **Closing docs** — reflection, final-ai-usage-summary, this file

### Documentation prompt pattern

```
Create or update: <filename>

Organize using the following structure:
# Section 1
## Subsection
...

Base on actual tests/code, not generic examples.
```

Providing exact headings produced consistently formatted output.

---

## Git Commit Strategy

### Practices followed

| Practice | Rationale |
|----------|-----------|
| **Separate branch for agent work** | `cursor/<ticket>-<summary>` per cloud agent rules |
| **Never push to main directly** | Protect release branch |
| **Commit only when requested** | User controls commit timing |
| **No force push to main** | Prevent history loss |
| **Meaningful commit messages** | Focus on "why" not "what" |
| **Don't commit secrets** | `.env` gitignored; `.env.example` only |
| **No empty commits** | Skip if no changes |

### Suggested commit grouping (for manual commits)

```
docs: add planning artifacts (requirements, acceptance criteria, design)
feat(backend): implement domain models and repositories
feat(backend): add ticket CRUD and status workflow APIs
feat(backend): add search, export, and seed data
feat(frontend): scaffold app with routing and API client
feat(frontend): implement ticket pages and components
test: add service unit and API integration test packages
test: add Vitest frontend tests
docs: add test results, debugging notes, and prompt histories
docs: final README, review notes, and reflection
```

### What was not committed

- `database/app.db` (gitignored)
- `.env` files (gitignored)
- `node_modules/`, `.venv/`, `__pycache__/` (gitignored)
- `dist/` build output (gitignored)

---

## Best Practices Followed

### Prompting

1. **Design before code** — Reduced rework; API contract guided all routes.
2. **One feature per prompt** — Reviewable, testable increments.
3. **Explicit constraints** — "Do not implement X" prevents scope creep.
4. **Preserve prompt history** — `ai-prompts/*.md` for auditability.
5. **Structured output requests** — Exact markdown headings for docs.

### Validation

1. **pytest after every backend change** — 169 tests as safety net.
2. **npm run build after UI batches** — Caught `Card.jsx` corruption.
3. **Workflow smoke test** — 8-step journey before sign-off.
4. **Document gaps explicitly** — Known issues in `test-results.md`.
5. **Verify fixture data** — Before changing app code on test failure.

### Code quality

1. **Layered architecture** — Routes thin; business logic in services.
2. **Centralized error handling** — Consistent JSON error contract.
3. **Defense in depth** — Frontend status dropdown + backend 409 enforcement.
4. **Idempotent seed** — Natural keys prevent duplicate data.
5. **No secrets in repo** — Environment variables via `.env.example`.

### Security

1. **No hardcoded credentials**
2. **CORS restricted to dev origins**
3. **500 errors don't leak internals**
4. **Acknowledged auth gap** — Documented, not hidden

---

## Lessons Learned

### What worked well in Cursor

| Practice | Benefit |
|----------|---------|
| Monorepo with docs at root | AI always had design context |
| `ai-prompts/` directory | Accurate meta-documentation and reflection |
| Build/test gates | Caught AI batch write failures early |
| Review-only prompts | Found integration gaps without risky last-minute changes |
| Exact doc templates | Consistent, submission-ready markdown |

### What to improve next time

| Issue | Mitigation |
|-------|------------|
| AI corrupted `Card.jsx` during batch write | Run `npm run build` after every component batch |
| Search `title` vs `q` drift | Add integration test mirroring frontend param mapping |
| Long conversation context loss | Prompt history files compensate; start fresh sessions per phase |
| Duplicate pytest module names | Use descriptive unique test file names from the start |
| `.env` overriding config tests | Always use `_env_file=None` in Settings tests |

### Cursor-specific tips

1. **Reference files in prompts** — "Follow `api-contract.md`" improves alignment.
2. **Ask for conversation history docs** — "Based on our conversation history, create ai-prompts/testing.md" produces accurate audits.
3. **Use review prompts before submission** — Workflow validation caught issues tests missed.
4. **Reject scope creep politely** — "Without changing the overall architecture" keeps reviews focused.
5. **Keep terminal commands in docs** — AI-generated README commands were verified by running them.

---

## Quick Reference

### Start development

```bash
# Backend
cd src/backend && python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend (separate terminal)
cd src/frontend && npm install && npm run dev

# Seed (first run, from project root)
python database/seeds/seed.py
```

### Verify before submission

```bash
src/backend/.venv/bin/pytest tests/backend/ -v    # expect 169 passed
cd src/frontend && npm run test                    # expect 31 passed
cd src/frontend && npm run build                   # expect success
```

### Key documentation

| Need | File |
|------|------|
| How to run the app | [README.md](../../README.md) |
| AI process overview | [tool-workflow.md](../../tool-workflow.md) |
| Prompt histories | [ai-prompts/](../../ai-prompts/) |
| Test results | [test-results.md](../../test-results.md) |
| Known issues | [test-results.md#known-issues](../../test-results.md) |
| Self-reflection | [reflection.md](../../reflection.md) |
| PR description | [pr-description.md](../../pr-description.md) |
