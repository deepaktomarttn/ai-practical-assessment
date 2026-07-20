import { NavLink, Outlet } from 'react-router-dom';
import '../styles/layout.css';

function AppLayout() {
  return (
    <div className="app-layout">
      <header className="app-header">
        <NavLink to="/dashboard" className="app-header__brand">
          Support Tickets
        </NavLink>
        <nav className="app-header__nav">
          <NavLink
            to="/dashboard"
            className={({ isActive }) =>
              isActive ? 'nav-link nav-link--active' : 'nav-link'
            }
          >
            Dashboard
          </NavLink>
          <NavLink
            to="/tickets"
            className={({ isActive }) =>
              isActive ? 'nav-link nav-link--active' : 'nav-link'
            }
          >
            Tickets
          </NavLink>
          <NavLink
            to="/tickets/new"
            className={({ isActive }) =>
              isActive ? 'nav-link nav-link--active' : 'nav-link'
            }
          >
            Create Ticket
          </NavLink>
        </nav>
      </header>
      <main className="app-main">
        <Outlet />
      </main>
    </div>
  );
}

export default AppLayout;
