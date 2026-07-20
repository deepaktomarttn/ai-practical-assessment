# Support Ticket Management System

A full-stack application for managing support tickets.

## Tech Stack

| Layer    | Technologies                          |
|----------|---------------------------------------|
| Frontend | React (Vite), React Router, Axios     |
| Backend  | FastAPI, SQLAlchemy, SQLite           |
| Testing  | pytest                                |

## Repository Layout

```
├── src/
│   ├── frontend/     # React (Vite) application
│   └── backend/      # FastAPI application
├── tests/            # pytest test suites
├── database/         # Schema, migrations, and seed data
├── ai-prompts/       # AI prompt templates used during development
└── tool-specific/    # Tool-specific configs and workflows
```

## Getting Started

> Setup instructions will be added during implementation.

## Documentation

Planning and process documents live at the repository root. See each file for its specific purpose.

## Database seeding

Seed the local SQLite database with sample users, tickets, and comments:

```bash
python database/seeds/seed.py
```

See [database/seeds/README.md](database/seeds/README.md) for details. The seed process is idempotent and safe to run multiple times.
