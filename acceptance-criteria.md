# Acceptance Criteria — Support Ticket Management System

Testable checklists organized by feature. Use during manual testing, integration tests, and final acceptance review.

**Legend:** `[ ]` = not verified · `[x]` = verified

---

## 1. Create Ticket

### Happy Path

- [ ] User can open a create-ticket form from the UI.
- [ ] User can submit a ticket with **title**, **description**, and **priority**.
- [ ] On success, the ticket is saved and the user receives confirmation (redirect, toast, or updated list).
- [ ] Created ticket has status **Open**.
- [ ] `createdBy` is set automatically to the current user (not entered manually).
- [ ] `createdAt` is set automatically by the backend.
- [ ] `updatedAt` is set on creation (equal to or after `createdAt`).
- [ ] User may optionally set `assignedTo` at creation; ticket saves successfully when assignee is omitted.
- [ ] User may optionally set `assignedTo` to a valid seeded user at creation.

### Backend Validation

- [ ] API rejects a request with a missing **title** (HTTP 4xx with a clear error message).
- [ ] API rejects a request with an empty or whitespace-only **title**.
- [ ] API rejects a request with a missing **description**.
- [ ] API rejects a request with an empty or whitespace-only **description**.
- [ ] API rejects a request with a missing **priority**.
- [ ] API rejects a request with an invalid **priority** value (not in the allowed enum).
- [ ] API rejects a request with a non-existent **assignedTo** user ID.
- [ ] API rejects a request that attempts to set **status** on create (status must default to Open server-side).
- [ ] API rejects a request that attempts to set **createdBy** to a non-existent user.
- [ ] Invalid records are never persisted to the database.

### Error Handling (UI)

- [ ] UI displays a field-level or form-level error when required fields are missing.
- [ ] UI displays a meaningful error when the backend returns a validation failure.
- [ ] UI does not show a generic or silent failure on create errors.

### Persistence

- [ ] Created ticket is retrievable via the list and detail APIs immediately after creation.
- [ ] Created ticket remains in the database after application restart.

---

## 2. List Tickets

### Happy Path

- [ ] User can navigate to a ticket list view from the UI.
- [ ] List displays all tickets stored in the database.
- [ ] Each row (or card) shows at minimum: **title**, **priority**, **status**, **assignee** (or "Unassigned"), and **createdAt**.
- [ ] List is populated from the API (not hardcoded or in-memory mock data).
- [ ] User can navigate from a list item to the ticket detail view.

### Data Accuracy

- [ ] Assignee displays the seeded user's name (or equivalent label), not only a raw ID.
- [ ] Status and priority values match what is stored in the database.
- [ ] Newly created tickets appear in the list without a full page reload (or after an explicit refresh, if that is the chosen pattern).

### Error Handling (UI)

- [ ] UI shows a meaningful error state when the ticket list API call fails.
- [ ] UI shows an appropriate empty state when no tickets exist (not a broken layout).

### Persistence

- [ ] Tickets created before an application restart appear in the list after restart.
- [ ] Ticket count in the list matches the number of records in the database.

---

## 3. View Ticket

### Happy Path

- [ ] User can open a ticket detail view by selecting a ticket from the list (or via direct URL/route).
- [ ] Detail view displays all ticket fields: **id**, **title**, **description**, **priority**, **status**, **assignedTo**, **createdBy**, **createdAt**, **updatedAt**.
- [ ] Creator (`createdBy`) is displayed with user-readable information (name or name + email).
- [ ] Assignee (`assignedTo`) is displayed with user-readable information, or shown as "Unassigned" when null.
- [ ] Comment history is displayed on the detail view.
- [ ] Comments are ordered chronologically (oldest first).

### Error Handling (UI)

- [ ] UI shows a clear **not found** state when navigating to a non-existent ticket ID.
- [ ] UI shows a meaningful error when the detail API call fails.

### Persistence

- [ ] Detail view reflects the latest persisted data after application restart.
- [ ] Comments added before restart are visible on the detail view after restart.

---

## 4. Update Ticket

### Happy Path

