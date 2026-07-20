"""Reusable database seeding for local development and testing.

Idempotent: users match by email, tickets by title + creator email, comments by
ticket + author + message. Safe to run multiple times via ``database/seeds/seed.py``.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.paths import PROJECT_ROOT
from app.db.init import init_db
from app.db.session import SessionLocal
from app.models import Comment, Ticket, User
from app.models.enums import TicketPriority, TicketStatus, UserRole

DEFAULT_SEEDS_DIR = PROJECT_ROOT / "database" / "seeds"


@dataclass
class SeedCounts:
    """Track records created or skipped during seeding."""

    created: int = 0
    skipped: int = 0

    def add_created(self, count: int = 1) -> None:
        self.created += count

    def add_skipped(self, count: int = 1) -> None:
        self.skipped += count


@dataclass
class SeedResult:
    """Summary returned after running the seed process."""

    users: SeedCounts = field(default_factory=SeedCounts)
    tickets: SeedCounts = field(default_factory=SeedCounts)
    comments: SeedCounts = field(default_factory=SeedCounts)


def load_seed_file(path: Path) -> list[dict]:
    """Load a JSON seed file from disk."""
    with path.open(encoding="utf-8") as seed_file:
        data = json.load(seed_file)
    if not isinstance(data, list):
        raise ValueError(f"Seed file must contain a JSON array: {path}")
    return data


def seed_users(session: Session, users_data: list[dict]) -> tuple[dict[str, User], SeedCounts]:
    """Insert seeded users by email when they do not already exist."""
    users_by_email: dict[str, User] = {}
    counts = SeedCounts()

    for entry in users_data:
        email = entry["email"]
        existing = session.scalar(select(User).where(User.email == email))
        if existing is not None:
            users_by_email[email] = existing
            counts.add_skipped()
            continue

        user = User(
            name=entry["name"],
            email=email,
            role=UserRole(entry["role"]),
        )
        session.add(user)
        session.flush()
        users_by_email[email] = user
        counts.add_created()

    session.commit()
    return users_by_email, counts


def seed_tickets(
    session: Session,
    tickets_data: list[dict],
    users_by_email: dict[str, User],
) -> tuple[dict[str, Ticket], SeedCounts]:
    """Insert seeded tickets using stable seed keys for idempotent lookups."""
    tickets_by_key: dict[str, Ticket] = {}
    counts = SeedCounts()

    for entry in tickets_data:
        seed_key = entry["seedKey"]
        creator = users_by_email[entry["createdByEmail"]]
        existing = session.scalar(
            select(Ticket).where(
                Ticket.title == entry["title"],
                Ticket.created_by_id == creator.id,
            )
        )
        if existing is not None:
            tickets_by_key[seed_key] = existing
            counts.add_skipped()
            continue

        assignee = None
        assignee_email = entry.get("assignedToEmail")
        if assignee_email:
            assignee = users_by_email[assignee_email]

        ticket = Ticket(
            title=entry["title"],
            description=entry["description"],
            priority=TicketPriority(entry["priority"]),
            status=TicketStatus(entry["status"]),
            created_by_id=creator.id,
            assigned_to_id=assignee.id if assignee else None,
        )
        session.add(ticket)
        session.flush()
        tickets_by_key[seed_key] = ticket
        counts.add_created()

    session.commit()
    return tickets_by_key, counts


def seed_comments(
    session: Session,
    comments_data: list[dict],
    tickets_by_key: dict[str, Ticket],
    users_by_email: dict[str, User],
) -> SeedCounts:
    """Insert seeded comments when the same ticket/author/message does not exist."""
    counts = SeedCounts()

    for entry in comments_data:
        ticket = tickets_by_key[entry["ticketSeedKey"]]
        author = users_by_email[entry["authorEmail"]]
        message = entry["message"]

        existing = session.scalar(
            select(Comment).where(
                Comment.ticket_id == ticket.id,
                Comment.created_by_id == author.id,
                Comment.message == message,
            )
        )
        if existing is not None:
            counts.add_skipped()
            continue

        session.add(
            Comment(
                ticket_id=ticket.id,
                message=message,
                created_by_id=author.id,
            )
        )
        counts.add_created()

    session.commit()
    return counts


def run_seed(seeds_dir: Path | None = None, *, initialize: bool = True) -> SeedResult:
    """
    Seed users, tickets, and comments from JSON files.

    The operation is idempotent: existing records matched by natural keys are
    left unchanged and only missing records are inserted.
    """
    seeds_path = seeds_dir or DEFAULT_SEEDS_DIR
    if initialize:
        init_db()

    users_data = load_seed_file(seeds_path / "users.json")
    tickets_data = load_seed_file(seeds_path / "tickets.json")
    comments_data = load_seed_file(seeds_path / "comments.json")

    session = SessionLocal()
    try:
        users_by_email, user_counts = seed_users(session, users_data)
        tickets_by_key, ticket_counts = seed_tickets(session, tickets_data, users_by_email)
        comment_counts = seed_comments(session, comments_data, tickets_by_key, users_by_email)

        return SeedResult(
            users=user_counts,
            tickets=ticket_counts,
            comments=comment_counts,
        )
    finally:
        session.close()
