import './Card.css';

function Card({ children, className = '', padding = 'md', ...props }) {
  const classes = ['ui-card', `ui-card--padding-${padding}`, className].filter(Boolean).join(' ');

  return (
    <div className={classes} {...props}>
      {children}
    </div>
  );
}

function CardHeader({ children, className = '' }) {
  return <div className={['ui-card__header', className].filter(Boolean).join(' ')}>{children}</div>;
}

function CardBody({ children, className = '' }) {
  return <div className={['ui-card__body', className].filter(Boolean).join(' ')}>{children}</div>;
}

function CardFooter({ children, className = '' }) {
  return <div className={['ui-card__footer', className].filter(Boolean).join(' ')}>{children}</div>;
}

Card.Header = CardHeader;
Card.Body = CardBody;
Card.Footer = CardFooter;

export default Card;
