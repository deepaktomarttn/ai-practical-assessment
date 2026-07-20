# UI Flow — Support Ticket Management System

Simple, functional UI design for a React (Vite) frontend with React Router, Axios, and plain CSS. Aligned with the [API contract](api-contract.md) and [acceptance criteria](acceptance-criteria.md).

---

## Design Principles

- **Minimal pages** — three routes cover all features; detail page handles view, edit, status, and comments.
- **No UI framework** — plain CSS files co-located with components (e.g. `TicketList.css`).
- **Mobile-friendly layout** — single-column on small screens; filters stack vertically.
- **Clear feedback** — loading, empty, and error states on every data-driven view.
- **Current user context** — a persistent user selector in the header drives `X-User-Id` for create, comment, and export actions.

---

## Pages

| Page | Route | Purpose |
|------|-------|---------|
| **Ticket List** | `/` | Browse, search, and filter all tickets. Entry point to create, export, and open details. |
| **Create Ticket** | `/tickets/new` | Form to submit a new ticket. |
| **Ticket Detail** | `/tickets/:ticketId` | View full ticket, edit fields, change status, and add comments. |
| **Not Found** | `*` | Fallback for invalid routes. |

### Page Descriptions

#### 1. Ticket List (`/`)

Primary landing page. Shows all tickets with search and filter controls above the list.

**Sections:**
- Page header with title and "Create Ticket" button
- Search/filter bar
- Ticket table (or card list on mobile)
- Empty state when no tickets match
- Error banner when the API call fails

**Data source:** `GET /api/v1/tickets` with query params (`q`, `status`, `priority`, `assignedToId`, `unassigned`).

#### 2. Create Ticket (`/tickets/new`)

Standalone form page. On success, redirects to the new ticket's detail page.

**Sections:**
- Page header with back link
- Ticket form (title, description, priority, optional assignee)
- Submit and Cancel buttons
- Inline validation errors

**Data source:** `GET /api/v1/users` (assignee dropdown), `POST /api/v1/tickets`.

#### 3. Ticket Detail (`/tickets/:ticketId`)

Combined view/edit page. Avoids a separate edit route by using an inline edit mode.

**Sections:**
- Page header with back link and ticket ID
- Ticket info panel (read or edit mode)
- Status control panel
- Comments section (list + add form)
- Error/loading states

**Data sources:**
- `GET /api/v1/tickets/{ticketId}` — load detail
- `PATCH /api/v1/tickets/{ticketId}` — update fields
- `PATCH /api/v1/tickets/{ticketId}/status` — change status
- `POST /api/v1/tickets/{ticketId}/comments` — add comment
- `GET /api/v1/users` — assignee dropdown in edit mode

#### 4. Not Found (`*`)

Simple message with a link back to the ticket list.

---

## Navigation

### App Shell Layout

All pages share a persistent layout:

```
┌─────────────────────────────────────────────────────────┐
│  Header                                                 │
│  [App Title]   [Tickets] [Create]   [User ▼] [Export]  │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Main Content (page-specific)                           │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Header (`AppHeader`)

| Element | Behavior |
|---------|----------|
| **App title** | Links to `/` |
| **Tickets** | Nav link to `/` |
| **Create Ticket** | Nav link to `/tickets/new` |
| **User selector** | Dropdown of seeded users; sets current user in app context |
| **Export CSV** | Triggers CSV download for current user's self-generated tickets |

The active nav link is highlighted with a CSS class (e.g. `.nav-link--active`).

### Route Map

```
/                     → TicketListPage
/tickets/new          → CreateTicketPage
/tickets/:ticketId    → TicketDetailPage
*                     → NotFoundPage
```

### React Router Structure

```jsx
<BrowserRouter>
  <AppLayout>
    <Routes>
      <Route path="/" element={<TicketListPage />} />
      <Route path="/tickets/new" element={<CreateTicketPage />} />
      <Route path="/tickets/:ticketId" element={<TicketDetailPage />} />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  </AppLayout>
