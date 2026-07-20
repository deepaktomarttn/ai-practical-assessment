# Frontend Verification

Verification record for the React (Vite) support ticket UI. Automated coverage lives in `src/frontend/src/**/*.test.{js,jsx}` and is run with:

```bash
cd src/frontend && npm run test
```

Backend API behavior is covered separately in `tests/backend/integration/`.

---

## Summary

| Feature | Automated tests | Manual verification |
|---------|-----------------|---------------------|
| Ticket listing | `TicketList.test.jsx` | Code review + API integration tests |
| Ticket creation | `validateTicketForm.test.js` | Code review + API integration tests |
| Ticket editing | `validateTicketForm.test.js` | Code review + API integration tests |
| Ticket details | — | Code review + API integration tests |
| Status updates | `statusTransitions.test.js`, `StatusControl.test.jsx` | Code review + API integration tests |
| Comments | `validateComment.test.js` | Code review + API integration tests |
| Search / filters | `ticketFilters.test.js`, `TicketFilters.test.jsx` | Code review + API integration tests |
| CSV export | `ExportButton.test.jsx`, `apiError.test.js` | Code review + API integration tests |

**Automated:** 31 Vitest tests (9 files)  
**Production build:** `npm run build` succeeds

---

## Automated test modules

### Utility tests (no DOM)

| File | Covers |
|------|--------|
| `utils/validateTicketForm.test.js` | Create/edit form validation, payload builders, ticket-to-form mapping |
| `utils/validateComment.test.js` | Comment message validation and payload trimming |
| `utils/statusTransitions.test.js` | Allowed transitions and terminal statuses (aligned with backend state machine) |
| `utils/ticketFilters.test.js` | Active-filter detection and API query param mapping |
| `utils/apiError.test.js` | 422 field errors, string `detail`, network failures, blob error bodies (CSV export) |

### Component tests (React Testing Library)

| File | Covers |
|------|--------|
| `components/tickets/TicketList.test.jsx` | Table headers, ticket rows, assignee labels, navigation affordance |
| `components/tickets/TicketFilters.test.jsx` | Filter controls render, change events, clear action |
| `components/tickets/StatusControl.test.jsx` | Transition options, API call on success, terminal-state UI, disabled submit |
| `components/layout/ExportButton.test.jsx` | CSV download trigger, success/error feedback |

### Not yet automated (page-level)

Full page flows (`TicketsPage`, `CreateTicketPage`, `EditTicketPage`, `TicketDetailsPage`) are verified by code review and backend integration tests. Page tests would require mocking multiple services and React Router navigation; utility and component tests provide targeted coverage without that overhead.

---

## Feature verification

### Ticket listing

**Implementation:** `TicketsPage` → `ticketService.listTickets()` → `TicketList` / `TicketRow`

**Automated:**
- `TicketList` renders title, priority/status badges, assignee name or "Unassigned", and created date.
- `ticketFilters.toTicketListParams()` maps filter state to API query params.

**Manual / indirect verification:**
- `TicketsPage` loads users for filter dropdowns and tickets on mount; shows `LoadingSpinner`, `ErrorMessage`, or `EmptyState` as appropriate.
- Row click navigates to `/tickets/:id` via `ticketDetailsPath()`.
- Backend `tests/backend/integration/test_list_tickets.py` confirms `GET /api/v1/tickets` returns the expected summary shape.

**How to manually verify in the browser:**
1. Start backend (`uvicorn`) and frontend (`npm run dev`).
2. Open `/tickets` — seeded tickets appear in the table.
3. Confirm columns: Title, Priority, Status, Assigned User, Created Date.
4. Click a row — navigates to ticket detail.

---

### Ticket creation

**Implementation:** `CreateTicketPage` → `validateTicketForm` → `ticketService.createTicket()` → redirect to detail with success message

**Automated:**
- Form validation rejects empty title, description, and priority.
- `toTicketCreatePayload()` trims fields and omits empty assignee.

**Manual / indirect verification:**
- Page loads assignee options from `GET /api/v1/users`.
- Sets default `X-User-Id` from first seeded user when none is configured.
- On success, navigates to detail page with `successMessage` in route state.
- Backend `tests/backend/integration/test_create_ticket.py` covers `POST /api/v1/tickets`.

**How to manually verify in the browser:**
1. Click **Create Ticket** on `/tickets`.
2. Submit with empty fields — inline validation errors appear.
3. Fill title, description, priority — submit succeeds and redirects to the new ticket.
4. Confirm status is **Open** and `createdBy` reflects the current user.

---

### Ticket editing

**Implementation:** `EditTicketPage` → loads ticket + users → `ticketService.updateTicket()` → redirect to detail

**Automated:**
- `ticketToFormValues()` and `toTicketUpdatePayload()` tested in `validateTicketForm.test.js`.

**Manual / indirect verification:**
- Pre-fills form from `GET /api/v1/tickets/:id`.
- Shows 404 empty state for missing tickets.
- Maps API 422 `fieldErrors` to form inputs.
- Backend `tests/backend/integration/test_update_ticket.py` covers `PATCH /api/v1/tickets/:id`.

