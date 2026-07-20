import './PageContainer.css';

/**
 * Shared page wrapper used by every route.
 * Provides consistent spacing, width constraints, and vertical rhythm
 * so individual pages only supply header and body content.
 */
function PageContainer({ children, className = '' }) {
  const classes = ['page-container', className].filter(Boolean).join(' ');

  return <section className={classes}>{children}</section>;
}

export default PageContainer;
