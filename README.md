# Support Ticket Management System

A production-style **support desk** for internal teams—plus an **AI assistant** that answers policy questions from documentation, reads live tickets safely, and helps create or update work only after explicit confirmation.

Built for the **C2 AI Engineering Assessment**: full ticket product, RAG, MCP tools, conversation memory, and agent routing in one runnable monorepo.

### AI assistant in the UI

**Live tickets + policy (RAG)** — status from tools, SLA from the knowledge base, and a clear refusal when asked for another customer’s data:

![Assistant showing live ticket status, SLA policy from RAG, and authorization refusal](./artifacts/screenshots/assistant-rag-and-live-tickets.png)

**Guided ticket creation** — collects title, description, and priority, then creates the ticket only after explicit confirmation:

![Assistant create-ticket flow ending in Created ticket #1003](./artifacts/screenshots/assistant-create-ticket-confirmation.png)

Open the same experience at **http://127.0.0.1:5173/assistant** after [quick start](#quick-start) (demo user **Alice Agent**, `X-User-Id: 1`).

---

## Explain it in 30 seconds

1. **Users manage tickets** in a React app (dashboard, search, status workflow, comments, CSV export).
2. **They open the Assistant** (`/assistant`) and ask in plain English.
3. The backend **decides what to do**: pull answers from the **knowledge base (RAG)**, call **ticket tools (MCP)** for live data, or ask for **missing details / yes-no confirmation**.
4. **Memory** keeps chat history in SQLite (separate from FAQs and ticket rows). **Authorization** is enforced in application code—not only in the LLM prompt.

Demo user: set `X-User-Id: 1` (Alice, support agent) in the UI or in Swagger.

## What you can try in the UI

| You ask… | What should happen |
|----------|---------------------|
| *What is your ticket resolution or SLA policy?* | Answer cites retrieved policy text (RAG). |
| *What is the status of ticket #6?* | Live lookup via tools (not the vector DB). |
| *Create a ticket for a login issue.* | Collects details → summary → **yes** to create. |
| *I contacted you yesterday about my refund—any update?* | Uses chat memory + fresh ticket status. |

Full **12-scenario** checklist (assessment PDF): [docs/c2-ai-assistant.md#demo-scenario-checklist-assessment-pdf](./docs/c2-ai-assistant.md)

---

## Product features (tickets + UI)

| Area | Highlights |
|------|------------|
| **Tickets** | CRUD, enforced status machine, comments, assignees |
| **Discovery** | Search, filters, date range, dashboard stats & charts |
| **Export** | CSV of tickets the current user created |
| **Assistant** | Sidebar threads, Material UI chat, tool/source transparency |
| **Extras** | Voice-assisted ticket form fields (browser speech API) |

---

## Tech stack

| Layer | Choices |
|-------|---------|
| Backend | Python 3.13, FastAPI, SQLAlchemy, Alembic, SQLite, **UV** |
| Frontend | React 19, TypeScript, Vite, MUI, TanStack Query |
| AI | Gemini (optional), Chroma + lexical fallback, **MCP** Python SDK |
| Quality | Ruff, Black, MyPy, Pytest · ESLint, Prettier, Vitest · **GitHub Actions** |

**~168 automated tests** (backend + frontend). CI runs the same checks locally.

---

## Quick start

**Prerequisites:** Python 3.13+, [UV](https://docs.astral.sh/uv/), Node 20+ (22 in CI), npm.

```bash
git clone <repo-url>
cd ai-practical-assessment
./scripts/run_dev.sh    # after one-time setup below
```

### One-time setup

**Backend**

```bash
cd backend
uv sync --group dev
cp .env.example .env              # optional: GEMINI_API_KEY for live demos
uv run alembic upgrade head
uv run python ../scripts/seed_db.py
uv run python scripts/ingest_rag.py
```

**Frontend**

```bash
cd frontend
npm install
cp .env.example .env
```

`frontend/.env` must include:

```env
VITE_API_URL=http://127.0.0.1:8000/api/v1
VITE_DEFAULT_USER_ID=1
```

### URLs (two servers)

| URL | Role |
|-----|------|
| http://127.0.0.1:5173 | Ticket app |
| http://127.0.0.1:5173/assistant | AI assistant |
| http://127.0.0.1:8000/docs | REST API + **Try it out** (header `X-User-Id: 1`) |
| http://127.0.0.1:8000/health | Health check |

Reseed ~1000 synthetic tickets: `uv run python ../scripts/seed_db.py --force` (from `backend/`).

**Not in git:** `backend/.env`, `frontend/.env`, `backend/data/*.db`, `backend/data/chroma/`, API keys.

---

## Configuration (assistant)

| Variable | Purpose |
|----------|---------|
| `GEMINI_API_KEY` | Live LLM + embeddings (or use mock/hash offline) |
| `ASSISTANT_LLM_MODE` | `auto` \| `mock` \| `gemini` |
| `ASSISTANT_RAG_BACKEND` | `chroma` \| `lexical` |
| `ASSISTANT_USE_MCP` | Ticket operations via MCP (`true` for assessment demos) |

Full list: [backend/.env.example](./backend/.env.example)

---

## Verify quality (same as CI)

```bash
cd backend && uv run ruff check app tests && uv run black --check app tests \
  && uv run mypy app && uv run pytest

cd frontend && npm ci && npm run lint && npm test && npm run format:check && npm run build
```

Assistant-focused tests:

```bash
cd backend && uv run pytest tests/integration/test_assistant_*.py \
  tests/unit/test_rag_retriever.py tests/unit/test_ticket_access.py
```

---

## Repository layout

```text
backend/     FastAPI, assistant, MCP, migrations
frontend/    React SPA + assistant UI
data/        Synthetic RAG knowledge pack (Markdown)
docs/        API contract, C2 runbook, architecture
scripts/     seed_db.py, run_dev.sh, bootstrap.sh
artifacts/   Prompt-history placeholders (exports gitignored)
```

---

## Documentation map

| For… | Read |
|------|------|
| Running demos & C2 scenarios | [docs/c2-ai-assistant.md](./docs/c2-ai-assistant.md) |
| REST API details | [docs/api-contract.md](./docs/api-contract.md) |
| Acceptance criteria | [docs/acceptance-criteria.md](./docs/acceptance-criteria.md) |
| Push / submission notes | [docs/submission-and-github.md](./docs/submission-and-github.md) |
| Design reflection | [docs/reflection.md](./docs/reflection.md) |

---

## Scope & limitations

- **Identity:** `X-User-Id` header (no login screen)—documented for assessment use. See [docs/security.md](./docs/security.md).
- **Database:** SQLite locally; live ticket data never embedded into RAG.
- **CI vs demo:** Tests use mock LLM and lexical RAG for speed; demos benefit from Gemini + Chroma + MCP.

---

## Development

1. Branch from `main` · 2. `uv run pre-commit install` in `backend/` · 3. [.cursor/rules/](./.cursor/rules/) · 4. [docs/git-workflow.md](./docs/git-workflow.md)