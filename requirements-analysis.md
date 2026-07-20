# Requirements Analysis — Support Ticket Management System

## Overview

A small internal application for managing support tickets. Users create, update, comment on, search, and progress tickets through a defined lifecycle. Data is persisted in SQLite and survives application restarts.

---

## Functional Requirements

### FR-1: Ticket Creation

- A user can create a ticket via the UI.
- Required fields: **title**, **description**, **priority**.
- The system records `createdBy` (current user) and `createdAt` automatically.
- New tickets start in **Open** status unless otherwise specified.
- Backend validates all required fields and rejects invalid input.

### FR-2: Ticket Listing

- A user can view all tickets from the database.
- The list displays key ticket fields (title, priority, status, assignee, dates).
- Tickets are loaded from persistent storage (not in-memory).

### FR-3: Ticket Detail View

- A user can open a ticket detail view showing all ticket fields.
- The detail view includes the ticket's comment history.
- Related user information (creator, assignee) is displayed where relevant.

### FR-4: Ticket Update

- A user can update ticket fields: **title**, **description**, **priority**, and **assignee** (`assignedTo`).
- `updatedAt` is set automatically on each update.
- Backend validates all updated fields and rejects invalid input.

### FR-5: Status Transitions (State Machine)

- A user can change ticket status only through **allowed transitions** (see Business Rules).
- Invalid transitions are rejected by the backend with a clear error response.
- The frontend handles rejection gracefully and shows a meaningful error state.

### FR-6: Comments

- A user can add comments to a ticket.
- Each comment stores: `message`, `createdBy`, `createdAt`.
- Comments are displayed on the ticket detail view in chronological order.
- Backend validates that the comment `message` is present and non-empty.

### FR-7: Data Persistence

- All tickets, comments, and users are stored in SQLite via SQLAlchemy.
- Data survives application restart — no in-memory-only storage.

### FR-8: Input Validation

- Backend validates required fields on create and update operations.
- Invalid input is rejected with appropriate HTTP error responses.
- Frontend displays meaningful error messages for validation failures.

### FR-9: CSV Export

- A user can export all **self-generated tickets** (tickets where `createdBy` matches the current user) as a CSV file.
- The export includes ticket details (title, description, priority, status, assignee, dates, etc.).

### FR-10: User Entity (Seeded)

- Users exist as a data entity (`id`, `name`, `email`, `role`).
- Users are **seeded** into the database — no user-management UI is required.
- Users are referenced as `createdBy` on tickets/comments and as `assignedTo` on tickets.

---

## Non-Functional Requirements

### NFR-1: Persistence

- SQLite database with SQLAlchemy ORM.
- Data must remain available after application restart.

### NFR-2: Backend Validation

- All input validation is enforced at the backend (not client-only).
- Invalid records must never be persisted.

### NFR-3: Error Handling

- Backend returns clear, structured error responses for validation and business-rule violations.
- Frontend displays meaningful error states — no silent failures or generic messages.

### NFR-4: Security

- No secrets (API keys, passwords, tokens) committed to the repository.
- Environment-specific configuration via `.env` (gitignored).

### NFR-5: Testability

- Integration tests must prove state-machine rules:
  - Valid transitions succeed.
  - Invalid transitions are rejected.
- Tests run via pytest.

### NFR-6: Technology Stack

| Layer    | Technology                    |
|----------|-------------------------------|
| Frontend | React (Vite), React Router, Axios |
| Backend  | FastAPI, SQLAlchemy, SQLite   |
| Testing  | pytest                        |

---

## Business Rules

### BR-1: Status State Machine

Tickets progress through a strict lifecycle. Only the following transitions are allowed:

| From          | To            |
|---------------|---------------|
| Open          | In Progress   |
| In Progress   | Resolved      |
| Resolved      | Closed        |
| Open          | Cancelled     |
| In Progress   | Cancelled     |

**Terminal states:** `Closed` and `Cancelled` — no further transitions allowed.

**Invalid transitions** (examples):
- Open → Resolved, Open → Closed
- In Progress → Open, In Progress → Closed
- Resolved → Open, Resolved → In Progress, Resolved → Cancelled
- Closed → any, Cancelled → any

Both backend and frontend must enforce these rules. The backend is the authority; the frontend should prevent or clearly handle invalid attempts.

### BR-2: Ticket Ownership for Export

- CSV export includes only tickets where `createdBy` equals the current user.
- Tickets created by other users or assigned to the current user (but not created by them) are excluded.

### BR-3: User Roles

- Users have a `role` field (seeded).
- Core scope does not require role-based access control — all seeded users can perform all operations.
- Role enforcement is a stretch goal (see Open Questions).

### BR-4: Required Fields

| Entity  | Required Fields                          |
|---------|------------------------------------------|
| Ticket  | title, description, priority, createdBy  |
| Comment | message, ticketId, createdBy             |
| User    | name, email, role (seeded)               |

### BR-5: Automatic Timestamps

- `createdAt` is set on ticket and comment creation.
- `updatedAt` is set on every ticket modification (field update or status change).

### BR-6: Default Status

- New tickets are created with status **Open**.

---

## Assumptions

### A-1: Single-User Context (Core)

- The application operates in a context where a "current user" is known (e.g., selected from seeded users or hardcoded for demo).
- No authentication/login UI is required for core scope.

### A-2: Seeded Users

- A small set of users is pre-loaded into the database at startup or via a seed script.
- Users are sufficient for demonstrating create, assign, and comment flows.

### A-3: No User-Management UI

- Users cannot be created, edited, or deleted through the application UI.
- User data is managed only via database seeds.

