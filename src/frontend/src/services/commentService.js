/**
 * Comment API service.
 *
 * Future methods:
 * - listComments(ticketId)
 * - addComment(ticketId, payload)
 */
import apiClient from './apiClient';

const commentService = {
  client: apiClient,
};

export default commentService;
