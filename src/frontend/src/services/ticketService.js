import apiClient from './apiClient';

/**
 * @typedef {Object} UserSummary
 * @property {number} id
 * @property {string} name
 * @property {string} email
 * @property {string} role
 */

/**
 * @typedef {Object} TicketSummary
 * @property {number} id
 * @property {string} title
 * @property {string} priority
 * @property {string} status
 * @property {UserSummary|null} assignee
 * @property {UserSummary} createdBy
 * @property {string} createdAt
 * @property {string} updatedAt
 */

/**
 * @typedef {Object} TicketListParams
 * @property {string} [q]
 * @property {string} [status]
 * @property {string} [priority]
 * @property {number} [assignedToId]
 * @property {boolean} [unassigned]
 * @property {number} [createdById]
 * @property {string} [sort]
 * @property {string} [order]
 */

const ticketService = {
  /**
   * Fetch tickets matching optional search and filter criteria.
   *
   * @param {TicketListParams} [params]
   * @returns {Promise<TicketSummary[]>}
   */
  async listTickets(params = {}) {
    const response = await apiClient.get('/tickets', { params });
    return response.data;
  },
};

export default ticketService;
