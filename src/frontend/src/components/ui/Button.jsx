import { Link } from 'react-router-dom';
import './Button.css';

const VARIANT_CLASS = {
  primary: 'ui-button--primary',
  secondary: 'ui-button--secondary',
  danger: 'ui-button--danger',
  ghost: 'ui-button--ghost',
};

const SIZE_CLASS = {
  sm: 'ui-button--sm',
  md: 'ui-button--md',
  lg: 'ui-button--lg',
};

function Button({
  children,
  variant = 'primary',
  size = 'md',
  type = 'button',
  className = '',
  isLoading = false,
  disabled = false,
  to,
  block = false,
  ...props
}) {
  const classes = [
    'ui-button',
    VARIANT_CLASS[variant] || VARIANT_CLASS.primary,
    SIZE_CLASS[size] || SIZE_CLASS.md,
    block ? 'ui-button--block' : '',
    isLoading ? 'ui-button--loading' : '',
    className,
  ]
    .filter(Boolean)
    .join(' ');

  const content = (
    <>
      {isLoading && <span className="ui-button__spinner" aria-hidden="true" />}
      <span className={isLoading ? 'ui-button__label ui-button__label--hidden' : 'ui-button__label'}>
        {children}
      </span>
    </>
  );

  if (to) {
    if (disabled || isLoading) {
      return (
        <span
          className={classes}
          aria-disabled="true"
          aria-busy={isLoading || undefined}
        >
          {content}
        </span>
      );
    }

    return (
      <Link to={to} className={classes} {...props}>
        {content}
      </Link>
    );
  }

  return (
    <button
      type={type}
      className={classes}
      disabled={disabled || isLoading}
      aria-busy={isLoading || undefined}
      {...props}
    >
      {content}
    </button>
  );
}

export default Button;
