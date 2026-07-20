import { Navigate, Route, Routes } from 'react-router-dom';
import AppLayout from '../layouts/AppLayout';
import CreateTicketPage from '../pages/CreateTicketPage';
import DashboardPage from '../pages/DashboardPage';
import EditTicketPage from '../pages/EditTicketPage';
import NotFoundPage from '../pages/NotFoundPage';
import TicketDetailsPage from '../pages/TicketDetailsPage';
import TicketsPage from '../pages/TicketsPage';
import { ROUTES } from './routes';

function AppRoutes() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<Navigate to={ROUTES.DASHBOARD} replace />} />
        <Route path={ROUTES.DASHBOARD} element={<DashboardPage />} />
        <Route path={ROUTES.TICKETS} element={<TicketsPage />} />
        <Route path={ROUTES.CREATE_TICKET} element={<CreateTicketPage />} />
        <Route path={ROUTES.EDIT_TICKET} element={<EditTicketPage />} />
        <Route path={ROUTES.TICKET_DETAILS} element={<TicketDetailsPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}

export default AppRoutes;
