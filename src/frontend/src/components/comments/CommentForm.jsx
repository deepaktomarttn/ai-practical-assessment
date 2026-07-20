import { useEffect, useState } from 'react';
import commentService from '../../services/commentService';
import { getCurrentUserId, setCurrentUserId } from '../../services/userContext';
import userService from '../../services/userService';
import { toCommentPayload, validateCommentMessage } from '../../utils/validateComment';
import { Button, ErrorMessage, TextArea } from '../ui';
import './CommentForm.css';

function CommentForm({ ticketId, onSuccess, disabled = false }) {
  const [message, setMessage] = useState('');
  const [fieldError, setFieldError] = useState(null);
  const [submitError, setSubmitError] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    const ensureUserContext = async () => {
      if (getCurrentUserId()) {
        return;
      }

      try {
        const users = await userService.listUsers();
        if (users.length > 0) {
          setCurrentUserId(users[0].id);
        }
      } catch {
        // Submit handler will surface a user-context error if needed.
      }
    };

    ensureUserContext();
  }, []);

  const handleChange = (event) => {
    setMessage(event.target.value);

    if (fieldError) {
      setFieldError(null);
    }

    if (submitError) {
      setSubmitError(null);
    }
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    const validationError = validateCommentMessage(message);
    if (validationError) {
      setFieldError(validationError);
      setSubmitError(null);
      return;
    }

    if (!getCurrentUserId()) {
      setSubmitError('A current user is required to add a comment.');
      return;
    }

    setIsSubmitting(true);
    setFieldError(null);
    setSubmitError(null);

    try {
      await commentService.addComment(ticketId, toCommentPayload(message));
      setMessage('');
      onSuccess?.();
    } catch (err) {
      if (err.fieldErrors?.message) {
        setFieldError(err.fieldErrors.message);
        setSubmitError(err.message);
      } else {
        setSubmitError(err.message || 'Failed to add comment. Please try again.');
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <form className="comment-form" onSubmit={handleSubmit} noValidate>
      <h3 className="comment-form__title">Add Comment</h3>

      {submitError && (
        <ErrorMessage title="Unable to add comment" message={submitError} />
      )}

      <TextArea
        name="message"
        label="Message"
        value={message}
        onChange={handleChange}
        error={fieldError}
        required
        disabled={disabled || isSubmitting}
        placeholder="Write your comment..."
        rows={4}
      />

      <div className="comment-form__actions">
        <Button
          type="submit"
          variant="primary"
          isLoading={isSubmitting}
          disabled={disabled}
        >
          Add Comment
        </Button>
      </div>
    </form>
  );
}

export default CommentForm;
