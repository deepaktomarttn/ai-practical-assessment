# Data Model — Support Ticket Management System

Relational schema for SQLite with SQLAlchemy ORM. Three tables, third normal form (3NF), with referential integrity enforced via foreign keys.

---

## Entity Relationship Diagram

```mermaid
erDiagram
    users ||--o{ tickets : "creates (created_by_id)"
    users ||--o{ tickets : "assigned to (assigned_to_id)"
    users ||--o{ comments : "writes (created_by_id)"
    tickets ||--o{ comments : "has (ticket_id)"

    users {
        integer id PK
        text name
        text email UK
        text role
    }

    tickets {
        integer id PK
        text title
        text description
        text priority
        text status
        integer assigned_to_id FK
        integer created_by_id FK
        datetime created_at
        datetime updated_at
    }

    comments {
        integer id PK
        integer ticket_id FK
        text message
        integer created_by_id FK
        datetime created_at
    }
```

---

## Enumerations

SQLite has no native `ENUM` type. Values are stored as `TEXT` and constrained with `CHECK` constraints (and mirrored in SQLAlchemy `Enum` with `native_enum=False`).

### `ticket_priority`

| Value    | Description        |
|----------|--------------------|
| `Low`    | Low urgency        |
| `Medium` | Normal urgency     |
| `High`   | High urgency       |
| `Critical` | Highest urgency  |

### `ticket_status`

| Value         | Terminal? | Description              |
|---------------|-----------|--------------------------|
| `Open`        | No        | Newly created ticket     |
| `In Progress` | No        | Actively being worked on |
| `Resolved`    | No        | Fix applied, pending close |
| `Closed`      | **Yes**   | Completed and archived   |
| `Cancelled`   | **Yes**   | Discarded without resolution |

### `user_role`

| Value   | Description (suggested)     |
|---------|-----------------------------|
| `agent` | Standard support user       |
| `admin` | Administrative user         |

> Role values are seeded and not enforced by permissions in core scope. The `CHECK` constraint prevents typos; authorization logic is a stretch goal.

---

## Table: `users`

Seeded reference data. No user-management UI in core scope.

| Column | SQL Type   | Nullable | Default | Notes |
|--------|------------|----------|---------|-------|
| `id`   | `INTEGER`  | NO       | —       | Primary key, auto-increment |
| `name` | `TEXT`     | NO       | —       | Display name |
| `email`| `TEXT`     | NO       | —       | Unique contact identifier |
| `role` | `TEXT`     | NO       | —       | One of `user_role` values |

### Keys & Constraints

| Type | Definition |
|------|------------|
| **Primary key** | `id` |
| **Unique** | `email` |
| **Check** | `role IN ('agent', 'admin')` |
| **Check** | `length(trim(name)) > 0` |
| **Check** | `length(trim(email)) > 0` |

### Indexes

| Index | Columns | Rationale |
|-------|---------|-----------|
| `uq_users_email` | `email` (UNIQUE) | Fast lookup; prevents duplicate users |

### SQLAlchemy Mapping Notes

```python
class User(Base):
    __tablename__ = "users"

    id    = mapped_column(Integer, primary_key=True)
    name  = mapped_column(String, nullable=False)
    email = mapped_column(String, nullable=False, unique=True)
    role  = mapped_column(Enum(UserRole, native_enum=False), nullable=False)

    created_tickets  = relationship("Ticket", back_populates="creator", foreign_keys="Ticket.created_by_id")
    assigned_tickets = relationship("Ticket", back_populates="assignee", foreign_keys="Ticket.assigned_to_id")
    comments         = relationship("Comment", back_populates="author")
```

---

## Table: `tickets`

Central entity. Holds lifecycle state, assignment, and audit timestamps.

