# Frontend Development Prompt History

This document records the frontend feature-development prompts used during the Support Ticket Management System project, after initial scaffolding and configuration (`ai-prompts/implementation.md`, Prompts 4–5). It covers the evolution from placeholder pages through a complete React client integrated with the FastAPI backend.

Prior work established the Vite + React project, `AppLayout`, React Router, placeholder pages, basic Axios client, and global CSS design tokens. UI design artifacts live in `ui-flow.md`; API conventions in `api-contract.md`.

---

## Prompt 1

### Objective
Scaffold the React frontend with Vite, establish folder structure, and configure initial routing with placeholder pages — no business logic.

### Prompt
```
Create the initial React frontend inside src/frontend using Vite.

Install and configure:

- React
- React Router
- Axios

Organize the project into:

src/
    assets/
    components/
    layouts/
    pages/
    routes/
    services/
    hooks/
    styles/
    utils/

Configure routing with placeholder pages for:

- Dashboard
- Tickets
- Ticket Details
- Create Ticket

Do not implement business logic.

Explain the folder structure.
```

### AI Response Summary
- Created `package.json` with React 18, Vite 5, React Router 6, and Axios.
- Scaffolded feature-oriented folders under `src/frontend/src/`.
- Implemented `AppLayout`, `AppRoutes`, and placeholder pages: Dashboard, Tickets, Ticket Details, Create Ticket, and Not Found.
- Added basic Axios client in `services/apiClient.js` and Vite dev proxy (`/api` → `http://127.0.0.1:8000`).
- Added `styles/global.css` and `styles/layout.css` with CSS variables; verified production build.

### What Was Accepted
- Vite + React (not Create React App).
- Route map: `/dashboard`, `/tickets`, `/tickets/new`, `/tickets/:ticketId`.
- `layouts/` for app shell; `pages/` for route components; `services/` for HTTP.
- Plain CSS (no UI framework).
- `VITE_API_BASE_URL=/api/v1` environment variable.

### What Was Modified
- Root route `/` redirects to `/dashboard` (not directly to `/tickets` as in `ui-flow.md`), because the prompt explicitly requested a Dashboard page.
- Navigation initially lived inside `AppLayout` rather than a separate component (refined in Prompt 2).

### Challenges Encountered
- None significant; scaffolding completed in a single pass with a passing build.

### Outcome
Established the React frontend project with working routing, layout shell, and build tooling. The app could be started with `npm run dev` and navigate between placeholder pages.

---

## Prompt 2

### Objective
Configure the frontend application with structured routing, layout components, navigation, Axios/API config, and global CSS — placeholder pages only, no API integration.

### Prompt
```
Configure the frontend application.

Implement:

- React Router
- Layout component
- Navigation
- Axios instance
- API configuration
- Global CSS

Create placeholder pages only.

No API integration yet.
```

### AI Response Summary
- Extracted `Navigation` and `PageHeader` into `components/layout/` with co-located CSS.
- Added `config/api.js` for centralized API settings (`baseURL`, `timeout`, headers).
- Enhanced `services/apiClient.js` with interceptors (stubbed for future `X-User-Id`).
- Added `routes/routes.js` for route path constants and `ticketDetailsPath()` / `ticketEditPath()` helpers.
- Refactored all placeholder pages to use `PageHeader` and placeholder cards; expanded global CSS with design tokens and `.btn` utility classes.
- Moved `BrowserRouter` to `App.jsx`; added disabled User/Export placeholders in the header.

### What Was Accepted
- `config/api.js` + `services/apiClient.js` separation (config vs. HTTP client).
- `components/layout/Navigation.jsx` and `layouts/AppLayout.jsx` split.
- `PageHeader` component with title, description, back link, and actions slot.
- `ROUTES` constants object for path management.
- Request/response interceptors on Axios (empty stubs, no API calls).

### What Was Modified
- Navigation structure from Prompt 1 was refactored into a dedicated component.
- Pages gained richer placeholder content (cards, buttons, back links) without business logic.
- Added `/tickets/:ticketId/edit` route and `EditTicketPage` placeholder (aligned with `ui-flow.md` edit flow).

