# API Contract — Support Ticket Management System

REST API for the Support Ticket Management System. Designed for consumption by a React frontend via Axios.

**Base URL:** `/api/v1`

**Content type:** `application/json` (except CSV export)

**Date format:** ISO 8601 UTC — `2026-07-20T18:30:00Z`

---

## Conventions

### Naming

JSON request and response bodies use **camelCase** field names. The FastAPI backend maps these to snake_case internally via Pydantic field aliases.

### Current User Context

Core scope has no authentication. The current user is identified by a request header:

```
X-User-Id: 1
```

This header is **required** on endpoints that create records or scope data to a user (create ticket, add comment, CSV export). It must reference a valid seeded user ID.

### Shared Types

#### `UserSummary`

Embedded wherever a user is referenced.

```json
{
  "id": 1,
  "name": "Alice Agent",
  "email": "alice@example.com",
  "role": "agent"
}
```

#### `Comment`

```json
{
  "id": 10,
  "ticketId": 5,
  "message": "Investigating the issue now.",
  "createdBy": { "id": 1, "name": "Alice Agent", "email": "alice@example.com", "role": "agent" },
  "createdAt": "2026-07-20T18:35:00Z"
}
```

#### `TicketSummary`

Returned in list/search results. Omits `description` to keep payloads small.

```json
{
  "id": 5,
  "title": "Login page not loading",
  "priority": "High",
  "status": "Open",
  "assignee": { "id": 2, "name": "Bob Admin", "email": "bob@example.com", "role": "admin" },
  "createdBy": { "id": 1, "name": "Alice Agent", "email": "alice@example.com", "role": "agent" },
  "createdAt": "2026-07-20T18:30:00Z",
  "updatedAt": "2026-07-20T18:30:00Z"
}
```

`assignee` is `null` when the ticket is unassigned.

#### `TicketDetail`

Extends the ticket with `description` and embedded `comments`.

```json
{
  "id": 5,
  "title": "Login page not loading",
  "description": "Users report a blank page after submitting credentials.",
  "priority": "High",
  "status": "Open",
  "assignee": null,
  "createdBy": { "id": 1, "name": "Alice Agent", "email": "alice@example.com", "role": "agent" },
  "createdAt": "2026-07-20T18:30:00Z",
  "updatedAt": "2026-07-20T18:30:00Z",
  "comments": []
}
```

### Enumerations

| Field      | Allowed Values                                      |
|------------|-----------------------------------------------------|
| `priority` | `Low`, `Medium`, `High`, `Critical`                 |
| `status`   | `Open`, `In Progress`, `Resolved`, `Closed`, `Cancelled` |
| `role`     | `agent`, `admin`                                    |

### Error Response Format

All errors return a JSON body with a `detail` field.

**Single error (business rule or not found):**

```json
{
  "detail": "Invalid status transition from 'Open' to 'Resolved'."
}
```

**Validation error (422):**

```json
{
  "detail": [
    {
      "loc": ["body", "title"],
      "msg": "String should have at least 1 character",
      "type": "string_too_short"
    }
  ]
}
```

### Common HTTP Status Codes

| Code | Meaning | When Used |
|------|---------|-----------|
| `200` | OK | Successful GET, PATCH |
| `201` | Created | Successful POST |
| `400` | Bad Request | Malformed request or missing required header |
| `404` | Not Found | Ticket, comment, or user does not exist |
| `409` | Conflict | Invalid status transition |
| `422` | Unprocessable Entity | Validation failure (Pydantic) |
| `500` | Internal Server Error | Unexpected server error |

---

## Endpoints Overview

| Method | Route | Purpose |
|--------|-------|---------|
| `GET` | `/health` | Health check |
| `GET` | `/users` | List seeded users |
| `POST` | `/tickets` | Create a ticket |
| `GET` | `/tickets` | List and search tickets |
| `GET` | `/tickets/export` | Export self-generated tickets as CSV |
| `GET` | `/tickets/{ticketId}` | Get ticket detail |
| `PATCH` | `/tickets/{ticketId}` | Update ticket fields |
| `PATCH` | `/tickets/{ticketId}/status` | Change ticket status |
| `POST` | `/tickets/{ticketId}/comments` | Add a comment |

> **Route ordering note:** `/tickets/export` must be registered before `/tickets/{ticketId}` so `export` is not interpreted as a ticket ID.