| Column           | SQL Type   | Nullable | Default            | Notes |
|------------------|------------|----------|--------------------|-------|
| `id`             | `INTEGER`  | NO       | —                  | Primary key, auto-increment |
| `title`          | `TEXT`     | NO       | —                  | Short summary |
| `description`    | `TEXT`     | NO       | —                  | Full problem description |
| `priority`       | `TEXT`     | NO       | —                  | One of `ticket_priority` values |
| `status`         | `TEXT`     | NO       | `'Open'`           | One of `ticket_status` values |
| `assigned_to_id` | `INTEGER`  | YES      | `NULL`             | FK → `users.id`; nullable (unassigned) |
| `created_by_id`  | `INTEGER`  | NO       | —                  | FK → `users.id` |
| `created_at`     | `DATETIME` | NO       | `CURRENT_TIMESTAMP`| Set on insert |
| `updated_at`     | `DATETIME` | NO       | `CURRENT_TIMESTAMP`| Updated on every modification |

### Keys & Constraints

| Type | Definition |
|------|------------|
| **Primary key** | `id` |
| **Foreign key** | `assigned_to_id` → `users(id)` ON DELETE **SET NULL** ON UPDATE **CASCADE** |
| **Foreign key** | `created_by_id` → `users(id)` ON DELETE **RESTRICT** ON UPDATE **CASCADE** |
| **Check** | `priority IN ('Low', 'Medium', 'High', 'Critical')` |
| **Check** | `status IN ('Open', 'In Progress', 'Resolved', 'Closed', 'Cancelled')` |
| **Check** | `length(trim(title)) > 0` |
| **Check** | `length(trim(description)) > 0` |

### Indexes

| Index | Columns | Rationale |
|-------|---------|-----------|
| `ix_tickets_created_by_id` | `created_by_id` | CSV export filters by creator |
| `ix_tickets_assigned_to_id` | `assigned_to_id` | Filter/list by assignee |
| `ix_tickets_status` | `status` | Filter by lifecycle state |
| `ix_tickets_priority` | `priority` | Filter by priority |
| `ix_tickets_created_at` | `created_at` | Sort list by newest/oldest |

> A composite index on `(status, priority)` is optional if combined filters are common. Start with single-column indexes and add composites only if query profiling shows benefit.

### SQLAlchemy Mapping Notes

```python
class Ticket(Base):
    __tablename__ = "tickets"

    id             = mapped_column(Integer, primary_key=True)
    title          = mapped_column(String, nullable=False)
    description    = mapped_column(Text, nullable=False)
    priority       = mapped_column(Enum(TicketPriority, native_enum=False), nullable=False)
    status         = mapped_column(Enum(TicketStatus, native_enum=False), nullable=False, default=TicketStatus.OPEN)
    assigned_to_id = mapped_column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_by_id  = mapped_column(Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    created_at     = mapped_column(DateTime, nullable=False, server_default=func.now())
    updated_at     = mapped_column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    assignee = relationship("User", back_populates="assigned_tickets", foreign_keys=[assigned_to_id])
    creator  = relationship("User", back_populates="created_tickets", foreign_keys=[created_by_id])
    comments = relationship("Comment", back_populates="ticket", cascade="all, delete-orphan")
```

---

## Table: `comments`

Immutable audit trail of discussion on a ticket. One ticket has many comments.

| Column          | SQL Type   | Nullable | Default            | Notes |
|-----------------|------------|----------|--------------------|-------|
| `id`            | `INTEGER`  | NO       | —                  | Primary key, auto-increment |
| `ticket_id`     | `INTEGER`  | NO       | —                  | FK → `tickets.id` |
| `message`       | `TEXT`     | NO       | —                  | Comment body |
| `created_by_id` | `INTEGER`  | NO       | —                  | FK → `users.id` |
| `created_at`    | `DATETIME` | NO       | `CURRENT_TIMESTAMP`| Set on insert |

### Keys & Constraints

| Type | Definition |
|------|------------|
| **Primary key** | `id` |
| **Foreign key** | `ticket_id` → `tickets(id)` ON DELETE **CASCADE** ON UPDATE **CASCADE** |
| **Foreign key** | `created_by_id` → `users(id)` ON DELETE **RESTRICT** ON UPDATE **CASCADE** |
| **Check** | `length(trim(message)) > 0` |

### Indexes

