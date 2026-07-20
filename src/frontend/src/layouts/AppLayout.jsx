import { Outlet } from 'react-router-dom';
import Navigation from '../components/layout/Navigation';
import '../styles/layout.css';

/**
 * Application shell shared by all authenticated-style pages.
 * Renders the top navigation and a main content area via React Router's Outlet.
 */
function AppLayout() {
  return (
    <div className="app-layout">
      <Navigation />
      <main className="app-main" id="main-content">
        <div className="app-main__inner">
          <Outlet />
        </div>
      </main>
    </div>
  );
}

export default AppLayout;