### Challenges Encountered
- None significant.

### Outcome
Produced a well-structured frontend configuration layer ready for API integration. Route constants, Axios client, layout components, and CSS design tokens align with `ui-flow.md` and `api-contract.md` without coupling to the backend yet.

---

## Prompt 3

### Objective
Configure communication between the React frontend and FastAPI backend with a production-ready API layer — no feature-specific API calls yet.

### Prompt
```
Configure communication between the React frontend and the FastAPI backend.

Implement:

* Axios instance
* Base API configuration
* Request timeout
* Default headers
* Error interceptor
* Response interceptor

Read the backend URL from environment variables.

Create reusable API service modules.

Do not implement feature-specific API calls yet.

Explain how the API layer is organized.
```

### AI Response Summary
- Enhanced `config/api.js` with parsing/validation for `VITE_API_BASE_URL` and `VITE_API_TIMEOUT`.
- Created `utils/apiError.js` with `parseApiError()`, `parseValidationErrors()`, and `ApiError` class.
- Created `services/userContext.js` lightweight store for `X-User-Id` header.
- Wired request interceptor to attach `X-User-Id` when `setCurrentUserId()` is called.
- Wired response interceptor to normalize FastAPI errors into `ApiError`.
- Created stub service modules: `ticketService.js`, `userService.js`, `commentService.js`, and barrel `services/index.js`.
- Updated `.env.example` with documented env vars.

### What Was Accepted
- Config vs. client separation (`config/api.js` reads env; `apiClient.js` owns HTTP behavior).
- Centralized error normalization (422 field errors, string `detail`, network/timeout messages).
- Domain service module pattern (one module per entity, shared `apiClient`).
- `userContext.js` as interim substitute for full `UserProvider` / user selector.

### What Was Modified
- Basic `apiClient.js` from Prompt 2 was expanded with full interceptor logic and error utilities.
- Stub services document planned methods via JSDoc comments for future feature work.

### Challenges Encountered
- None at implementation time; `GET /api/v1/users` backend route was not yet wired when assignee dropdowns were later needed (addressed during Create Ticket implementation).

### Outcome
Established a reusable API infrastructure layer. Pages can catch `ApiError` with `status`, `message`, and `fieldErrors` instead of parsing raw Axios responses. Feature pages added API methods incrementally on top of this foundation.

---

## Prompt 4

### Objective
Create a reusable UI component library with plain CSS — no page-specific logic.

### Prompt
```
Create reusable React components for the application.

Include:

* Button
* Input
* TextArea
* Select
* Card
* Badge
* Modal
* Loading Spinner
* Empty State
* Error Message
* Confirmation Dialog

Requirements:

* Use functional components.
* Keep styling simple with plain CSS.
* Components should be reusable throughout the application.

Do not implement page-specific logic.
```

### AI Response Summary
- Created 11 functional components under `components/ui/` with co-located CSS.
- Shared `FormField.css` for Input, TextArea, and Select (label, error, hint, focus, ARIA).
- `Button` supports variants (`primary`, `secondary`, `danger`, `ghost`), sizes, and `isLoading`.
- `Modal` handles Escape/backdrop close, body scroll lock, and ARIA dialog attributes.
- `ConfirmationDialog` composes Modal + Button for destructive confirmations.
- Barrel export via `components/ui/index.js`.
- Fixed broken `Card.jsx` function declaration and missing CSS files from an interrupted first pass.

### What Was Accepted
- Plain CSS with design tokens from `styles/global.css`.
- Form controls share `FormField.css` for consistent styling.
- Functional components only; no external UI libraries.
- Barrel `index.js` for clean imports.

### What Was Modified
- `Input.jsx` import path corrected from `'../ui/FormField.css'` to `'./FormField.css'`.
- Several CSS files failed to write on first attempt and were completed in a follow-up turn.
- `Card.jsx` was repaired after a corrupted edit left a broken function signature.

