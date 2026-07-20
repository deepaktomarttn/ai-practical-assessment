"""Seed the development database from JSON files in this directory.

Usage (from the project root):

    python database/seeds/seed.py

Or using the backend virtual environment:

    src/backend/.venv/bin/python database/seeds/seed.py

The script is safe to run multiple times. Existing users (by email), tickets
(title + creator), and comments (ticket + author + message) are skipped.
"""

from __future__ import annotations

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2] / "src" / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.db.seed import run_seed


def main() -> int:
    result = run_seed()

    print("Database seeded successfully.")
    print(
        "Users: "
        f"{result.users.created} created, {result.users.skipped} skipped"
    )
    print(
        "Tickets: "
        f"{result.tickets.created} created, {result.tickets.skipped} skipped"
    )
    print(
        "Comments: "
        f"{result.comments.created} created, {result.comments.skipped} skipped"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
