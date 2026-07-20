export const ROUTES = {
  HOME: '/',
  DASHBOARD: '/dashboard',
  TICKETS: '/tickets',
  CREATE_TICKET: '/tickets/new',
  TICKET_DETAILS: '/tickets/:ticketId',
  EDIT_TICKET: '/tickets/:ticketId/edit',
};

export function ticketDetailsPath(ticketId) {
  return `/tickets/${ticketId}`;
}

export function ticketEditPath(ticketId) {
  return `/tickets/${ticketId}/edit`;
}