### Challenges Encountered
- Partial write failures left missing CSS files and a broken `Card.jsx`, blocking the production build until fixed.
- Duplicate user message for the same prompt required reconciling incomplete work.

### Outcome
Established a reusable UI primitive layer used across all feature pages. Components provide consistent loading, empty, error, and form patterns without embedding page logic.

---

## Prompt 5

### Objective
Implement the Ticket List page with API integration, responsive display, and loading/empty/error states.

### Prompt
```
Implement the Ticket List page.

Requirements:

* Fetch tickets from the backend.

* Display tickets in a responsive table or card layout.

* Show:

  * Title
  * Priority
  * Status
  * Assigned User
  * Created Date

* Show loading state.

* Show empty state.

* Show error state.

Clicking a ticket should navigate to the Ticket Details page.
```

### AI Response Summary
- Implemented `ticketService.listTickets(params)` calling `GET /api/v1/tickets`.
- Created `TicketList`, `TicketRow`, `StatusBadge`, and `PriorityBadge` components.
- Responsive layout: table on ≥768px, stacked card rows on mobile.
- `TicketsPage` fetches on mount with loading spinner, error banner + retry, and contextual empty states.
- Row click (or Enter/Space) navigates to `/tickets/:ticketId` via `ticketDetailsPath()`.
- Added `utils/formatDate.js` for date display.

### What Was Accepted
- Table/card responsive pattern with `data-label` attributes for mobile.
- Badge colors aligned to `ui-flow.md` status/priority color table.
- `TicketRow` as clickable `<tr>` with keyboard accessibility.
- Separate empty messages for "no tickets" vs. filtered results (added in Prompt 11).

### What Was Modified
- Initial implementation showed only a generic empty state; filter-aware empty state added later with search/filter prompt.

### Challenges Encountered
- None significant for the initial list implementation.

### Outcome
First fully integrated feature page. Ticket list reads live data from the backend, handles all required UI states, and links to the detail page.

---

## Prompt 6

### Objective
Implement the Create Ticket page with form validation, API submission, success feedback, and redirect to ticket details.

### Prompt
```
Implement the Create Ticket page.

Requirements:

Create a form with:

* Title
* Description
* Priority
* Assigned User

Implement:

* Client-side validation
* API submission
* Success notification
* Error handling

After successful creation, redirect the user to the Ticket Details page.
```

### AI Response Summary
- Created reusable `TicketForm` component and `utils/validateTicketForm.js`.
- Implemented `ticketService.createTicket()` → `POST /api/v1/tickets`.
- Implemented `userService.listUsers()` → `GET /api/v1/users`; wired backend `GET /api/v1/users` route (required for assignee dropdown).
- Client validation: required fields, title max length, valid priority.
- Server 422 errors mapped to inline field errors via `ApiError.fieldErrors`.
- On success, redirects to detail page with `successMessage` in navigation state.
- Added `SuccessMessage` UI component; `TicketDetailsPage` displays post-create notification.
- Auto-sets `X-User-Id` from first seeded user when no user context exists (interim until user selector).

### What Was Accepted
- Shared `TicketForm` for create (and later edit).
- `toTicketCreatePayload()` omits `assignedToId` when unassigned.
- Success notification via React Router `location.state`.
- `constants/ticket.js` for `TICKET_PRIORITIES` and `EMPTY_TICKET_FORM`.

### What Was Modified
- Backend `GET /api/v1/users` route was added because the assignee dropdown required it and only the service method existed previously.
- Added `tests/backend/test_user_routes.py` (2 tests) for the new endpoint.

### Challenges Encountered
- Assignee dropdown required `GET /users`, which was documented in `api-contract.md` but not yet exposed as a route — frontend work triggered backend wiring.

### Outcome
Users can create tickets end-to-end. Form validation, API errors, and success redirect complete the create flow per acceptance criteria.

---

## Prompt 7

### Objective
Implement the Ticket Details page displaying full ticket metadata and embedded comments with appropriate loading/error states.