- [ ] User can edit **title**, **description**, **priority**, and **assignee** from the UI.
- [ ] On successful save, updated values are reflected immediately in the detail view.
- [ ] `updatedAt` is updated automatically by the backend on every successful field update.
- [ ] User can clear the assignee (set ticket to unassigned), if supported by the UI.
- [ ] User can reassign a ticket to a different valid seeded user.

### Backend Validation

- [ ] API rejects an update with an empty or whitespace-only **title**.
- [ ] API rejects an update with an empty or whitespace-only **description**.
- [ ] API rejects an update with a missing or invalid **priority**.
- [ ] API rejects an update with a non-existent **assignedTo** user ID.
- [ ] API rejects an update to a non-existent ticket ID (HTTP 404).
- [ ] Invalid updates are never persisted.

### Error Handling (UI)

- [ ] UI displays field-level or form-level errors for validation failures.
- [ ] UI shows a meaningful error when the update API call fails.
- [ ] UI retains the user's input (or reverts gracefully) after a failed save.

### Persistence

- [ ] Updated field values survive application restart.
- [ ] `updatedAt` after restart reflects the last successful update timestamp.

---

## 5. Change Status

### Valid Transitions (Must Succeed)

- [ ] **Open → In Progress** succeeds via API and UI.
- [ ] **In Progress → Resolved** succeeds via API and UI.
- [ ] **Resolved → Closed** succeeds via API and UI.
- [ ] **Open → Cancelled** succeeds via API and UI.
- [ ] **In Progress → Cancelled** succeeds via API and UI.
- [ ] After a valid transition, the detail view and list view show the new status.
- [ ] `updatedAt` is updated on every successful status change.

### Invalid Transitions (Must Be Rejected)

- [ ] **Open → Resolved** is rejected by the backend.
- [ ] **Open → Closed** is rejected by the backend.
- [ ] **In Progress → Open** is rejected by the backend.
- [ ] **In Progress → Closed** is rejected by the backend.
- [ ] **Resolved → Open** is rejected by the backend.
- [ ] **Resolved → In Progress** is rejected by the backend.
- [ ] **Resolved → Cancelled** is rejected by the backend.
- [ ] Any transition from **Closed** is rejected by the backend.
- [ ] Any transition from **Cancelled** is rejected by the backend.
- [ ] Rejected transitions do not modify the ticket's status in the database.

### Backend Validation

- [ ] API returns an appropriate HTTP error (4xx) with a clear message for invalid transitions.
- [ ] API rejects a status change on a non-existent ticket (HTTP 404).
- [ ] API rejects a request with an unrecognized status value.

### Error Handling (UI)

- [ ] UI prevents or clearly blocks invalid transition options where feasible (e.g., disabled buttons or filtered dropdown).
- [ ] UI displays a meaningful error message when the backend rejects an invalid transition.
- [ ] UI does not silently fail or show a misleading success state on rejection.

### Integration Tests (Mandatory)

- [ ] pytest integration test: each valid transition succeeds and persists the new status.
- [ ] pytest integration test: each invalid transition is rejected and status remains unchanged.
- [ ] pytest integration test: terminal states (Closed, Cancelled) reject all further transitions.

### Persistence

- [ ] Status after a valid transition survives application restart.
- [ ] Status is unchanged in the database after a rejected transition, including after restart.

---

## 6. Add Comment

### Happy Path

- [ ] User can submit a comment on the ticket detail view.
- [ ] Comment is saved with **message**, **createdBy** (current user), and **createdAt** (set by backend).
- [ ] New comment appears in the comment history without a full page reload (or after refresh).
- [ ] Comment is associated with the correct **ticketId**.

### Backend Validation

- [ ] API rejects a comment with a missing **message**.
- [ ] API rejects a comment with an empty or whitespace-only **message**.
- [ ] API rejects a comment on a non-existent ticket (HTTP 404).
- [ ] API rejects a comment with a non-existent **createdBy** user.
- [ ] Invalid comments are never persisted.

### Error Handling (UI)

- [ ] UI displays a validation error when the comment message is empty.
- [ ] UI shows a meaningful error when the comment API call fails.
- [ ] UI does not show a false success state on failure.

