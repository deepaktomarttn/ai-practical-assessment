import './SuccessMessage.css';

function SuccessMessage({
  title = 'Success',
  message,
  onDismiss,
  className = '',
}) {
  if (!message) {
    return null;
  }

  return (
    <div className={['ui-success-message', className].filter(Boolean).join(' ')} role="status">
      <div className="ui-success-message__content">
        <strong className="ui-success-message__title">{title}</strong>
        <p className="ui-success-message__text">{message}</p>
      </div>
      {onDismiss && (
        <button
          type="button"
          className="ui-success-message__dismiss"
          onClick={onDismiss}
          aria-label="Dismiss notification"
        >
          ×
        </button>
      )}
    </div>
  );
}

export default SuccessMessage;
