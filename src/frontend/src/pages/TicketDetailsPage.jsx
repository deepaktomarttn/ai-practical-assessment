import { useParams } from 'react-router-dom';

function TicketDetailsPage() {
  const { ticketId } = useParams();

  return (
    <section className="page">
      <h1>Ticket Details</h1>
      <p>Details for ticket #{ticketId} will appear here.</p>
    </section>
  );
}

export default TicketDetailsPage;
