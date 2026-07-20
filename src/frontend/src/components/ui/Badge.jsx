import './Badge.css';

const VARIANT_CLASS = {
  default: 'ui-badge--default',
  primary: 'ui-badge--primary',
  success: 'ui-badge--success',
  warning: 'ui-badge--warning',
  danger: 'ui-badge--danger',
  muted: 'ui-badge--muted',
};

function Badge({ children, variant = 'default', className = '' }) {
  const classes = [
    'ui-badge',
    VARIANT_CLASS[variant] || VARIANT_CLASS.default,
    className,
  ]
    .filter(Boolean)
    .join(' ');

  return <span className={classes}>{children}</span>;
}

export default Badge;
