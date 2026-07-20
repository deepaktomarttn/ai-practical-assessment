# Database Setup Notes

How to initialize, seed, and reset the SQLite database for the Support Ticket Management System.

---

## Database Location

| Setting | Default value |
|---------|---------------|
| **File path** | `database/app.db` (relative to project root) |
| **Connection string** | `sqlite:///database/app.db` |
| **Configured in** | `src/backend/.env` → `DATABASE_URL` |

Relative paths in `DATABASE_URL` are resolved from the **project root**, not from `src/backend/`. The `Settings.ensure_database_directory()` method creates the `database/` directory if it does not exist.

The database file is listed in `.gitignore` and is **not committed** to version control.

---

## Schema Creation

### Automatic (recommended)

Tables are created automatically when the FastAPI application starts:

```bash
cd src/backend
source .venv/bin/activate
uvicorn app.main:app --reload
```

On startup, the lifespan handler calls `init_db()`, which:

1. Imports all ORM models (`app.models`)
2. Ensures the `database/` directory exists
3. Runs `Base.metadata.create_all(bind=engine)`

### Manual (programmatic)

```python
from app.db.init import init_db

init_db()
```

### Tables created

| Table | Description |
|-------|-------------|
| `users` | Seeded application users |
| `tickets` | Support tickets |
| `comments` | Ticket comments |

Schema details: [data-model.md](../data-model.md).

---

## Migrations

**Alembic is not used** in this project. Schema changes are applied by:

1. Updating ORM models in `src/backend/app/models/`
2. Deleting `database/app.db` (see [Resetting the database](#resetting-the-database))
3. Restarting the app or running the seed script to recreate tables

A `database/migrations/` directory was reserved in the repository layout but contains no migration scripts. For production deployments, Alembic would be the recommended next step.

---

## Seed Data

### What gets seeded

| File | Records | Natural key |
|------|---------|-------------|
| `database/seeds/users.json` | 3 users (Alice, Bob, Carol) | `email` |
| `database/seeds/tickets.json` | 6 sample tickets | `title` + `createdByEmail` |
| `database/seeds/comments.json` | 6 sample comments | ticket + `authorEmail` + `message` |

### Run the seed script

From the **project root**:

```bash
python database/seeds/seed.py
```

Or with the backend virtual environment:

```bash
src/backend/.venv/bin/python database/seeds/seed.py
```

### What the script does

1. Adds `src/backend` to `sys.path`
2. Calls `run_seed()` from `app.db.seed`
3. Runs `init_db()` if tables do not exist
4. Inserts missing users, tickets, and comments
5. Prints a summary of created vs skipped records

Example output (first run):

```text
Database seeded successfully.
Users: 3 created, 0 skipped
Tickets: 6 created, 0 skipped
Comments: 6 created, 0 skipped
```

Example output (subsequent runs — idempotent):

```text
Database seeded successfully.
Users: 0 created, 3 skipped
Tickets: 0 created, 6 skipped
Comments: 0 created, 6 skipped
```

### Sample users

| ID | Name | Email | Role |
|----|------|-------|------|
| 1 | Alice Agent | alice@example.com | agent |
| 2 | Bob Admin | bob@example.com | admin |
| 3 | Carol Agent | carol@example.com | agent |

Use these IDs in the `X-User-Id` request header when testing create, comment, and export endpoints. The frontend defaults to user ID `1`.

### Programmatic usage

```python
from app.db.seed import run_seed

result = run_seed()
print(result.users.created, result.tickets.created, result.comments.created)
```

### Customizing seed data

1. Edit JSON files in `database/seeds/`.
2. For tickets, keep `seedKey` values unique; reference user emails in `createdByEmail` / `assignedToEmail`.
3. For comments, reference tickets with `ticketSeedKey` and users with `authorEmail`.
4. Rerun `python database/seeds/seed.py`.

See also [database/seeds/README.md](seeds/README.md).

---

## Resetting the Database

To start fresh with an empty database and re-seed:

```bash
# From project root
rm -f database/app.db
python database/seeds/seed.py
```

Or restart the backend (which recreates tables via `init_db()`) then seed:

```bash
rm -f database/app.db
cd src/backend
source .venv/bin/activate
uvicorn app.main:app --reload
# In another terminal, from project root:
python database/seeds/seed.py
```

**Warning:** Deleting `database/app.db` removes all data. There is no backup or rollback mechanism without migrations.

---

## SQLite Configuration

### Foreign keys

SQLite disables foreign key enforcement by default. The application enables it on every connection:

```python
# app/db/database.py — connect event listener
PRAGMA foreign_keys=ON
```

Tests use the same pragma in fixtures (`tests/conftest.py`, integration `conftest.py`).

### Enum storage

Enums are stored as `TEXT` values (e.g. `Open`, `High`, `agent`) via the `enum_column()` helper in `app/models/types.py`. Do not expect PostgreSQL-style native enum types.

### Connection settings

| Setting | Value |
|---------|-------|
| Engine | SQLAlchemy `create_engine` |
| Pool | Default for file-based SQLite |
| Echo SQL | `DATABASE_ECHO=false` (set `true` in `.env` for query logging) |

---

## Environment Variables

Copy `src/backend/.env.example` to `src/backend/.env`:

```env
DATABASE_URL=sqlite:///database/app.db
DATABASE_ECHO=false
```

To use a different database file:

```env
DATABASE_URL=sqlite:///database/test.db
```

Absolute paths are also supported:

```env
DATABASE_URL=sqlite:////absolute/path/to/my.db
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `database/app.db` not created | Ensure `database/` directory is writable; check `DATABASE_URL` in `.env` |
| Foreign key errors on insert | Run seed in order (users → tickets → comments); verify `PRAGMA foreign_keys=ON` |
| Duplicate seed rows | Should not happen — seed is idempotent by natural keys. Delete `app.db` and re-seed if corrupted |
| Wrong enum values in DB | Verify models use `enum_column()`, not raw `SAEnum` (see `debugging-notes.md` Issue 1) |
| Tests use different DB | Tests use in-memory SQLite (`sqlite://`) with dependency overrides, not `database/app.db` |

---

## Related Documentation

| Document | Purpose |
|----------|---------|
| [data-model.md](../data-model.md) | Full schema, enums, indexes |
| [database/seeds/README.md](seeds/README.md) | Seed file format and usage |
| [README.md](../README.md) | Installation and quick start |
| [debugging-notes.md](../debugging-notes.md) | Database-related issues (enum storage, FK pragma) |
