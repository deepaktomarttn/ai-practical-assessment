/**
 * Frontend mirror of backend status_machine.py.
 * Keep STATUS_TRANSITIONS in sync when adding or removing allowed transitions.
 */

/** @typedef {{ target: string, label: string }} StatusTransition */

/** @type {Record<string, StatusTransition[]>} */
export const STATUS_TRANSITIONS = {
  Open: [
    { target: 'In Progress', label: 'Start Progress' },
    { target: 'Cancelled', label: 'Cancel' },
  ],
  'In Progress': [
    { target: 'Resolved', label: 'Resolve' },
    { target: 'Cancelled', label: 'Cancel' },
  ],
  Resolved: [
    { target: 'Closed', label: 'Close' },
  ],
  Closed: [],
  Cancelled: [],
};

const TERMINAL_STATUSES = new Set(['Closed', 'Cancelled']);

/**
 * Return valid next statuses for the current ticket status.
 *
 * @param {string} currentStatus
 * @returns {StatusTransition[]}
 */
export function getAvailableTransitions(currentStatus) {
  return STATUS_TRANSITIONS[currentStatus] ?? [];
}

/**
 * @param {string} status
 * @returns {boolean}
 */
export function isTerminalStatus(status) {
  return TERMINAL_STATUSES.has(status);
}
