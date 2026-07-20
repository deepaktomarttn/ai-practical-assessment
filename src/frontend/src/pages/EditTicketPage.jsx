import { useParams } from 'react-router-dom';
import PageContainer from '../components/layout/PageContainer';
import PageHeader from '../components/layout/PageHeader';
import { ROUTES, ticketDetailsPath } from '../routes/routes';

function EditTicketPage() {
  const { ticketId } = useParams();

  return (
    <PageContainer>
      <PageHeader
        title={`Edit Ticket #${ticketId}`}
        description="Update ticket fields such as title, description, priority, and assignee."
        backTo={ticketDetailsPath(ticketId)}
        backLabel="Back to Ticket"
      />
      <div className="page-container__body">
        <div className="placeholder-card">
          <p>Ticket edit form will appear here.</p>
        </div>
      </div>
    </PageContainer>
  );
}

export default EditTicketPage;
