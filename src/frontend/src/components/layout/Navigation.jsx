import { NavLink } from 'react-router-dom';
import { ROUTES } from '../../routes/routes';
import './Navigation.css';

const NAV_ITEMS = [
  { to: ROUTES.DASHBOARD, label: 'Dashboard', end: false },
  { to: ROUTES.TICKETS, label: 'Tickets', end: true },
  { to: ROUTES.CREATE_TICKET, label: 'Create Ticket', end: false },
];

/**
 * Top navigation bar with brand, primary links, and reserved action slots.
 * Highlights the active route and collapses gracefully on smaller screens.
 */
function Navigation() {
  return (
    <header className="app-header">
      <NavLink to={ROUTES.DASHBOARD} className="app-header__brand">
        Support Tickets
      </NavLink>

      <nav className="app-header__nav" aria-label="Main navigation">
        {NAV_ITEMS.map(({ to, label, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              isActive ? 'nav-link nav-link--active' : 'nav-link'
            }
          >
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="app-header__actions">
        <span className="app-header__placeholder" title="User context coming soon">
          User
        </span>
        <button
          type="button"
          className="app-header__placeholder-btn"
          disabled
          title="Export coming soon"
        >
          Export CSV
        </button>
      </div>
    </header>
  );
}

export default Navigation;
