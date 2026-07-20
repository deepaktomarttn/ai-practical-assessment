from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User, UserRole

SEED_USERS: list[dict[str, str]] = [
    {"name": "Alice Agent", "email": "alice@example.com", "role": UserRole.AGENT},
    {"name": "Bob Admin", "email": "bob@example.com", "role": UserRole.ADMIN},
    {"name": "Carol Agent", "email": "carol@example.com", "role": UserRole.AGENT},
]


def seed_users(db: Session) -> None:
    """Insert seeded users if the users table is empty."""
    if db.scalars(select(User)).first() is not None:
        return

    for user_data in SEED_USERS:
        db.add(User(**user_data))

    db.commit()


def run_seed() -> None:
    """Initialize the database and seed reference data."""
    from app.db.session import SessionLocal, init_db

    init_db()
    db = SessionLocal()
    try:
        seed_users(db)
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
    print("Database seeded successfully.")