### Persistence

- [ ] Comments added before application restart are visible after restart.
- [ ] Comment order and content are unchanged after restart.

---

## 7. Search Tickets

> Derived from business context ("search" tickets). Criteria assume text search and/or filtering on the ticket list.

### Happy Path

- [ ] User can search or filter tickets from the list view.
- [ ] Search by **title** (or keyword) returns only tickets whose title or description contains the query.
- [ ] Filter by **status** returns only tickets matching the selected status.
- [ ] Filter by **priority** returns only tickets matching the selected priority.
- [ ] Filter by **assignee** returns only tickets assigned to the selected user (including an "Unassigned" option).
- [ ] Clearing search/filter criteria restores the full ticket list.
- [ ] Combining multiple filters (e.g., status + priority) returns tickets matching all selected criteria.

### Backend Validation

- [ ] API handles empty or absent search parameters by returning the full list (or a sensible default).
- [ ] API ignores or rejects invalid filter values (e.g., unknown status or priority) with a clear error or empty result.
- [ ] Search/filter queries run against persisted database records, not client-side-only data.

### Error Handling (UI)

- [ ] UI shows a meaningful empty state when no tickets match the search/filter criteria.
- [ ] UI shows an error state when the search/filter API call fails.
- [ ] Active search/filter criteria are visible to the user (e.g., highlighted chips, input value, or selected dropdown).

### Persistence

- [ ] Search/filter results reflect tickets that exist in the database, including tickets created before restart.

---

## 8. Export Self-Generated Tickets to CSV

### Happy Path

- [ ] User can trigger a CSV export from the UI.
- [ ] Export includes only tickets where `createdBy` matches the **current user**.
- [ ] Tickets created by other users are excluded, even if the current user is the assignee.
- [ ] CSV includes ticket detail columns: at minimum **id**, **title**, **description**, **priority**, **status**, **assignee**, **createdAt**, **updatedAt**.
- [ ] CSV file downloads successfully with a recognizable filename (e.g., `tickets-export.csv`).
- [ ] CSV content is correctly formatted (proper headers, comma-separated values, escaped fields where needed).

### Scoping

- [ ] Switching the current user changes which tickets appear in the export.
- [ ] Export with zero self-generated tickets produces an empty CSV with headers, or a clear "no data" message in the UI.

### Backend Validation

- [ ] Export endpoint requires a valid current user context.
- [ ] Export endpoint returns only persisted tickets; no in-memory or fabricated data.

### Error Handling (UI)

- [ ] UI shows a meaningful message when the export API call fails.
- [ ] UI informs the user when there are no self-generated tickets to export (if not downloading an empty file).

### Persistence

- [ ] Export reflects all self-generated tickets that exist in the database at export time, including tickets created before restart.

---

## Cross-Cutting Criteria

### Backend Validation (Global)

- [ ] All create, update, status-change, and comment endpoints validate input server-side.
- [ ] No invalid record is persisted, regardless of whether the request comes from the UI or direct API call.
- [ ] Error responses use appropriate HTTP status codes (4xx for client errors, 5xx for server errors).
- [ ] Error response bodies include enough detail to identify the failing field or rule.

### Error Handling (Global)

- [ ] No API failure results in a silent or blank UI state.
- [ ] No generic "Something went wrong" without actionable context (field name, rule violated, or next step).
- [ ] Network errors (server unreachable) are handled distinctly from validation errors.

### Persistence (Global)

- [ ] All tickets, comments, and seeded users are stored in SQLite via SQLAlchemy.
- [ ] No application data is held only in frontend state or in-memory backend storage.
- [ ] After stopping and restarting the backend, all previously created tickets and comments are retrievable.
- [ ] After restarting the frontend, the UI loads persisted data from the API.

### Security

- [ ] No secrets (API keys, passwords, tokens) are committed to the repository.
- [ ] Environment-specific values are loaded from `.env` or equivalent (gitignored).

### Seeded Users

- [ ] Database contains seeded users with `id`, `name`, `email`, and `role`.
- [ ] No user-management UI is required; users are available for assignee selection and `createdBy` attribution.