**How to manually verify in the browser:**
1. Open a ticket detail page → **Edit Ticket**.
2. Change title/priority/assignee → **Save Changes**.
3. Confirm detail page shows updated values and success banner.
4. Clear assignee — detail shows "Unassigned".

---

### Ticket details

**Implementation:** `TicketDetailsPage` → `TicketDetailPanel`, `StatusControl`, `CommentsPanel`

**Automated:** None at page level.

**Manual / indirect verification:**
- `TicketDetailPanel` renders description, priority, status, assignee, creator, and timestamps.
- Loading, 404, and error states handled with `LoadingSpinner`, `EmptyState`, `ErrorMessage`.
- **Edit Ticket** button links to `/tickets/:id/edit`.
- Backend `tests/backend/integration/test_view_ticket.py` covers `GET /api/v1/tickets/:id`.

**How to manually verify in the browser:**
1. Navigate to `/tickets/1` (or any seeded ID).
2. Confirm all metadata fields match the API response.
3. Visit `/tickets/999` — "Ticket not found" empty state appears.

---

### Status updates

**Implementation:** `StatusControl` → `getAvailableTransitions()` → `ticketService.changeTicketStatus()`

**Automated:**
- `statusTransitions.test.js` — transition table matches backend state machine.
- `StatusControl.test.jsx` — renders options for Open, calls API on success, hides form for Closed.

**Manual / indirect verification:**
- Detail page refreshes ticket state via `onStatusChanged` callback.
- 409 conflict errors surface in `ErrorMessage`.
- Backend `tests/backend/integration/test_change_ticket_status.py` covers allowed/disallowed transitions.

**How to manually verify in the browser:**
1. Open an **Open** ticket on the detail page.
2. Select **Start Progress** → status becomes **In Progress**.
3. Try an invalid jump (if exposed) — error message shown, status unchanged.
4. Open a **Closed** ticket — terminal-state message, no transition form.

---

### Comments

**Implementation:** `CommentsPanel` + `CommentForm` → `commentService.addComment()` / `listComments()`

**Automated:**
- `validateComment.test.js` — empty message blocked, payload trimmed.

**Manual / indirect verification:**
- Initial comments rendered from ticket detail response.
- After add, `refreshComments()` refetches and updates parent ticket state.
- Backend `tests/backend/integration/test_add_comment.py` covers `POST /api/v1/tickets/:id/comments`.

**How to manually verify in the browser:**
1. Open a ticket detail page.
2. Existing comments show author name, message, and timestamp.
3. Submit an empty comment — validation error appears.
4. Add a comment — list updates without full page reload.

---

### Search and filters

**Implementation:** `TicketsPage` + `TicketFilters` → debounced title → `toTicketListParams()` → `ticketService.listTickets()`

**Automated:**
- `ticketFilters.test.js` — param mapping including `unassigned`.
- `TicketFilters.test.jsx` — control rendering and change/clear handlers.

**Manual / indirect verification:**
- Title filter debounced via `useDebouncedValue` (300 ms default).
- Filter changes trigger live refetch; `isRefreshing` shows inline spinner.
- Empty filtered results show "No matching tickets" with **Clear Filters**.
- Backend `tests/backend/integration/test_search_tickets.py` covers all query params.

**How to manually verify in the browser:**
1. On `/tickets`, type in the **Title** filter — list narrows after debounce.
2. Filter by priority/status/assignee — results match.
3. Click **Clear Filters** — full list returns.

---

### CSV export

**Implementation:** `ExportButton` in navigation → `ticketService.exportTicketsCsv()` → `downloadBlob()`

**Automated:**
- `ExportButton.test.jsx` — calls export API and triggers download on success; shows alert on failure.
- `apiError.test.js` — parses blob error responses from failed exports.

**Manual / indirect verification:**
- Requires `X-User-Id` (auto-set from first user).
- Downloads `tickets-export.csv` scoped to tickets created by the current user.
- Backend `tests/backend/integration/test_export_tickets_csv.py` covers CSV content and headers.

**How to manually verify in the browser:**
1. Click **Export CSV** in the navigation bar.
2. Confirm a `.csv` file downloads with the expected columns.
3. Verify only the current user's created tickets are included.

---

## Manual smoke-test checklist

Run with backend and frontend dev servers:

```bash
# Terminal 1 — backend
cd src/backend && .venv/bin/uvicorn app.main:app --reload

# Terminal 2 — frontend
cd src/frontend && npm run dev
```

| Step | Action | Expected result |
|------|--------|-----------------|
| 1 | Open `http://localhost:5173/tickets` | Ticket table loads from API |
| 2 | Create a ticket | Redirect to detail; status Open |
| 3 | Edit the ticket | Changes persist on detail page |
| 4 | Change status Open → In Progress | Status badge updates |
| 5 | Add a comment | Comment appears in list |
| 6 | Filter by title on `/tickets` | List narrows |
| 7 | Export CSV | File downloads |

---

## Known gaps

- No browser E2E tests (Playwright/Cypress) — out of scope for this project.
- No page-level RTL tests — covered by component/unit tests plus backend integration tests.
- `userContext.js` defaults to the first seeded user; no user-selector UI yet.
- Comment form and export button silently initialize user context on mount; failures surface at submit/export time.
