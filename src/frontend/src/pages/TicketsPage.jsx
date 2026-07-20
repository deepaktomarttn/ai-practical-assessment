import { Link } from 'react-router-dom';
import PageHeader from '../components/layout/PageHeader';
import { ROUTES } from '../routes/routes';

function TicketsPage() {
  return (
    <section className="page">
      <PageHeader
        title="Tickets"
        description="Browse, search, and filter support tickets."
        actions={
          <Link to={ROUTES.CREATE_TICKET} className="btn btn--primary">
            Create Ticket
          </Link>
        }
      />
      <div className="placeholder-card">
        <p>Ticket list and search filters will appear here.</p>
      </div>
    </section>
  );
}

export default TicketsPage;
