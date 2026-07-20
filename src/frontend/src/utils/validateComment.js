/**
 * Validate a comment message before submission.
 *
 * @param {string} message
 * @returns {string|null}
 */
export function validateCommentMessage(message) {
  const trimmed = message?.trim() ?? '';

  if (!trimmed) {
    return 'Comment message is required.';
  }

  return null;
}

/**
 * @param {string} message
 * @returns {{ message: string }}
 */
export function toCommentPayload(message) {
  return { message: message.trim() };
}
