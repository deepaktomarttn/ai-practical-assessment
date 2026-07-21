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
 * @property {string} [title]
 * @property {string} [status]
 * @property {string} [priority]
 * @property {number} [assignedToId]
 * @property {boolean} [unassigned]
 * @property {number} [createdById]
 * @property {string} [createdFrom]
 * @property {string} [createdTo]
 * @property {string} [sort]
 * @property {string} [order]
 */

/**
 * @typedef {Object} TicketDetail
 * @property {number} id
 * @property {string} title
 * @property {string} description
 * @property {string} priority
 * @property {string} status
 * @property {UserSummary|null} assignee
 * @property {UserSummary} createdBy
 * @property {string} createdAt
 * @property {string} updatedAt
 * @property {Array} comments
 */

/**
 * @typedef {Object} TicketCreatePayload
 * @property {string} title
 * @property {string} description
 * @property {string} priority
 * @property {number|null} [assignedToId]
 */

/**
 * @typedef {Object} TicketUpdatePayload
 * @property {string} title
 * @property {string} description
 * @property {string} priority
 * @property {number|null} assignedToId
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

  /**
   * Create a new support ticket.
   *
   * @param {TicketCreatePayload} payload
   * @returns {Promise<TicketDetail>}
   */
  async createTicket(payload) {
    const response = await apiClient.post('/tickets', payload);
    return response.data;
  },

  /**
   * Fetch a single ticket with comments.
   *
   * @param {number|string} ticketId
   * @returns {Promise<TicketDetail>}
   */
  async getTicket(ticketId) {
    const response = await apiClient.get(`/tickets/${ticketId}`);
    return response.data;
  },

  /**
   * Update ticket fields.
   *
   * @param {number|string} ticketId
   * @param {TicketUpdatePayload} payload
   * @returns {Promise<TicketDetail>}
   */
  async updateTicket(ticketId, payload) {
    const response = await apiClient.patch(`/tickets/${ticketId}`, payload);
    return response.data;
  },

  /**
   * Change ticket status via the state machine.
   *
   * @param {number|string} ticketId
   * @param {string} status
   * @returns {Promise<TicketDetail>}
   */
  async changeTicketStatus(ticketId, status) {
    const response = await apiClient.patch(`/tickets/${ticketId}/status`, { status });
    return response.data;
  },

  /**
   * Export tickets created by the current user as a CSV file.
   *
   * @returns {Promise<import('axios').AxiosResponse<Blob>>}
   */
  async exportTicketsCsv() {
    return apiClient.get('/tickets/export', { responseType: 'blob' });
  },
};

export default ticketService;
