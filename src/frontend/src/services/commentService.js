import apiClient from './apiClient';

/**
 * @typedef {Object} UserSummary
 * @property {number} id
 * @property {string} name
 * @property {string} email
 * @property {string} role
 */

/**
 * @typedef {Object} Comment
 * @property {number} id
 * @property {number} ticketId
 * @property {string} message
 * @property {UserSummary} createdBy
 * @property {string} createdAt
 */

const commentService = {
  /**
   * Fetch all comments for a ticket in chronological order.
   *
   * @param {number|string} ticketId
   * @returns {Promise<Comment[]>}
   */
  async listComments(ticketId) {
    const response = await apiClient.get(`/tickets/${ticketId}/comments`);
    return response.data;
  },

  /**
   * Add a comment to a ticket.
   *
   * @param {number|string} ticketId
   * @param {{ message: string }} payload
   * @returns {Promise<Comment>}
   */
  async addComment(ticketId, payload) {
    const response = await apiClient.post(`/tickets/${ticketId}/comments`, payload);
    return response.data;
  },
};

export default commentService;
