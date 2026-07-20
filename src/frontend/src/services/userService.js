import apiClient from './apiClient';

/**
 * @typedef {Object} UserSummary
 * @property {number} id
 * @property {string} name
 * @property {string} email
 * @property {string} role
 */

const userService = {
  /**
   * Fetch all seeded users for assignee dropdowns.
   *
   * @returns {Promise<UserSummary[]>}
   */
  async listUsers() {
    const response = await apiClient.get('/users');
    return response.data;
  },
};

export default userService;
