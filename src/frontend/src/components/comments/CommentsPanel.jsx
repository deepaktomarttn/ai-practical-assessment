import { useCallback, useEffect, useState } from 'react';
import commentService from '../../services/commentService';
import Card from '../ui/Card';
import { Button, EmptyState, ErrorMessage, LoadingSpinner } from '../ui';
import CommentForm from './CommentForm';
import CommentItem from './CommentItem';
import './CommentsPanel.css';

/**
 * Comment list + add form. Shows embedded comments from ticket detail initially,
 * then re-fetches from the API after a new comment is added for authoritative order.
 */
function CommentsPanel({ ticketId, initialComments = [], onCommentsUpdated }) {
  const [comments, setComments] = useState(initialComments);
  const [isLoading, setIsLoading] = useState(false);
  const [loadError, setLoadError] = useState(null);

  useEffect(() => {
    setComments(initialComments);
  }, [initialComments]);

  const refreshComments = useCallback(async () => {
    setIsLoading(true);
    setLoadError(null);

    try {
      const data = await commentService.listComments(ticketId);
      setComments(data);
      onCommentsUpdated?.(data);
    } catch (err) {
      setLoadError(err.message || 'Failed to load comments. Please try again.');
    } finally {
      setIsLoading(false);
    }
  }, [ticketId, onCommentsUpdated]);

  const renderComments = () => {
    if (isLoading) {
      return (
        <div className="comments-panel__state">
          <LoadingSpinner label="Loading comments..." centered />
        </div>
      );
    }

    if (loadError) {
      return (
        <div className="comments-panel__state">
          <ErrorMessage title="Unable to load comments" message={loadError} />
          <Button variant="secondary" onClick={refreshComments}>
            Try again
          </Button>
        </div>
      );
    }

    if (comments.length === 0) {
      return (
        <EmptyState
          title="No comments yet"
          message="Be the first to add a comment on this ticket."
        />
      );
    }

    return (
      <ul className="comments-panel__items">
        {comments.map((comment) => (
          <li key={comment.id}>
            <CommentItem comment={comment} />
          </li>
        ))}
      </ul>
    );
  };

  return (
    <Card className="comments-panel">
      <Card.Header>
        <h2 className="comments-panel__title">Comments</h2>
      </Card.Header>
      <Card.Body>
        {renderComments()}
        <CommentForm
          ticketId={ticketId}
          onSuccess={refreshComments}
          disabled={isLoading}
        />
      </Card.Body>
    </Card>
  );
}

export default CommentsPanel;
