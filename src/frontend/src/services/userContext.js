/**
 * Lightweight store for the active user ID sent as the X-User-Id header.
 *
 * Assessment scope has no real auth — several pages bootstrap this from the
 * first seeded user (CreateTicket, ExportButton, CommentForm, Dashboard).
 * Replace with a UserProvider / selector when multi-user UI is implemented.
 */

let currentUserId = null;

export function getCurrentUserId() {
  return currentUserId;
}

export function setCurrentUserId(userId) {
  currentUserId = userId == null ? null : String(userId);
}

export function clearCurrentUserId() {
  currentUserId = null;
}
