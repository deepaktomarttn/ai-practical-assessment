import { Link } from 'react-router-dom';
import PageHeader from '../components/layout/PageHeader';
import { ROUTES } from '../routes/routes';

function CreateTicketPage() {
  return (
    <section className="page">
      <PageHeader
        title="Create Ticket"
        description="Submit a new support ticket."
        backTo={ROUTES.TICKETS}
        backLabel="Back to Tickets"
      />
      <div className="placeholder-card">
        <p>New ticket form will appear here.</p>
        <Link to={ROUTES.TICKETS} className="btn btn--secondary">
          Cancel
        </Link>
      </div>
    </section>
  );
}

export default CreateTicketPage;