### Prompt
```
Implement the Ticket Details page.

Display:

* Ticket information
* Assigned user
* Created by
* Priority
* Status
* Created date
* Updated date

Display comments below the ticket information.

Handle loading, empty, and error states appropriately.
```

### AI Response Summary
- Implemented `ticketService.getTicket(ticketId)` → `GET /api/v1/tickets/{id}`.
- Created `TicketDetailPanel` with description and metadata grid.
- Created `AssigneeDisplay`, `CommentList`, and `CommentItem` components.
- `TicketDetailsPage` handles loading, 404 not-found, error + retry, and success message from create/edit redirects.
- Comments rendered chronologically from embedded `ticket.comments` array.
- Empty comment state via `EmptyState` inside comments card.

### What Was Accepted
- Detail panel uses `Card` with definition-list metadata layout.
- `formatDate` for dates; `formatDateTime` added for comment timestamps.
- 404 distinguished from generic errors with dedicated not-found empty state.
- Post-create `SuccessMessage` banner at top of page.

### What Was Modified
- Initial read-only `CommentList` was later replaced by `CommentsPanel` with add-comment support (Prompt 9).
- `StatusControl` added between detail panel and comments (Prompt 8).

### Challenges Encountered
- None significant.

### Outcome
Ticket detail view shows all required fields and comment history. Serves as the hub for status changes, comments, and navigation to edit.

---

## Prompt 8

### Objective
Implement the Edit Ticket page reusing the shared form, with validation, API update, and redirect back to details.

### Prompt
```
Implement the Edit Ticket page.

Allow users to update:

* Title
* Description
* Priority
* Assigned User

Populate the form with existing ticket data.

Validate inputs before submission.

Display success and error feedback.

Return to the Ticket Details page after a successful update.
```

### AI Response Summary
- Implemented `ticketService.updateTicket(ticketId, payload)` → `PATCH /api/v1/tickets/{id}`.
- Added `ticketToFormValues()` and `toTicketUpdatePayload()` (sends `assignedToId: null` to unassign).
- `EditTicketPage` loads ticket + users in parallel, populates `TicketForm`.
- Client validation reuses `validateTicketForm()`; server errors mapped to fields.
- On success, redirects to detail page with `successTitle` and `successMessage` in navigation state.
- `TicketForm` gained `submitErrorTitle` prop for create vs. edit error messages.

### What Was Accepted
- Reuse of `TicketForm` for both create and edit modes.
- Cancel returns to ticket detail without saving.
- Loading/error/not-found states mirror create page patterns.

### What Was Modified
- `TicketDetailsPage` updated to support generic `successTitle` from navigation state (not only "Ticket created").

### Challenges Encountered
- None significant.

### Outcome
Full ticket field editing works end-to-end. Status remains on the detail page via separate status endpoint, matching API design.

---

## Prompt 9

### Objective
Implement ticket status management on the detail page with transition rules mirrored from the backend state machine.

### Prompt
```
Implement ticket status management.

Requirements:

* Display available status transitions based on the current ticket status.
* Allow users to select a valid transition.
* Submit the status change to the backend.
* Display backend validation errors if an invalid transition is attempted.
* Refresh the ticket details after a successful status update.
```

### AI Response Summary
- Implemented `ticketService.changeTicketStatus(ticketId, status)` → `PATCH /api/v1/tickets/{id}/status`.
- Created `utils/statusTransitions.js` mirroring backend `status_machine.py` rules.
- Created `StatusControl` component: current status badge, transition dropdown, submit button.
- Friendly transition labels (e.g. "Start Progress", "Resolve", "Close").
- 409 Conflict errors shown via `ErrorMessage` banner; 422 mapped to field error.
- On success, updates parent ticket state from API response and shows success notification.

### What Was Accepted
- Frontend transition table matches backend: Open→In Progress/Cancelled; In Progress→Resolved/Cancelled; Resolved→Closed.
- Terminal states (Closed, Cancelled) show informational message, no controls.
- Status refresh via API response (no full page reload).

