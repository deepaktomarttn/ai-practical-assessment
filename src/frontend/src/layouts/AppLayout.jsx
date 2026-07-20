import { Outlet } from 'react-router-dom';
import Navigation from '../components/layout/Navigation';
import '../styles/layout.css';

function AppLayout() {
  return (
    <div className="app-layout">
      <Navigation />
      <main className="app-main">
        <Outlet />
      </main>
    </div>
  );
}

export default AppLayout;