### A-4: Search Is Implicit

- "Search" in the business context likely means filtering or browsing the ticket list.
- A dedicated search/filter UI is not explicitly required in core acceptance criteria but may be useful.

### A-5: Assignee Is Optional

- `assignedTo` is not listed as a required field on ticket creation.
- A ticket may be unassigned at creation and assigned later.

### A-6: Priority Values

- Priority is a required field but allowed values are not specified (e.g., Low, Medium, High).
- A fixed enum is assumed unless clarified.

### A-7: Comment Immutability

- Comments cannot be edited or deleted once created (not mentioned in requirements; assumed for simplicity).

### A-8: No Pagination Required (Core)

- The ticket list loads all tickets. Pagination is not specified for core scope.

---

## Edge Cases

### EC-1: Invalid Status Transition

- User attempts to move a ticket from **Resolved** back to **Open**.
- **Expected:** Backend rejects with error; frontend shows clear message.

### EC-2: Transition from Terminal State

- User attempts to change status of a **Closed** or **Cancelled** ticket.
- **Expected:** Backend rejects; frontend prevents or shows error.

### EC-3: Missing Required Fields

- User submits a ticket without a title or with an empty description.
- **Expected:** Backend returns validation error; frontend highlights the field.

### EC-4: Assign to Non-Existent User

- User sets `assignedTo` to a user ID that does not exist in the database.
- **Expected:** Backend rejects with validation error.

### EC-5: Comment on Non-Existent Ticket

- API receives a comment for a ticket ID that does not exist.
- **Expected:** Backend returns 404 or validation error.

### EC-6: Empty Comment

- User submits a comment with an empty or whitespace-only message.
- **Expected:** Backend rejects; frontend shows validation error.

### EC-7: Export with No Self-Generated Tickets

- Current user has created zero tickets.
- **Expected:** Export produces an empty CSV (with headers) or a clear "no data" message.

### EC-8: Concurrent Updates

- Two users update the same ticket simultaneously.
- **Expected (core):** Last write wins. Optimistic locking is not required for core scope.

### EC-9: Update Ticket in Cancelled/Closed State

- User attempts to update title or description of a **Closed** ticket.
- **Expected:** Not explicitly specified — likely allowed (field updates are separate from status transitions) unless business rules restrict it.

### EC-10: Database Restart

- Application restarts after creating tickets and comments.
- **Expected:** All data is intact and displayed correctly.

---

## Open Questions

### OQ-1: Current User Selection

> How is the "current user" determined in the UI?

- Hardcoded user for demo?
- Dropdown to select from seeded users?
- This affects `createdBy`, CSV export, and comment attribution.

### OQ-2: Priority Values

> What are the allowed priority values?

- Fixed enum (e.g., `Low`, `Medium`, `High`, `Critical`)?
- Free text?
- Recommendation: enum enforced at backend.

### OQ-3: Role Values and Permissions

> What roles exist and do they affect permissions?

- Core scope assumes no role-based restrictions.
- Stretch goal includes "basic user roles" — needs definition if pursued.

### OQ-4: Search and Filtering

> Is a dedicated search or filter UI required?

- Business context mentions "search" but core acceptance criteria only require listing all tickets.
- Clarify whether filtering by status, priority, or assignee is in scope.

### OQ-5: Field Updates on Terminal Tickets

> Can title, description, priority, or assignee be updated on Closed or Cancelled tickets?

- Status transitions are blocked, but field updates are not explicitly restricted.
- Recommendation: allow field updates on any non-deleted ticket.

### OQ-6: CSV Export Scope

> Does "self-generated tickets with details" include comments?

- Export likely includes ticket fields only.
- Clarify whether comments should be included (e.g., as a concatenated column or separate export).

### OQ-7: Ticket Deletion

> Can tickets be deleted?

- Not mentioned in requirements. Assumed **not allowed** for core scope.

### OQ-8: Comment Deletion or Editing

> Can comments be edited or deleted after creation?

- Not mentioned. Assumed **not allowed** for core scope.

### OQ-9: Initial Assignee on Create

> Can a ticket be assigned to a user at creation time?

- `assignedTo` is an updatable field but not listed as required on create.
- Assumed optional at creation, assignable later.

### OQ-10: Stretch Goal Prioritization

> Which stretch goals should be pursued if time permits?

| Stretch Goal              | Notes                                      |
|---------------------------|--------------------------------------------|
| Full user CRUD            | Create/edit/delete users via UI            |
| Authentication & authz    | Login, protected routes, API checks        |
| API documentation         | Swagger / OpenAPI auto-generated docs      |
| Docker setup              | Containerized dev and deployment           |
| Reusable prompt templates | AI workflow artifacts                      |

---

## Acceptance Criteria Mapping

| #  | Criterion                                              | Covers              |
|----|--------------------------------------------------------|---------------------|
| 1  | User can create a ticket via the UI                    | FR-1                |
| 2  | User can view all tickets from the database            | FR-2                |
| 3  | User can open a ticket detail view                     | FR-3                |
| 4  | User can update ticket fields and reassign             | FR-4                |
| 5  | User can add comments                                  | FR-6                |
| 6  | Status changes only through valid transitions          | FR-5, BR-1          |
| 7  | Data remains available after restart                   | FR-7, NFR-1         |
| 8  | Backend validation prevents invalid records              | FR-8, NFR-2         |
| 9  | No secrets committed to the repo                       | NFR-4               |
| 10 | User can export self-generated tickets as CSV          | FR-9, BR-2          |
| 11 | State-machine integration tests pass                   | NFR-5, BR-1         |
