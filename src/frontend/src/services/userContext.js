/**
 * Lightweight store for the active user ID used in the X-User-Id header.
 * A React provider can update this when user selection is implemented.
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