</BrowserRouter>
```

---

## Reusable Components

Organized by responsibility. Each component has a co-located `.css` file.

### Layout

| Component | File | Purpose |
|-----------|------|---------|
| `AppLayout` | `components/layout/AppLayout.jsx` | Page shell: header + `<main>` content area |
| `AppHeader` | `components/layout/AppHeader.jsx` | Top navigation bar with links, user selector, export button |
| `PageHeader` | `components/layout/PageHeader.jsx` | Page title, optional back link, optional action slot (e.g. "Create" button) |

### User Context

| Component | File | Purpose |
|-----------|------|---------|
| `UserProvider` | `context/UserContext.jsx` | React context holding `currentUser` and `setCurrentUser` |
| `UserSelector` | `components/user/UserSelector.jsx` | Dropdown to pick the active user from seeded users |

### Tickets — List & Search

| Component | File | Purpose |
|-----------|------|---------|
| `TicketList` | `components/tickets/TicketList.jsx` | Renders a collection of `TicketRow` components |
| `TicketRow` | `components/tickets/TicketRow.jsx` | Single ticket row in the list; links to detail page |
| `TicketFilters` | `components/tickets/TicketFilters.jsx` | Search input + filter dropdowns (status, priority, assignee) |
| `StatusBadge` | `components/tickets/StatusBadge.jsx` | Colored pill showing ticket status |
| `PriorityBadge` | `components/tickets/PriorityBadge.jsx` | Colored pill showing ticket priority |

### Tickets — Form & Detail

| Component | File | Purpose |
|-----------|------|---------|
| `TicketForm` | `components/tickets/TicketForm.jsx` | Shared form for create and edit (title, description, priority, assignee) |
| `TicketDetailPanel` | `components/tickets/TicketDetailPanel.jsx` | Read-only display of ticket fields with metadata |
| `TicketEditPanel` | `components/tickets/TicketEditPanel.jsx` | Wraps `TicketForm` in edit mode with Save/Cancel buttons |
| `StatusControl` | `components/tickets/StatusControl.jsx` | Shows current status and buttons/dropdown for valid next transitions |
| `AssigneeDisplay` | `components/tickets/AssigneeDisplay.jsx` | Shows assignee name or "Unassigned" |

### Comments

| Component | File | Purpose |
|-----------|------|---------|
| `CommentList` | `components/comments/CommentList.jsx` | Ordered list of `CommentItem` components |
| `CommentItem` | `components/comments/CommentItem.jsx` | Single comment: author, timestamp, message |
| `CommentForm` | `components/comments/CommentForm.jsx` | Textarea + submit button to add a comment |

### Shared / UI Primitives

| Component | File | Purpose |
|-----------|------|---------|
| `Button` | `components/ui/Button.jsx` | Styled button with variants: `primary`, `secondary`, `danger` |
| `Input` | `components/ui/Input.jsx` | Text input with label and error message |
| `TextArea` | `components/ui/TextArea.jsx` | Multi-line input with label and error message |
| `Select` | `components/ui/Select.jsx` | Dropdown with label and error message |
| `ErrorAlert` | `components/ui/ErrorAlert.jsx` | Dismissible banner for API or business-rule errors |
| `FormFieldError` | `components/ui/FormFieldError.jsx` | Inline error text below a form field |
| `LoadingSpinner` | `components/ui/LoadingSpinner.jsx` | Centered spinner for async operations |
| `EmptyState` | `components/ui/EmptyState.jsx` | Message + optional action when no data (e.g. "No tickets found") |

### Services (non-visual, but part of frontend structure)

| Module | File | Purpose |
|--------|------|---------|
| `apiClient` | `services/apiClient.js` | Axios instance with base URL and `X-User-Id` interceptor |
| `ticketService` | `services/ticketService.js` | API calls: list, get, create, update, changeStatus, exportCsv |
| `commentService` | `services/commentService.js` | API call: addComment |
| `userService` | `services/userService.js` | API call: listUsers |

---

## Component Tree

```
App
└── UserProvider
    └── BrowserRouter
        └── AppLayout
            ├── AppHeader
            │   ├── NavLink (Tickets)
            │   ├── NavLink (Create)
            │   ├── UserSelector
            │   └── ExportButton
            └── <Routes>
                ├── TicketListPage
                │   ├── PageHeader
                │   ├── TicketFilters
                │   ├── TicketList
                │   │   └── TicketRow × N
                │   │       ├── StatusBadge
                │   │       └── PriorityBadge
                │   ├── EmptyState
                │   └── ErrorAlert
                │
                ├── CreateTicketPage
                │   ├── PageHeader
                │   └── TicketForm
                │
                ├── TicketDetailPage
                │   ├── PageHeader
                │   ├── TicketDetailPanel  (read mode)
                │   ├── TicketEditPanel    (edit mode)
                │   ├── StatusControl
                │   │   └── StatusBadge
                │   ├── CommentList
                │   │   └── CommentItem × N
                │   └── CommentForm
                │
                └── NotFoundPage
