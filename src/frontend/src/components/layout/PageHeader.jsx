import { Link } from 'react-router-dom';
import './PageHeader.css';

/**
 * Reusable page title block with optional back link, description, and action slot.
 * Keeps heading hierarchy and spacing consistent across all pages.
 */
function PageHeader({ title, description, backTo, backLabel = 'Back', actions }) {
  return (
    <header className="page-header">
      <div className="page-header__content">
        {backTo && (
          <Link to={backTo} className="page-header__back">
            &larr; {backLabel}
          </Link>
        )}
        <h1 className="page-header__title">{title}</h1>
        {description && <p className="page-header__description">{description}</p>}
      </div>
      {actions && <div className="page-header__actions">{actions}</div>}
    </header>
  );
}

export default PageHeader;
