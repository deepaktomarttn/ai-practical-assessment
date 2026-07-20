import { formatDateTime } from '../../utils/formatDate';
import './CommentItem.css';

function CommentItem({ comment }) {
  return (
    <article className="comment-item">
      <header className="comment-item__header">
        <span className="comment-item__author">{comment.createdBy?.name ?? 'Unknown'}</span>
        <time className="comment-item__date" dateTime={comment.createdAt}>
          {formatDateTime(comment.createdAt)}
        </time>
      </header>
      <p className="comment-item__message">{comment.message}</p>
    </article>
  );
}

export default CommentItem;
