import { Link, useParams } from 'react-router-dom';
import PageContainer from '../components/layout/PageContainer';
import PageHeader from '../components/layout/PageHeader';
import { ROUTES, ticketEditPath } from '../routes/routes';

function TicketDetailsPage() {
  const { ticketId } = useParams();

  return (
    <PageContainer>
      <PageHeader
        title={`Ticket #${ticketId}`}
        description="View ticket details, change status, and add comments."
        backTo={ROUTES.TICKETS}
        backLabel="Back to Tickets"
        actions={
          <Link to={ticketEditPath(ticketId)} className="btn btn--secondary">
            Edit Ticket
          </Link>
        }
      />
      <div className="page-container__body">
        <div className="placeholder-card">
          <p>Ticket detail, status controls, and comments will appear here.</p>
        </div>
      </div>
    </PageContainer>
  );
}

export default TicketDetailsPage;