```

---

## User Flows

### Flow 1: List Tickets

```mermaid
flowchart TD
    A[User opens app] --> B[Ticket List page loads]
    B --> C{API success?}
    C -->|Yes| D[Display ticket table]
    C -->|No| E[Show error banner]
    D --> F{Any tickets?}
    F -->|Yes| G[User sees ticket rows]
    F -->|No| H[Show empty state]
    G --> I[User clicks a row]
    I --> J[Navigate to Ticket Detail]
```

1. User lands on `/`.
2. App fetches `GET /api/v1/tickets`.
3. Tickets render in a table with status and priority badges.
4. User clicks a row to open the detail page.

---

### Flow 2: Search and Filter Tickets

```mermaid
flowchart TD
    A[User on Ticket List] --> B[Enters search text or selects filter]
    B --> C[Filters update local state]
    C --> D[API called with query params]
    D --> E{Results?}
    E -->|Matches| F[Table updates with filtered rows]
    E -->|No matches| G[Empty state: No tickets match your filters]
    F --> H[User clears filters]
    H --> A
```

1. User types in the search box or selects status/priority/assignee filters.
2. `TicketFilters` debounces input and calls `GET /api/v1/tickets?q=...&status=...`.
3. List re-renders with matching tickets.
4. Clearing filters restores the full list.

---

### Flow 3: Create Ticket

```mermaid
flowchart TD
    A[User clicks Create Ticket] --> B[Navigate to /tickets/new]
    B --> C[Form renders with empty fields]
    C --> D[User fills title, description, priority]
    D --> E{Optional: select assignee}
    E --> F[User clicks Submit]
    F --> G{Validation passes?}
    G -->|No| H[Show field errors]
    G -->|Yes| I[POST /api/v1/tickets]
    I --> J{API success?}
    J -->|Yes| K[Redirect to /tickets/:id]
    J -->|No| L[Show error banner]
    H --> D
```

1. User clicks "Create Ticket" in the header or list page.
2. Fills required fields; assignee is optional.
3. On submit, `POST /api/v1/tickets` with `X-User-Id` header.
4. On success, redirect to the new ticket's detail page.
5. On validation error, show inline field errors from the 422 response.

---

### Flow 4: View Ticket Detail

```mermaid
flowchart TD
    A[User navigates to /tickets/:id] --> B[Loading spinner shown]
    B --> C[GET /api/v1/tickets/:id]
    C --> D{Found?}
    D -->|Yes| E[Render detail panel, status control, comments]
    D -->|No| F[Show not-found message with back link]
```

1. User arrives from the list (or after create).
2. Detail page fetches the ticket with embedded comments.
3. Displays all fields, status badge, assignee, creator, timestamps.
4. Comments shown oldest-first below the ticket info.

---

### Flow 5: Edit Ticket

```mermaid
flowchart TD
    A[User on Ticket Detail] --> B[Clicks Edit button]
    B --> C[Detail panel switches to edit mode]
    C --> D[User modifies fields]
    D --> E[Clicks Save]
    E --> F{Client validation?}
    F -->|Fail| G[Show field errors]
    F -->|Pass| H[PATCH /api/v1/tickets/:id]
    H --> I{API success?}
    I -->|Yes| J[Switch to read mode with updated data]
    I -->|No| K[Show error banner, stay in edit mode]
    C --> L[Clicks Cancel]
    L --> M[Revert changes, switch to read mode]
