export const ROUTES = {
  HOME: '/',
  DASHBOARD: '/dashboard',
  TICKETS: '/tickets',
  CREATE_TICKET: '/tickets/new',
  TICKET_DETAILS: '/tickets/:ticketId',
};

export function ticketDetailsPath(ticketId) {
  return `/tickets/${ticketId}`;
}
