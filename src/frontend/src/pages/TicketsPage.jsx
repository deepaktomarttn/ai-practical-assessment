import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import PageContainer from '../components/layout/PageContainer';
import PageHeader from '../components/layout/PageHeader';
import TicketList from '../components/tickets/TicketList';
import { Button, EmptyState, ErrorMessage, LoadingSpinner } from '../components/ui';
import { ROUTES } from '../routes/routes';
import ticketService from '../services/ticketService';
import './TicketsPage.css';

function TicketsPage() {
  const navigate = useNavigate();
  const [tickets, setTickets] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadTickets = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const data = await ticketService.listTickets();
      setTickets(data);
    } catch (err) {
      setTickets([]);
      setError(err.message || 'Failed to load tickets. Please try again.');
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    loadTickets();
  }, [loadTickets]);

  const renderContent = () => {
    if (isLoading) {
      return (
        <div className="tickets-page__state">
          <LoadingSpinner size="lg" label="Loading tickets..." />
        </div>
      );
    }

    if (error) {
      return (
        <div className="tickets-page__state">
          <ErrorMessage
            title="Unable to load tickets"
            message={error}
          />
          <Button variant="secondary" onClick={loadTickets}>
            Try again
          </Button>
        </div>
      );
    }

    if (tickets.length === 0) {
      return (
        <EmptyState
          title="No tickets yet"
          message="Create your first support ticket to get started."
          action={
            <Button
              variant="primary"
              onClick={() => navigate(ROUTES.CREATE_TICKET)}
            >
              Create Ticket
            </Button>
          }
        />
      );
    }

    return <TicketList tickets={tickets} />;
  };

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
      <div className="page-container__body tickets-page__body">
        {renderContent()}
      </div>
    </PageContainer>
  );
}

export default TicketsPage;
