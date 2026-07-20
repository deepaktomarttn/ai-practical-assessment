# Database Seed Data

Sample data for local development and manual testing of the Support Ticket Management System.

## Contents

| File | Description |
|------|-------------|
| `users.json` | Seeded application users (`agent` and `admin` roles) |
| `tickets.json` | Sample tickets across multiple statuses and priorities |
| `comments.json` | Sample comments linked to tickets via `ticketSeedKey` |

Seed records use stable natural keys so the process can be rerun safely:

- **Users** — matched by `email`
- **Tickets** — matched by `title` + `createdByEmail`
- **Comments** — matched by ticket + `authorEmail` + `message`

## Prerequisites

1. Create and activate the backend virtual environment:

   ```bash
   cd src/backend
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Optional: configure the database location in `src/backend/.env` (defaults to `database/app.db`).

## Run the seed script

From the **project root**:

```bash
python database/seeds/seed.py
```

Or with the backend virtual environment explicitly:

```bash
src/backend/.venv/bin/python database/seeds/seed.py
```

The script will:

1. Create database tables if they do not exist (`init_db()`)
2. Insert any missing users, tickets, and comments
3. Print a summary of created vs skipped records

## Idempotent behavior

Running the seed script multiple times does **not** create duplicate rows. Existing records are detected by the natural keys listed above and skipped.

Example second run:

```text
Database seeded successfully.
Users: 0 created, 3 skipped
Tickets: 0 created, 6 skipped
Comments: 0 created, 6 skipped
```

## Sample users

| Name | Email | Role |
|------|-------|------|
| Alice Agent | alice@example.com | agent |
| Bob Admin | bob@example.com | admin |
| Carol Agent | carol@example.com | agent |

Use these user IDs in the `X-User-Id` request header when testing create, comment, and export endpoints.

## Programmatic usage

The seed logic is reusable from Python code or tests:

```python
from app.db.seed import run_seed

result = run_seed()
print(result.users.created, result.tickets.created, result.comments.created)
```

## Custom seed data

1. Edit the JSON files in this directory.
2. For tickets, keep `seedKey` values unique and reference user emails in `createdByEmail` / `assignedToEmail`.
3. For comments, reference tickets with `ticketSeedKey` and users with `authorEmail`.
4. Rerun `python database/seeds/seed.py`.
