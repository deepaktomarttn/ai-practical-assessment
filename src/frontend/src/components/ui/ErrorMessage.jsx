import './ErrorMessage.css';

function ErrorMessage({
  title = 'Something went wrong',
  message,
  onDismiss,
  className = '',
}) {
  if (!message) {
    return null;
  }

  return (
    <div className={['ui-error-message', className].filter(Boolean).join(' ')} role="alert">
      <div className="ui-error-message__content">
        <strong className="ui-error-message__title">{title}</strong>
        <p className="ui-error-message__text">{message}</p>
      </div>
      {onDismiss && (
        <button
          type="button"
          className="ui-error-message__dismiss"
          onClick={onDismiss}
          aria-label="Dismiss error"
        >
          ×
        </button>
      )}
    </div>
  );
}

export default ErrorMessage;
