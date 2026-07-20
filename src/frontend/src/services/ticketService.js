/**
 * Ticket API service.
 *
 * Future methods:
 * - listTickets(params)
 * - getTicket(ticketId)
 * - createTicket(payload)
 * - updateTicket(ticketId, payload)
 * - changeTicketStatus(ticketId, status)
 * - exportTicketsCsv()
 */
import apiClient from './apiClient';

const ticketService = {
  client: apiClient,
};

export default ticketService;
