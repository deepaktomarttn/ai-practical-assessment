import { EMPTY_TICKET_FILTERS } from '../constants/ticket';

/**
 * @typedef {typeof EMPTY_TICKET_FILTERS} TicketFilters
 */

/**
 * @param {TicketFilters} filters
 * @returns {boolean}
 */
export function hasActiveFilters(filters) {
  return Boolean(
    filters.title?.trim()
    || filters.priority
    || filters.status
    || filters.assignedToId
    || filters.createdById
    || filters.createdFrom
    || filters.createdTo,
  );
}

/**
 * Convert UI filter state to API query parameters.
 *
 * @param {TicketFilters} filters
 * @returns {import('../services/ticketService').TicketListParams}
 */
export function toTicketListParams(filters) {
  /** @type {import('../services/ticketService').TicketListParams} */
  const params = {};

  const title = filters.title?.trim();
  if (title) {
    // UI search field maps to API ``title`` (title-only). Use ``q`` for keyword search.
    params.title = title;
  }

  if (filters.priority) {
    params.priority = filters.priority;
  }

  if (filters.status) {
    params.status = filters.status;
  }

  if (filters.assignedToId === 'unassigned') {
    // Sentinel value from TicketFilters dropdown — not a real user ID.
    params.unassigned = true;
  } else if (filters.assignedToId) {
    params.assignedToId = Number(filters.assignedToId);
  }

  if (filters.createdById) {
    params.createdById = Number(filters.createdById);
  }

  if (filters.createdFrom) {
    params.createdFrom = filters.createdFrom;
  }

  if (filters.createdTo) {
    params.createdTo = filters.createdTo;
  }

  return params;
}
