import { Link } from 'react-router-dom';
import PageContainer from '../components/layout/PageContainer';
import PageHeader from '../components/layout/PageHeader';
import { ROUTES } from '../routes/routes';

function CreateTicketPage() {
  return (
    <PageContainer>
      <PageHeader
        title="Create Ticket"
        description="Submit a new support ticket."
        backTo={ROUTES.TICKETS}
        backLabel="Back to Tickets"
      />
      <div className="page-container__body">
        <div className="placeholder-card">
          <p>New ticket form will appear here.</p>
          <Link to={ROUTES.TICKETS} className="btn btn--secondary">
            Cancel
          </Link>
        </div>
      </div>
    </PageContainer>
  );
}

export default CreateTicketPage;