### What Was Modified
- None significant.

### Challenges Encountered
- None; backend state machine was already tested with 131 passing backend tests.

### Outcome
Status workflow is usable from the UI with defense-in-depth: frontend shows only valid transitions; backend enforces rules and returns 409 on violations.

---

## Prompt 10

### Objective
Implement ticket comments with display, add form, validation, and list refresh.

### Prompt
```
Implement ticket comments.

Requirements:

* Display existing comments in chronological order.
* Allow users to add new comments.
* Validate comment input.
* Refresh the comment list after a successful submission.
* Handle loading and error states.
```

### AI Response Summary
- Implemented `commentService.listComments()` and `commentService.addComment()`.
- Created `CommentForm` with `validateCommentMessage()` client validation.
- Created `CommentsPanel` combining comment list, loading/error states, and add form.
- On successful add, refreshes via `GET /tickets/{id}/comments` and updates parent ticket state.
- Replaced read-only `CommentList` on detail page with `CommentsPanel`.

### What Was Accepted
- Chronological order (oldest first) per API contract.
- `X-User-Id` required for POST; auto-defaults to first user like create flow.
- Comment list refresh after submit (not just append) to stay consistent with server.

### What Was Modified
- `CommentList` remains as a simpler read-only component; `CommentsPanel` is the interactive wrapper used on the detail page.

### Challenges Encountered
- None significant.

### Outcome
Users can view and add comments on ticket detail. Comment form validates input and handles API errors consistently with other forms.

---

## Prompt 11

### Objective
Implement ticket search and filtering on the list page with combined filters and live list updates.

### Prompt
```
Implement ticket search and filtering.

Support filtering by:

* Title
* Priority
* Status
* Assigned User
* Created User

Allow multiple filters to be combined.

Update the displayed ticket list without requiring a page refresh.
```

### AI Response Summary
- Created `TicketFilters` component with five filter controls.
- Created `utils/ticketFilters.js` with `toTicketListParams()`, `hasActiveFilters()`.
- Created `utils/useDebouncedValue.js` — 300ms debounce on title input.
- `TicketsPage` re-fetches on filter change; shows "Updating..." spinner during refresh while keeping list visible.
- Maps UI filters to API params: `title`, `priority`, `status`, `assignedToId`/`unassigned`, `createdById`.
- Contextual empty state: "No matching tickets" with clear-filters action vs. "No tickets yet".
- Responsive filter grid: 3 → 2 → 1 columns.

### What Was Accepted
- AND logic via backend query params (no client-side filtering).
- Debounced title to limit API calls while typing.
- `EMPTY_TICKET_FILTERS` and `TICKET_STATUSES` in `constants/ticket.js`.
- Initial load uses full-page spinner; subsequent filter changes use inline refresh indicator.

### What Was Modified
- None significant.

### Challenges Encountered
- None significant.

### Outcome
Ticket list supports live search and multi-filter queries aligned with backend `TicketListQueryParams`. No page reload required.

---

## Prompt 12

### Objective
Implement CSV export from the frontend header with file download and user feedback.

### Prompt
```
Implement CSV export from the frontend.

Requirements:

* Add an Export button.
* Call the backend CSV export endpoint.
* Download the generated CSV file.
* Display success or error feedback to the user.
```

### AI Response Summary
- Implemented `ticketService.exportTicketsCsv()` with `responseType: 'blob'`.
- Created `utils/downloadFile.js` for browser download and filename parsing from `Content-Disposition`.
- Created `ExportButton` component in navigation header replacing disabled placeholder.
- Enhanced `parseApiError()` to handle JSON error bodies returned with blob responses.
- Success/error feedback via dismissible banner; mobile-friendly fixed bottom positioning.