---

## Users

### List Users

| | |
|---|---|
| **Method** | `GET` |
| **Route** | `/api/v1/users` |
| **Purpose** | Return all seeded users. Used by the frontend for assignee dropdowns and current-user selection. |

#### Request

No request body. No required headers.

#### Query Parameters

None.

#### Response `200 OK`

```json
[
  {
    "id": 1,
    "name": "Alice Agent",
    "email": "alice@example.com",
    "role": "agent"
  },
  {
    "id": 2,
    "name": "Bob Admin",
    "email": "bob@example.com",
    "role": "admin"
  }
]
```

#### Validation Rules

None.

#### Error Responses

| Status | Condition | `detail` |
|--------|-----------|----------|
| `500` | Server error | `"Internal server error"` |

---

## Tickets

### Create Ticket

| | |
|---|---|
| **Method** | `POST` |
| **Route** | `/api/v1/tickets` |
| **Purpose** | Create a new support ticket. Status defaults to `Open`. Creator is set from the current user header. |

#### Request Headers

| Header | Required | Description |
|--------|----------|-------------|
| `X-User-Id` | Yes | ID of the user creating the ticket |

#### Request Body

```json
{
  "title": "Login page not loading",
  "description": "Users report a blank page after submitting credentials.",
  "priority": "High",
  "assignedToId": 2
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `title` | string | Yes | Short summary; non-empty after trimming |
| `description` | string | Yes | Full description; non-empty after trimming |
| `priority` | string | Yes | One of `Low`, `Medium`, `High`, `Critical` |
| `assignedToId` | integer \| null | No | User ID to assign; omit or `null` for unassigned |

Fields **not accepted** on create: `status`, `createdBy`, `createdAt`, `updatedAt`.

#### Response `201 Created`

Returns a `TicketDetail` with an empty `comments` array.

```json
{
  "id": 5,
  "title": "Login page not loading",
  "description": "Users report a blank page after submitting credentials.",
  "priority": "High",
  "status": "Open",
  "assignee": { "id": 2, "name": "Bob Admin", "email": "bob@example.com", "role": "admin" },
  "createdBy": { "id": 1, "name": "Alice Agent", "email": "alice@example.com", "role": "agent" },
  "createdAt": "2026-07-20T18:30:00Z",
  "updatedAt": "2026-07-20T18:30:00Z",
  "comments": []
}
```

#### Validation Rules

- `title` — required, non-empty after trim
- `description` — required, non-empty after trim
- `priority` — required, must be a valid enum value
- `assignedToId` — if provided, must reference an existing user
- `X-User-Id` header — required, must reference an existing user
- `status` must not appear in the request body (rejected if present)

#### Error Responses

| Status | Condition | `detail` |
|--------|-----------|----------|
| `400` | Missing `X-User-Id` header | `"X-User-Id header is required"` |
| `404` | `X-User-Id` or `assignedToId` references non-existent user | `"User with id {id} not found"` |
| `422` | Missing or invalid field values | Pydantic validation array |
| `500` | Server error | `"Internal server error"` |

---

### List / Search Tickets

| | |
|---|---|
| **Method** | `GET` |
| **Route** | `/api/v1/tickets` |
| **Purpose** | Return tickets matching optional search and filter criteria. Used by the ticket list view. |

#### Request

No request body. No required headers.

#### Query Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `q` | string | No | Keyword search against `title` and `description` (case-insensitive) |
| `status` | string | No | Filter by status enum value |
| `priority` | string | No | Filter by priority enum value |
| `assignedToId` | integer | No | Filter by assignee user ID |
| `unassigned` | boolean | No | If `true`, return only tickets with no assignee |
| `createdById` | integer | No | Filter by creator user ID |
| `sort` | string | No | Sort field: `createdAt` (default), `updatedAt`, `priority`, `status` |
| `order` | string | No | Sort direction: `desc` (default) or `asc` |

Multiple filters are combined with **AND** logic.

#### Response `200 OK`

```json
[
  {
    "id": 5,
    "title": "Login page not loading",
    "priority": "High",
    "status": "Open",
    "assignee": null,
    "createdBy": { "id": 1, "name": "Alice Agent", "email": "alice@example.com", "role": "agent" },
    "createdAt": "2026-07-20T18:30:00Z",
    "updatedAt": "2026-07-20T18:30:00Z"
  }
]
```

Returns an empty array `[]` when no tickets match.

#### Validation Rules

- `status` — if provided, must be a valid status enum value
- `priority` — if provided, must be a valid priority enum value
- `assignedToId` — if provided, must be a positive integer
- `createdById` — if provided, must be a positive integer
- `sort` — if provided, must be one of: `createdAt`, `updatedAt`, `priority`, `status`
- `order` — if provided, must be `asc` or `desc`
- `unassigned` and `assignedToId` must not be used together

#### Error Responses

| Status | Condition | `detail` |
|--------|-----------|----------|
| `422` | Invalid query parameter value | Pydantic validation array |
| `500` | Server error | `"Internal server error"` |

---

### Get Ticket Detail

| | |
|---|---|
| **Method** | `GET` |
| **Route** | `/api/v1/tickets/{ticketId}` |
| **Purpose** | Return full ticket details including comment history. |

#### Path Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `ticketId` | integer | Ticket ID |

#### Response `200 OK`

Returns a `TicketDetail`. Comments are ordered by `createdAt` ascending (oldest first).

```json
{
  "id": 5,
  "title": "Login page not loading",
  "description": "Users report a blank page after submitting credentials.",
  "priority": "High",
  "status": "In Progress",
  "assignee": { "id": 2, "name": "Bob Admin", "email": "bob@example.com", "role": "admin" },
  "createdBy": { "id": 1, "name": "Alice Agent", "email": "alice@example.com", "role": "agent" },
  "createdAt": "2026-07-20T18:30:00Z",
  "updatedAt": "2026-07-20T18:45:00Z",
  "comments": [
    {
      "id": 10,
      "ticketId": 5,
      "message": "Investigating the issue now.",
      "createdBy": { "id": 2, "name": "Bob Admin", "email": "bob@example.com", "role": "admin" },
      "createdAt": "2026-07-20T18:40:00Z"
    }
  ]
}
```

#### Validation Rules

- `ticketId` must be a positive integer

#### Error Responses

| Status | Condition | `detail` |
|--------|-----------|----------|
| `404` | Ticket not found | `"Ticket with id {ticketId} not found"` |
| `422` | Invalid `ticketId` format | Pydantic validation array |
| `500` | Server error | `"Internal server error"` |

---

### Update Ticket

| | |
|---|---|
| **Method** | `PATCH` |
| **Route** | `/api/v1/tickets/{ticketId}` |
| **Purpose** | Update one or more ticket fields. Does **not** change status — use the status endpoint for that. |

#### Path Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `ticketId` | integer | Ticket ID |

#### Request Body

All fields are optional. At least one field must be provided.

```json
{
  "title": "Updated title",
  "description": "Updated description with more detail.",
  "priority": "Critical",
  "assignedToId": null
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `title` | string | No | Updated title; non-empty after trimming |
| `description` | string | No | Updated description; non-empty after trimming |
| `priority` | string | No | Updated priority enum value |
| `assignedToId` | integer \| null | No | Reassign ticket; `null` to unassign |

Fields **not accepted** on update: `status`, `createdBy`, `createdAt`, `updatedAt`.

#### Response `200 OK`

Returns the updated `TicketDetail` (with comments).

#### Validation Rules

- At least one of `title`, `description`, `priority`, `assignedToId` must be present
- `title` — if provided, non-empty after trim
- `description` — if provided, non-empty after trim
- `priority` — if provided, must be a valid enum value
- `assignedToId` — if provided (including `null`), `null` unassigns; integer must reference an existing user
- `status` must not appear in the request body (rejected if present)
- `updatedAt` is set automatically by the backend

#### Error Responses

| Status | Condition | `detail` |
|--------|-----------|----------|
| `404` | Ticket not found | `"Ticket with id {ticketId} not found"` |
| `404` | `assignedToId` references non-existent user | `"User with id {id} not found"` |
| `422` | No fields provided or invalid values | Pydantic validation array |
| `500` | Server error | `"Internal server error"` |

---

### Change Ticket Status

| | |
|---|---|
| **Method** | `PATCH` |
| **Route** | `/api/v1/tickets/{ticketId}/status` |
| **Purpose** | Transition a ticket to a new status via the enforced state machine. |

#### Path Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `ticketId` | integer | Ticket ID |

#### Request Body

```json
{
  "status": "In Progress"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `status` | string | Yes | Target status enum value |

#### Allowed Transitions

| From | To |
|------|----|
| `Open` | `In Progress` |
| `Open` | `Cancelled` |
| `In Progress` | `Resolved` |
| `In Progress` | `Cancelled` |
| `Resolved` | `Closed` |

All other transitions are **invalid** and must be rejected.

#### Response `200 OK`

Returns the updated `TicketDetail`.

```json
{
  "id": 5,
  "title": "Login page not loading",
  "description": "Users report a blank page after submitting credentials.",
  "priority": "High",
  "status": "In Progress",
  "assignee": { "id": 2, "name": "Bob Admin", "email": "bob@example.com", "role": "admin" },
  "createdBy": { "id": 1, "name": "Alice Agent", "email": "alice@example.com", "role": "agent" },
  "createdAt": "2026-07-20T18:30:00Z",
  "updatedAt": "2026-07-20T18:50:00Z",
  "comments": []
}
```

#### Validation Rules

- `status` — required, must be a valid status enum value
- Transition from current status to requested status must be allowed (see table above)
- Transitions from terminal states (`Closed`, `Cancelled`) are always rejected
- `updatedAt` is set automatically by the backend

#### Error Responses

| Status | Condition | `detail` |
|--------|-----------|----------|
| `404` | Ticket not found | `"Ticket with id {ticketId} not found"` |
| `409` | Invalid transition | `"Invalid status transition from '{current}' to '{requested}'."` |
| `422` | Missing or invalid `status` value | Pydantic validation array |
| `500` | Server error | `"Internal server error"` |

---

### Export Self-Generated Tickets (CSV)

| | |
|---|---|
| **Method** | `GET` |
| **Route** | `/api/v1/tickets/export` |
| **Purpose** | Download a CSV file of all tickets created by the current user. |

#### Request Headers

| Header | Required | Description |
|--------|----------|-------------|
| `X-User-Id` | Yes | ID of the user whose created tickets are exported |

#### Query Parameters

None.

#### Response `200 OK`

**Content-Type:** `text/csv`

**Content-Disposition:** `attachment; filename="tickets-export.csv"`

#### CSV Columns

| Column | Source |
|--------|--------|
| `id` | Ticket ID |
| `title` | Ticket title |
| `description` | Ticket description |
| `priority` | Ticket priority |
| `status` | Ticket status |
| `assigneeName` | Assignee name, or empty if unassigned |
| `assigneeEmail` | Assignee email, or empty if unassigned |
| `createdAt` | ISO 8601 timestamp |
| `updatedAt` | ISO 8601 timestamp |

#### Example CSV

```csv
id,title,description,priority,status,assigneeName,assigneeEmail,createdAt,updatedAt
5,Login page not loading,Users report a blank page.,High,Open,,,2026-07-20T18:30:00Z,2026-07-20T18:30:00Z
```

Returns a CSV with headers only (no data rows) when the user has no self-generated tickets.

#### Validation Rules

- `X-User-Id` header — required, must reference an existing user
- Only tickets where `createdBy.id` matches `X-User-Id` are included
- Tickets assigned to the user but created by others are **excluded**

#### Error Responses

| Status | Condition | `detail` |
|--------|-----------|----------|
| `400` | Missing `X-User-Id` header | `"X-User-Id header is required"` |
| `404` | User not found | `"User with id {id} not found"` |
| `500` | Server error | `"Internal server error"` |

---

## Comments

### Add Comment

| | |
|---|---|
| **Method** | `POST` |
| **Route** | `/api/v1/tickets/{ticketId}/comments` |
| **Purpose** | Add a comment to an existing ticket. |

#### Path Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `ticketId` | integer | Ticket ID |

#### Request Headers

| Header | Required | Description |
|--------|----------|-------------|
| `X-User-Id` | Yes | ID of the user posting the comment |

#### Request Body

```json
{
  "message": "Investigating the issue now."
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `message` | string | Yes | Comment text; non-empty after trimming |

#### Response `201 Created`

```json
{
  "id": 10,
  "ticketId": 5,
  "message": "Investigating the issue now.",
  "createdBy": { "id": 2, "name": "Bob Admin", "email": "bob@example.com", "role": "admin" },
  "createdAt": "2026-07-20T18:40:00Z"
}
```

#### Validation Rules

- `message` — required, non-empty after trim
- `ticketId` — must reference an existing ticket
- `X-User-Id` header — required, must reference an existing user

#### Error Responses

| Status | Condition | `detail` |
|--------|-----------|----------|
| `400` | Missing `X-User-Id` header | `"X-User-Id header is required"` |
| `404` | Ticket not found | `"Ticket with id {ticketId} not found"` |
| `404` | User not found | `"User with id {id} not found"` |
| `422` | Missing or empty `message` | Pydantic validation array |
| `500` | Server error | `"Internal server error"` |

---

## Health Check

### Health Check

| | |
|---|---|
| **Method** | `GET` |
| **Route** | `/api/v1/health` |
| **Purpose** | Verify the API is running. Useful for startup checks and monitoring. |

#### Response `200 OK`

```json
{
  "status": "ok"
}
```

#### Error Responses

| Status | Condition | `detail` |
|--------|-----------|----------|
| `500` | Server error | `"Internal server error"` |

---

## Design Decisions

### 1. Separate status endpoint

Status changes use `PATCH /tickets/{id}/status` instead of the general update endpoint. This keeps the state machine logic isolated, returns `409 Conflict` for invalid transitions (distinct from `422` validation errors), and makes integration tests straightforward.

### 2. `PATCH` for partial updates

Ticket field updates use `PATCH` (not `PUT`) because clients send only the fields they change. This matches typical React form patterns.

### 3. `TicketSummary` vs `TicketDetail`

The list endpoint returns a lighter payload without `description` or `comments`. The detail endpoint returns the full object. This avoids over-fetching on the list view.

### 4. Embedded user objects

`assignee` and `createdBy` are returned as `UserSummary` objects, not raw IDs. This eliminates extra round-trips from the React frontend.

### 5. `X-User-Id` header for current user

Without authentication in core scope, a header identifies the acting user for create, comment, and export operations. The frontend sets this from the selected user in the UI. This can be replaced by JWT claims when authentication is added as a stretch goal.

### 6. Search via query parameters

Search and filtering are handled by `GET /tickets` query parameters rather than a separate `POST /tickets/search` endpoint. This keeps the API RESTful, cacheable, and easy to use with Axios `params`.

### 7. CSV export as a dedicated route

`GET /tickets/export` is registered before `GET /tickets/{ticketId}` to avoid route conflicts. It returns `text/csv` with a `Content-Disposition` header for browser download.

### 8. camelCase JSON

Field names use camelCase in JSON to align with JavaScript/React conventions. FastAPI Pydantic models use `Field(alias="camelCase")` or `model_config = ConfigDict(populate_by_name=True)` to accept both forms if needed.

### 9. No ticket or comment deletion

Core scope does not include delete endpoints. Comments are immutable. This simplifies the API surface and matches the acceptance criteria.

### 10. Consistent error contract

All errors use FastAPI's standard `detail` field. The React frontend can inspect `error.response.data.detail` uniformly — whether it is a string (business rule) or an array (validation errors).

---

## Axios Usage Examples

### Create a ticket

```javascript
const response = await axios.post('/api/v1/tickets', {
  title: 'Login page not loading',
  description: 'Users report a blank page.',
  priority: 'High',
  assignedToId: 2,
}, {
  headers: { 'X-User-Id': currentUserId },
});
```

### Search tickets

```javascript
const response = await axios.get('/api/v1/tickets', {
  params: { q: 'login', status: 'Open', priority: 'High' },
});
```

### Change status

```javascript
const response = await axios.patch(`/api/v1/tickets/${ticketId}/status`, {
  status: 'In Progress',
});
```

### Export CSV

```javascript
const response = await axios.get('/api/v1/tickets/export', {
  headers: { 'X-User-Id': currentUserId },
  responseType: 'blob',
});
const url = window.URL.createObjectURL(new Blob([response.data]));
const link = document.createElement('a');
link.href = url;
link.setAttribute('download', 'tickets-export.csv');
link.click();
```

### Handle validation errors

```javascript
try {
  await axios.post('/api/v1/tickets', payload, { headers });
} catch (error) {
  if (error.response?.status === 422) {
    const errors = error.response.data.detail;
    // errors is an array of { loc, msg, type }
  } else if (error.response?.status === 409) {
    const message = error.response.data.detail;
    // business rule violation (e.g. invalid status transition)
  }
}
```
