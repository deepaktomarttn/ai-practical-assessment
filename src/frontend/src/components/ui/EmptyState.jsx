import './EmptyState.css';

function EmptyState({ title, message, action, className = '', panel = false }) {
  const classes = [
    'ui-empty-state',
    panel ? 'ui-empty-state--panel' : '',
    className,
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <div className={classes}>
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