```

1. User clicks "Edit" on the detail page.
2. `TicketDetailPanel` is replaced by `TicketEditPanel` (wraps `TicketForm`).
3. User changes title, description, priority, or assignee.
4. Save sends `PATCH /api/v1/tickets/:id`; Cancel discards changes.
5. Status is **not** editable in this form — it uses `StatusControl`.

---

### Flow 6: Change Ticket Status

```mermaid
flowchart TD
    A[User on Ticket Detail] --> B[StatusControl shows current status]
    B --> C[Valid next statuses shown as buttons]
    C --> D[User clicks a transition button]
    D --> E[PATCH /api/v1/tickets/:id/status]
    E --> F{API success?}
    F -->|Yes| G[Status badge updates, buttons refresh]
    F -->|No 409| H[Show error: invalid transition]
    G --> I{Terminal state?}
    I -->|Yes| J[Hide transition buttons]
    I -->|No| C
```

1. `StatusControl` reads the current status and renders only valid next transitions as buttons:

   | Current Status | Buttons Shown |
   |----------------|---------------|
   | Open | "Start Progress", "Cancel" |
   | In Progress | "Resolve", "Cancel" |
   | Resolved | "Close" |
   | Closed | *(none — terminal)* |
   | Cancelled | *(none — terminal)* |

2. Clicking a button sends `PATCH /api/v1/tickets/:id/status`.
3. On `409 Conflict`, `ErrorAlert` shows the transition error message.
4. On success, the page re-renders with the new status and updated button set.

---

### Flow 7: Add Comment

```mermaid
flowchart TD
    A[User on Ticket Detail] --> B[Scrolls to CommentForm]
    B --> C[Types message and clicks Add Comment]
    C --> D{Message non-empty?}
    D -->|No| E[Show validation error]
    D -->|Yes| F[POST /api/v1/tickets/:id/comments]
    F --> G{API success?}
    G -->|Yes| H[Comment appended to CommentList, form cleared]
    G -->|No| I[Show error banner]
```

1. `CommentForm` sits below the comment list on the detail page.
2. User types a message and submits.
3. On success, the new comment appears at the bottom of `CommentList`.
4. Comments are immutable — no edit or delete UI.

---

### Flow 8: Export Self-Generated Tickets

```mermaid
flowchart TD
    A[User selects themselves in UserSelector] --> B[Clicks Export CSV in header]
    B --> C[GET /api/v1/tickets/export with X-User-Id]
    C --> D{API success?}
    D -->|Yes| E[Browser downloads tickets-export.csv]
    D -->|No| F[Show error banner]
    E --> G{Any tickets?}
    G -->|Yes| H[CSV contains ticket rows]
    G -->|No| I[CSV contains headers only]