### What Was Accepted
- Export uses `X-User-Id` from `userContext` (exports only current user's created tickets).
- Blob download pattern with `URL.createObjectURL`.
- Async error parsing in response interceptor for blob error responses.

### What Was Modified
- Navigation CSS updated so export remains visible on mobile (removed prior `display: none` on actions at 480px; user placeholder hidden instead).

### Challenges Encountered
- API error responses with `responseType: 'blob'` return error `detail` as a Blob; required async JSON parsing in `parseApiError()`.

### Outcome
Users can export their self-generated tickets as CSV from the header. Download triggers automatically with clear success/error feedback.

---

## Prompt 13

### Objective
Review and refine the frontend UI for consistency, responsiveness, and polish — plain CSS only, no external libraries.

### Prompt
```
Review the frontend implementation.

Improve:

* Responsive layout
* Form spacing
* Typography
* Button consistency
* Loading indicators
* Empty states
* Error presentation

Keep styling clean and simple using plain CSS.

Avoid introducing external UI libraries.
```

### AI Response Summary
- Expanded CSS design tokens in `global.css` (typography scale, semantic colors, focus rings, shadows).
- Added shared `.page-state` class consolidating duplicate page-level loading/error containers.
- Enhanced `Button` with `to` prop for React Router links and `block` prop for mobile full-width actions.
- Replaced all legacy `.btn` class usage with unified `Button` component.
- `LoadingSpinner` gained `centered` prop; filter refresh shows inline spinner.
- `EmptyState` gained `panel` prop for card-style presentation.
- Improved form spacing, page header typography, responsive filter grid, and mobile form action stacking.
- Error/success messages use design tokens with bolder titles and improved line-height.
- Export feedback repositioned for mobile; navigation header remains usable on small screens.

### What Was Accepted
- No external UI libraries introduced.
- Plain CSS only with shared tokens.
- Unified button component across all pages.
- Removed redundant per-page state CSS files in favor of `.page-state`.

### What Was Modified
- `parseApiError()` made async to support blob error parsing (also benefits CSV export).
- `Button.jsx` supports `to` for navigation links with disabled/loading fallback to `<span>`.
- Global `.btn` classes removed from active page usage (tokens remain available but unused).

### Challenges Encountered
- `TicketFilters.css` was accidentally overwritten during refinement and had to be restored with full grid rules.

### Outcome
Frontend UI is visually consistent and responsive across all pages. Shared patterns for loading, empty, error, and form states reduce duplication and improve maintainability.

---

## Frontend Development Summary

The frontend evolved through three deliberate phases: **scaffolding & configuration**, **UI primitives & API infrastructure**, and **feature integration with polish**.

### Phase 1: Scaffolding & Configuration (Prompts 1–2)

| Deliverable | Status |
|-------------|--------|
| Vite + React 18 project | Complete |
| Folder structure (`pages/`, `components/`, `services/`, `layouts/`, `routes/`) | Complete |
| React Router with nested `AppLayout` | Complete |
| `Navigation`, `PageHeader`, `PageContainer` layout components | Complete |
| `ROUTES` constants and path helpers | Complete |
| Global CSS design tokens | Complete |
| Placeholder pages (Dashboard, Tickets, Create, Detail, Edit, 404) | Complete |

The application shell mirrors `ui-flow.md`: persistent header navigation, consistent page headers, and a single content area via `<Outlet />`.

### Phase 2: API Layer & UI Primitives (Prompts 3–4)

| Deliverable | Status |
|-------------|--------|
| Env-driven API config (`VITE_API_BASE_URL`, `VITE_API_TIMEOUT`) | Complete |
| Axios client with `X-User-Id` request interceptor | Complete |
| `ApiError` normalization (422, 409, 404, network) | Complete |
| Stub service modules (`ticket`, `user`, `comment`) | Complete → filled incrementally |
| 11 reusable UI components in `components/ui/` | Complete |
| Shared `FormField.css` for form controls | Complete |

This phase established the patterns every feature page follows: service module → page state → UI components → error handling.

### Phase 3: Feature Pages (Prompts 5–12)

| Feature | Key Components | API Endpoints Used |
|---------|----------------|-------------------|
| **Ticket List** | `TicketList`, `TicketRow`, `StatusBadge`, `PriorityBadge` | `GET /tickets` |
| **Create Ticket** | `TicketForm`, `SuccessMessage` | `POST /tickets`, `GET /users` |
| **Ticket Details** | `TicketDetailPanel`, `AssigneeDisplay` | `GET /tickets/{id}` |
| **Edit Ticket** | `TicketForm` (edit mode) | `GET /tickets/{id}`, `PATCH /tickets/{id}`, `GET /users` |
| **Status Management** | `StatusControl` | `PATCH /tickets/{id}/status` |
| **Comments** | `CommentsPanel`, `CommentForm`, `CommentItem` | `GET/POST /tickets/{id}/comments` |
| **Search & Filter** | `TicketFilters`, `useDebouncedValue` | `GET /tickets?title=&status=&...` |
| **CSV Export** | `ExportButton`, `downloadBlob` | `GET /tickets/export` (blob) |

Each feature page implements the same state pattern:
- **Loading** — `LoadingSpinner` in `.page-state` container
- **Error** — `ErrorMessage` with retry action
- **Empty** — `EmptyState` with contextual message and action
- **Success** — `SuccessMessage` via navigation state or inline banner

### Phase 4: UI Refinement (Prompt 13)

Consolidated styling into a coherent design system:
- Typography and spacing tokens used consistently
- Single `Button` component (including router links) replaces ad-hoc `.btn` classes
- Responsive layouts for header, filters, forms, tables, and ticket rows
- Improved error/success presentation with semantic color tokens

### Final Frontend Architecture

```
src/frontend/src/
├── config/api.js              # Env-based API settings
├── utils/
│   ├── apiError.js            # Error normalization
│   ├── validateTicketForm.js  # Form validation
│   ├── validateComment.js
│   ├── ticketFilters.js       # Filter → query param mapping
│   ├── statusTransitions.js   # Frontend state machine mirror
│   ├── formatDate.js
│   ├── downloadFile.js
│   └── useDebouncedValue.js
├── services/
│   ├── apiClient.js           # Axios + interceptors
│   ├── userContext.js         # X-User-Id store
│   ├── ticketService.js       # Full ticket API
│   ├── userService.js
│   └── commentService.js
├── components/
│   ├── ui/                    # 12 reusable primitives
│   ├── layout/                # Navigation, PageHeader, ExportButton
│   ├── tickets/               # Feature components
│   └── comments/
├── pages/                     # Route-level orchestration
├── routes/                    # AppRoutes + ROUTES constants
├── layouts/AppLayout.jsx
└── styles/global.css          # Design tokens + .page-state
```

### Integration with Backend

The frontend consumes the full backend API defined in `api-contract.md`:

| Concern | Frontend Approach |
|---------|-------------------|
| JSON field names | camelCase matches Pydantic `CamelModel` responses |
| Current user | `X-User-Id` header via `userContext.js` (interim; full user selector deferred) |
| Validation errors | `ApiError.fieldErrors` → inline form field errors |
| Status conflicts | 409 `detail` string → `ErrorMessage` banner |
| CSV download | Axios `responseType: 'blob'` + `downloadBlob()` |
| Dev proxy | Vite proxies `/api` → `http://127.0.0.1:8000` |

Production build passes (`npm run build`). All eight mandatory user-facing features from the requirements analysis are implemented in the React client with plain CSS and no external UI framework.

### Remaining / Deferred Items

| Item | Notes |
|------|-------|
| `UserProvider` + header user selector | Placeholder shown; `userContext` defaults to first seeded user |
| `ConfirmationDialog` usage | Component exists; not yet wired to a page flow |
| URL-synced filters | Optional per `ui-flow.md`; filters are local state only |
| Frontend tests (Vitest/RTL) | Not in scope; manual QA and backend tests provide coverage |
| Dashboard content | Page remains a placeholder |

The frontend is a complete client application integrated with the FastAPI backend, ready for end-to-end manual testing against seeded data (`database/seeds/seed.py`).
