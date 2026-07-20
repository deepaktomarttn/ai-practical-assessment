import './LoadingSpinner.css';

const SIZE_CLASS = {
  sm: 'ui-spinner--sm',
  md: 'ui-spinner--md',
  lg: 'ui-spinner--lg',
};

function LoadingSpinner({ size = 'md', label = 'Loading', className = '' }) {
  const classes = ['ui-spinner', SIZE_CLASS[size] || SIZE_CLASS.md, className]
    .filter(Boolean)
    .join(' ');

  return (
    <div className={classes} role="status" aria-live="polite">
      <span className="ui-spinner__circle" aria-hidden="true" />
      <span className="ui-spinner__label">{label}</span>
    </div>
  );
}

export default LoadingSpinner;
