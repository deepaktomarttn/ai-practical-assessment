"""Run database seed from the project root.

Usage:
    python database/seeds/seed.py
"""

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2] / "src" / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.db.seed import run_seed

if __name__ == "__main__":
    run_seed()
    print("Database seeded successfully.")