| Index | Columns | Rationale |
|-------|---------|-----------|
| `ix_comments_ticket_id` | `ticket_id` | Load all comments for a ticket |
| `ix_comments_created_at` | `created_at` | Chronological ordering within a ticket |
| `ix_comments_ticket_id_created_at` | `(ticket_id, created_at)` | Composite: fetch ordered comments for one ticket in a single index scan |

### SQLAlchemy Mapping Notes

```python
class Comment(Base):
    __tablename__ = "comments"

    id            = mapped_column(Integer, primary_key=True)
    ticket_id     = mapped_column(Integer, ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False)
    message       = mapped_column(Text, nullable=False)
    created_by_id = mapped_column(Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    created_at    = mapped_column(DateTime, nullable=False, server_default=func.now())

    ticket = relationship("Ticket", back_populates="comments")
    author = relationship("User", back_populates="comments")
```

---

## DDL Reference (SQLite)

```sql
PRAGMA foreign_keys = ON;

CREATE TABLE users (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name  TEXT    NOT NULL CHECK (length(trim(name)) > 0),
    email TEXT    NOT NULL UNIQUE CHECK (length(trim(email)) > 0),
    role  TEXT    NOT NULL CHECK (role IN ('agent', 'admin'))
);

CREATE TABLE tickets (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    title          TEXT     NOT NULL CHECK (length(trim(title)) > 0),
    description    TEXT     NOT NULL CHECK (length(trim(description)) > 0),
    priority       TEXT     NOT NULL CHECK (priority IN ('Low', 'Medium', 'High', 'Critical')),
    status         TEXT     NOT NULL DEFAULT 'Open'
                            CHECK (status IN ('Open', 'In Progress', 'Resolved', 'Closed', 'Cancelled')),
    assigned_to_id INTEGER  REFERENCES users(id) ON DELETE SET NULL ON UPDATE CASCADE,
    created_by_id  INTEGER  NOT NULL REFERENCES users(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_tickets_created_by_id  ON tickets (created_by_id);
CREATE INDEX ix_tickets_assigned_to_id ON tickets (assigned_to_id);
CREATE INDEX ix_tickets_status         ON tickets (status);
CREATE INDEX ix_tickets_priority       ON tickets (priority);
CREATE INDEX ix_tickets_created_at     ON tickets (created_at);

CREATE TABLE comments (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id     INTEGER  NOT NULL REFERENCES tickets(id) ON DELETE CASCADE ON UPDATE CASCADE,
    message       TEXT     NOT NULL CHECK (length(trim(message)) > 0),
    created_by_id INTEGER  NOT NULL REFERENCES users(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_comments_ticket_id             ON comments (ticket_id);
CREATE INDEX ix_comments_created_at            ON comments (created_at);
CREATE INDEX ix_comments_ticket_id_created_at  ON comments (ticket_id, created_at);
```

---

## Design Decisions & Trade-offs

### 1. Three tables, no junction tables

The model has straightforward many-to-one relationships:

- A ticket has one creator and optionally one assignee (both are users).
- A comment belongs to one ticket and one author.

There is no many-to-many relationship (e.g., multiple assignees per ticket), so junction tables are unnecessary. This keeps queries simple: a single `JOIN` resolves creator, assignee, or comment author.

### 2. Status state machine enforced in application code, not the database

Valid transitions (`Open → In Progress`, etc.) depend on the **current** status value. Expressing this as a database constraint would require triggers or a separate `status_transitions` lookup table plus trigger logic.

**Decision:** Store allowed status *values* via `CHECK`, but enforce transition *rules* in the FastAPI service layer (and integration tests).

| Approach | Pros | Cons |
|----------|------|------|
| **App-layer (chosen)** | Simple schema; easy to test with pytest; clear error messages | Direct SQL inserts could bypass rules |
| **DB triggers** | Strongest integrity | Harder to maintain and test; opaque errors |
| **Transition table + trigger** | Normalized | Over-engineered for three entities |

For this application size, app-layer enforcement with integration tests is the right balance.

### 3. `ON DELETE RESTRICT` for user references

Both `tickets.created_by_id` and `comments.created_by_id` use **RESTRICT**:

- Prevents deleting a user who has created tickets or comments.
- Preserves audit trail integrity — you always know who created a record.