```

1. User ensures the correct user is selected in the header dropdown.
2. Clicks "Export CSV".
3. Axios fetches with `responseType: 'blob'`.
4. Browser triggers a file download.
5. Only tickets created by the selected user are included.

---

## Wireframes

### Ticket List Page

```
┌──────────────────────────────────────────────────────────┐
│  Support Tickets          [Tickets] [Create]  Alice ▼ ⬇ │
├──────────────────────────────────────────────────────────┤
│  Tickets                          [+ Create Ticket]    │
│                                                          │
│  ┌─ Filters ──────────────────────────────────────────┐ │
│  │ [Search tickets...        ] [Status ▼] [Priority ▼] │ │
│  │ [Assignee ▼]                          [Clear]      │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  ┌─ Table ────────────────────────────────────────────┐ │
│  │ Title              Priority  Status    Assignee  Date│ │
│  │ Login page error   High     Open      Bob      Jul 20│ │
│  │ Password reset     Medium   In Prog.  Alice    Jul 19│ │
│  │ API timeout        Critical Resolved  —        Jul 18│ │
│  └────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────┘
```

### Create Ticket Page

```
┌──────────────────────────────────────────────────────────┐
│  Support Tickets          [Tickets] [Create]  Alice ▼ ⬇ │
├──────────────────────────────────────────────────────────┤
│  ← Back to Tickets                                       │
│  Create Ticket                                           │
│                                                          │
│  Title *                                                 │
│  [________________________________________]              │
│                                                          │
│  Description *                                           │
│  [________________________________________]              │
│  [________________________________________]              │
│                                                          │
│  Priority *                                              │
│  [Medium                              ▼]                 │
│                                                          │
│  Assignee                                                │
│  [Unassigned                           ▼]                 │
│                                                          │
│              [Cancel]  [Create Ticket]                   │
└──────────────────────────────────────────────────────────┘
```

### Ticket Detail Page

```
┌──────────────────────────────────────────────────────────┐
│  Support Tickets          [Tickets] [Create]  Alice ▼ ⬇ │
├──────────────────────────────────────────────────────────┤
│  ← Back to Tickets                                       │
│  Ticket #5 — Login page not loading          [Edit]      │
│                                                          │
│  ┌─ Details ──────────────────────────────────────────┐ │
│  │ Priority: [High]     Status: [Open]                │ │
│  │ Assignee: Bob Admin    Created by: Alice Agent       │ │
│  │ Created: Jul 20, 2026  Updated: Jul 20, 2026      │ │
│  │                                                      │ │
│  │ Description:                                         │ │
│  │ Users report a blank page after submitting           │ │
│  │ credentials.                                         │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  ┌─ Status ───────────────────────────────────────────┐ │
│  │ Current: Open                                        │ │
│  │ [Start Progress]  [Cancel Ticket]                  │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  ┌─ Comments (1) ──────────────────────────────────────┐ │
│  │ Bob Admin — Jul 20, 6:40 PM                          │ │
│  │ Investigating the issue now.                         │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  Add Comment                                             │
│  [________________________________________]              │
│  [________________________________________]              │
│                                    [Add Comment]         │
└──────────────────────────────────────────────────────────┘
```

---

## CSS Approach

### File Organization

```
src/frontend/src/
├── styles/
│   ├── global.css          # Reset, typography, CSS variables
│   └── layout.css          # App shell, header, main content area
├── components/
│   ├── ui/
│   │   ├── Button.css
│   │   ├── Input.css
│   │   └── ...
│   ├── tickets/
│   │   ├── TicketList.css
│   │   ├── StatusBadge.css
│   │   └── ...
│   └── layout/
│       └── AppHeader.css
```

Each component imports its own CSS file: `import './TicketList.css'`.

### CSS Variables (in `global.css`)

```css
:root {
  --color-primary: #2563eb;
  --color-danger: #dc2626;
  --color-success: #16a34a;
  --color-warning: #d97706;
  --color-bg: #f9fafb;
  --color-surface: #ffffff;
  --color-border: #e5e7eb;
  --color-text: #111827;
  --color-text-muted: #6b7280;
  --radius: 6px;
  --spacing-sm: 8px;
  --spacing-md: 16px;
  --spacing-lg: 24px;
}
```

### Status & Priority Colors

| Status | Background | Text |
|--------|------------|------|
| Open | `#dbeafe` | `#1e40af` |
| In Progress | `#fef3c7` | `#92400e` |
| Resolved | `#d1fae5` | `#065f46` |
| Closed | `#e5e7eb` | `#374151` |
| Cancelled | `#fee2e2` | `#991b1b` |

| Priority | Background | Text |
|----------|------------|------|
| Low | `#e5e7eb` | `#374151` |
| Medium | `#dbeafe` | `#1e40af` |
| High | `#fef3c7` | `#92400e` |
| Critical | `#fee2e2` | `#991b1b` |

### Responsive Behavior

- **≥ 768px** — table layout for ticket list; filters in a single row.
- **< 768px** — filters stack vertically; ticket list switches from table rows to stacked cards.

---

## State Management

No external state library required. Use:

