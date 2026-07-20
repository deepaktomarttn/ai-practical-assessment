import Card from '../ui/Card';
import { EmptyState } from '../ui';
import CommentItem from './CommentItem';
import './CommentList.css';

function CommentList({ comments }) {
  return (
    <Card className="comment-list">
      <Card.Header>
        <h2 className="comment-list__title">Comments</h2>
      </Card.Header>
      <Card.Body>
        {comments.length === 0 ? (
          <EmptyState
            title="No comments yet"
            message="There are no comments on this ticket."
          />
        ) : (
          <ul className="comment-list__items">
            {comments.map((comment) => (
              <li key={comment.id}>
                <CommentItem comment={comment} />
              </li>
            ))}
          </ul>
        )}
      </Card.Body>
    </Card>
  );
}

export default CommentList;
