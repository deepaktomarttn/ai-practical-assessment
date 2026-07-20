import { useEffect, useState } from 'react';
import { Link, useLocation, useParams } from 'react-router-dom';
import PageContainer from '../components/layout/PageContainer';
import PageHeader from '../components/layout/PageHeader';
import { SuccessMessage } from '../components/ui';
import { ROUTES, ticketEditPath } from '../routes/routes';
import './TicketDetailsPage.css';

function TicketDetailsPage() {
  const { ticketId } = useParams();
  const location = useLocation();
  const [successMessage, setSuccessMessage] = useState(
    location.state?.successMessage ?? null,
  );

  useEffect(() => {
    if (location.state?.successMessage) {
      window.history.replaceState({}, document.title);
    }
  }, [location.state]);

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
      <div className="page-container__body ticket-details-page__body">
        {successMessage && (
          <SuccessMessage
            title="Ticket created"
            message={successMessage}
            onDismiss={() => setSuccessMessage(null)}
          />
        )}
        <div className="placeholder-card">
          <p>Ticket detail, status controls, and comments will appear here.</p>
        </div>
      </div>
    </PageContainer>
  );
}

export default TicketDetailsPage;
