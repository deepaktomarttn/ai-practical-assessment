import { TICKET_PRIORITIES } from '../constants/ticket';

const TITLE_MAX_LENGTH = 255;

/**
 * Validate ticket form values before submission.
 *
 * @param {{ title: string, description: string, priority: string, assignedToId: string }} values
 * @returns {Record<string, string>}
 */
export function validateTicketForm(values) {
  const errors = {};
  const title = values.title?.trim() ?? '';
  const description = values.description?.trim() ?? '';
  const priority = values.priority?.trim() ?? '';

  if (!title) {
    errors.title = 'Title is required.';
  } else if (title.length > TITLE_MAX_LENGTH) {
    errors.title = `Title must be ${TITLE_MAX_LENGTH} characters or fewer.`;
  }

  if (!description) {
    errors.description = 'Description is required.';
  }

  if (!priority) {
    errors.priority = 'Priority is required.';
  } else if (!TICKET_PRIORITIES.includes(priority)) {
    errors.priority = 'Select a valid priority.';
  }

  return errors;
}

/**
 * Build the API payload from form values.
 *
 * @param {{ title: string, description: string, priority: string, assignedToId: string }} values
 * @returns {{ title: string, description: string, priority: string, assignedToId?: number|null }}
 */
export function toTicketCreatePayload(values) {
  const payload = {
    title: values.title.trim(),
    description: values.description.trim(),
    priority: values.priority,
  };

  // Omit assignee when empty; backend treats missing field as unassigned on create.
  if (values.assignedToId) {
    payload.assignedToId = Number(values.assignedToId);
  }

  return payload;
}

/**
 * Map a ticket detail response to form values.
 *
 * @param {import('../services/ticketService').TicketDetail} ticket
 * @returns {{ title: string, description: string, priority: string, assignedToId: string }}
 */
export function ticketToFormValues(ticket) {
  return {
    title: ticket.title ?? '',
    description: ticket.description ?? '',
    priority: ticket.priority ?? '',
    assignedToId: ticket.assignee?.id ? String(ticket.assignee.id) : '',
  };
}

/**
 * Build the API payload for updating a ticket.
 *
 * @param {{ title: string, description: string, priority: string, assignedToId: string }} values
 * @returns {{ title: string, description: string, priority: string, assignedToId: number|null }}
 */
export function toTicketUpdatePayload(values) {
  return {
    title: values.title.trim(),
    description: values.description.trim(),
    priority: values.priority,
    // Send null (not omit) to clear assignee — backend checks model_fields_set.
    assignedToId: values.assignedToId ? Number(values.assignedToId) : null,
  };
}
