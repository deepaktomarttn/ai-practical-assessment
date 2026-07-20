import { Link } from 'react-router-dom';
import PageContainer from '../components/layout/PageContainer';
import PageHeader from '../components/layout/PageHeader';
import { ROUTES } from '../routes/routes';

function TicketsPage() {
  return (
    <PageContainer>
      <PageHeader
        title="Tickets"
        description="Browse, search, and filter support tickets."
        actions={
          <Link to={ROUTES.CREATE_TICKET} className="btn btn--primary">
            Create Ticket
          </Link>
        }
      />
      <div className="page-container__body">
        <div className="placeholder-card">
          <p>Ticket list and search filters will appear here.</p>
        </div>
      </div>
    </PageContainer>
  );
}

export default TicketsPage;