| Concern | Approach |
|---------|----------|
| Current user | `UserContext` (React context + `useState`) |
| Page data | Local `useState` + `useEffect` per page |
| Form state | Local `useState` in form components |
| API calls | Service modules (`ticketService`, etc.) |
| Loading/error | Local boolean + string state per page |
| URL-driven state | Search/filter params can optionally sync to URL query string via `useSearchParams` |

### Optional: URL-Synced Filters

To make search/filter bookmarkable, `TicketFilters` can read and write query params:

```
/?q=login&status=Open&priority=High
```

This is optional for core scope but low-cost with React Router's `useSearchParams`.

---

## Error Handling Pattern

Consistent across all pages:

```jsx
const [error, setError] = useState(null);
const [fieldErrors, setFieldErrors] = useState({});

try {
  await ticketService.createTicket(data);
} catch (err) {
  if (err.response?.status === 422) {
    // Map Pydantic errors to fieldErrors
    setFieldErrors(parseValidationErrors(err.response.data.detail));
  } else {
    // Business rule or server error
    setError(err.response?.data?.detail || 'Something went wrong.');
  }
}
```

| Error Type | UI Response |
|------------|-------------|
| 422 validation | Inline `FormFieldError` below each field |
| 409 status conflict | `ErrorAlert` banner on detail page |
| 404 not found | Dedicated not-found message with back link |
| Network error | `ErrorAlert` with retry suggestion |
| Empty results | `EmptyState` component (not an error) |

---

## Frontend Directory Structure

```
src/frontend/src/
├── main.jsx
├── App.jsx
├── styles/
│   ├── global.css
│   └── layout.css
├── context/
│   └── UserContext.jsx
├── routes/
│   └── (route definitions in App.jsx or a routes.jsx file)
├── pages/
│   ├── TicketListPage.jsx
│   ├── CreateTicketPage.jsx
│   ├── TicketDetailPage.jsx
│   └── NotFoundPage.jsx
├── components/
│   ├── layout/
│   │   ├── AppLayout.jsx
│   │   ├── AppHeader.jsx
│   │   └── PageHeader.jsx
│   ├── user/
│   │   └── UserSelector.jsx
│   ├── tickets/
│   │   ├── TicketList.jsx
│   │   ├── TicketRow.jsx
│   │   ├── TicketFilters.jsx
│   │   ├── TicketForm.jsx
│   │   ├── TicketDetailPanel.jsx
│   │   ├── TicketEditPanel.jsx
│   │   ├── StatusControl.jsx
│   │   ├── StatusBadge.jsx
│   │   ├── PriorityBadge.jsx
│   │   └── AssigneeDisplay.jsx
│   ├── comments/
│   │   ├── CommentList.jsx
│   │   ├── CommentItem.jsx
│   │   └── CommentForm.jsx
│   └── ui/
│       ├── Button.jsx
│       ├── Input.jsx
│       ├── TextArea.jsx
│       ├── Select.jsx
│       ├── ErrorAlert.jsx
│       ├── FormFieldError.jsx
│       ├── LoadingSpinner.jsx
│       └── EmptyState.jsx
├── services/
│   ├── apiClient.js
│   ├── ticketService.js
│   ├── commentService.js
│   └── userService.js
├── hooks/
│   └── useTickets.js          (optional: encapsulate list fetch + filter logic)
└── utils/
    ├── formatDate.js
    ├── parseValidationErrors.js
    └── downloadBlob.js
```

---

## Page-to-API Mapping

| Page / Action | API Endpoint | Notes |
|---------------|-------------|-------|
| List tickets | `GET /tickets` | Query params from filters |
| Create ticket | `POST /tickets` | Requires `X-User-Id` |
| View ticket | `GET /tickets/:id` | Includes comments |
| Edit ticket | `PATCH /tickets/:id` | Partial update |
| Change status | `PATCH /tickets/:id/status` | Separate from field edit |
| Add comment | `POST /tickets/:id/comments` | Requires `X-User-Id` |
| Export CSV | `GET /tickets/export` | Requires `X-User-Id`, blob response |
| Load users | `GET /users` | Assignee dropdown, user selector |
