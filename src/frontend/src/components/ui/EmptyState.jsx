import './EmptyState.css';

function EmptyState({ title, message, action, className = '' }) {
  return (
    <div className={['ui-empty-state', className].filter(Boolean).join(' ')}>
      <div className="ui-empty-state__icon" aria-hidden="true">
        ∅
      </div>
      {title && <h3 className="ui-empty-state__title">{title}</h3>}
      {message && <p className="ui-empty-state__message">{message}</p>}
      {action && <div className="ui-empty-state__action">{action}</div>}
    </div>
  );
}

export default EmptyState;