`tickets.assigned_to_id` uses **SET NULL**:

- Removing an assignee user clears the assignment rather than blocking deletion or deleting the ticket.
- Matches the optional-assignee business rule.

**Trade-off:** In core scope users are seeded and not deleted, so these rules mostly guard against accidental data loss. If user CRUD becomes a stretch goal, consider soft-delete (`is_active` flag) instead of hard delete.

### 4. `ON DELETE CASCADE` for comments → tickets

If a ticket is ever deleted, its comments are removed automatically.

- Core scope does not include ticket deletion, but cascade prevents orphaned comments if deletion is added later.
- SQLAlchemy `cascade="all, delete-orphan"` mirrors this at the ORM level.

### 5. Nullable `assigned_to_id`

Assignee is optional at creation and can be set later. `NULL` represents "Unassigned" — no sentinel user row needed.

**Alternative considered:** A dedicated "Unassigned" user row. Rejected because it pollutes the user table and complicates assignee dropdowns.

### 6. `TEXT` + `CHECK` instead of SQLite enums

SQLAlchemy's `Enum(native_enum=False)` stores Python enum values as strings. `CHECK` constraints add a safety net at the database level so invalid values cannot be inserted even via raw SQL.

### 7. Timestamps: `created_at` and `updated_at` on tickets only

Comments are immutable (no edit/delete in core scope), so only `created_at` is needed. Tickets are mutable, so both timestamps track creation and last modification (field updates and status changes).

**Trade-off:** `updated_at` is set by the application (or SQLAlchemy `onupdate`). SQLite `DEFAULT CURRENT_TIMESTAMP` only applies on insert. Ensure the service layer always sets `updated_at` on every write.

### 8. No soft-delete column

Tickets are not deleted in core scope. A `deleted_at` column was omitted to keep the schema minimal. If deletion is added later, prefer soft-delete over hard-delete to preserve comment history and audit trails.

### 9. Index strategy: filter columns, not search text

Indexes on `status`, `priority`, `assigned_to_id`, and `created_by_id` support list filtering and CSV export.

Title/description keyword search (`LIKE '%term%'`) cannot use standard B-tree indexes effectively. For core scope, a table scan is acceptable at small data volumes. If search becomes heavy, consider SQLite FTS5 as a future enhancement — not part of the initial schema.

### 10. SQLite foreign key enforcement

SQLite disables foreign keys by default. The SQLAlchemy engine must execute `PRAGMA foreign_keys = ON` on every connection:

```python
@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()
```

Without this, all `ON DELETE` / `ON UPDATE` behaviors are silently ignored.

### 11. Integer primary keys

`INTEGER PRIMARY KEY AUTOINCREMENT` is used for all tables.

| Approach | Pros | Cons |
|----------|------|------|
| **Integer (chosen)** | Simple; compact; natural ordering by creation | Exposes record count; not globally unique |
| **UUID** | Globally unique; no enumeration | Larger storage; no natural sort; awkward in SQLite |

For a single-instance internal app with SQLite, integers are simpler and sufficient.

---

## Normalization Summary

| Normal Form | Satisfied? | Notes |
|-------------|------------|-------|
| **1NF** | Yes | Atomic columns; no repeating groups |
| **2NF** | Yes | No partial dependencies on composite keys (all single-column PKs) |
| **3NF** | Yes | No transitive dependencies; user attributes live only in `users` |

User name and email are not duplicated on tickets or comments — only the foreign key `id` is stored. Priority and status labels are stored directly on the ticket (acceptable denormalization of enum values; a lookup table would add complexity with no benefit at this scale).

---

## Seed Data Shape

```json
{
  "users": [
    { "id": 1, "name": "Alice Agent",  "email": "alice@example.com",  "role": "agent" },
    { "id": 2, "name": "Bob Admin",    "email": "bob@example.com",    "role": "admin" },
    { "id": 3, "name": "Carol Agent",  "email": "carol@example.com",  "role": "agent" }
  ]
}
```

Tickets and comments are created at runtime through the application, not seeded (except in test fixtures).
