import { useParams } from 'react-router-dom';
import PageHeader from '../components/layout/PageHeader';
import { ROUTES } from '../routes/routes';

function TicketDetailsPage() {
  const { ticketId } = useParams();

  return (
    <section className="page">
      <PageHeader
        title={`Ticket #${ticketId}`}
        description="View ticket details, update fields, change status, and add comments."
        backTo={ROUTES.TICKETS}
        backLabel="Back to Tickets"
      />
      <div className="placeholder-card">
        <p>Ticket detail, status controls, and comments will appear here.</p>
      </div>
    </section>
  );
}

export default TicketDetailsPage;
