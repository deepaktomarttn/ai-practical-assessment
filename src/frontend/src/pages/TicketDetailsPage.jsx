import { useCallback, useEffect, useState } from 'react';
import { Link, useLocation, useParams } from 'react-router-dom';
import CommentsPanel from '../components/comments/CommentsPanel';
import PageContainer from '../components/layout/PageContainer';
import PageHeader from '../components/layout/PageHeader';
import TicketDetailPanel from '../components/tickets/TicketDetailPanel';
import StatusControl from '../components/tickets/StatusControl';
import { Button, EmptyState, ErrorMessage, LoadingSpinner, SuccessMessage } from '../components/ui';
import { ROUTES, ticketEditPath } from '../routes/routes';
import ticketService from '../services/ticketService';
import './TicketDetailsPage.css';

function TicketDetailsPage() {
  const { ticketId } = useParams();
  const location = useLocation();
  const [ticket, setTicket] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isNotFound, setIsNotFound] = useState(false);
  const [error, setError] = useState(null);
  const [successMessage, setSuccessMessage] = useState(
    location.state?.successMessage ?? null,
  );
  const [successTitle, setSuccessTitle] = useState(
    location.state?.successTitle ?? 'Success',
  );

  const loadTicket = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    setIsNotFound(false);
    setTicket(null);

    try {
      const data = await ticketService.getTicket(ticketId);
      setTicket(data);
    } catch (err) {
      if (err.status === 404) {
        setIsNotFound(true);
      } else {
        setError(err.message || 'Failed to load ticket. Please try again.');
      }
    } finally {
      setIsLoading(false);
    }
  }, [ticketId]);

  useEffect(() => {
    loadTicket();
  }, [loadTicket]);

  useEffect(() => {
    if (location.state?.successMessage) {
      window.history.replaceState({}, document.title);
    }
  }, [location.state]);

  const renderContent = () => {
    if (isLoading) {
      return (
        <div className="ticket-details-page__state">
          <LoadingSpinner size="lg" label="Loading ticket..." />
        </div>
      );
    }

    if (isNotFound) {
      return (
        <EmptyState
          title="Ticket not found"
          message={`Ticket #${ticketId} does not exist or may have been removed.`}
          action={
            <Link to={ROUTES.TICKETS} className="btn btn--primary">
              Back to Tickets
            </Link>
          }
        />
      );
    }

    if (error) {
      return (
        <div className="ticket-details-page__state">
          <ErrorMessage title="Unable to load ticket" message={error} />
          <Button variant="secondary" onClick={loadTicket}>
            Try again
          </Button>
        </div>
      );
    }

    return (
      <>
        <TicketDetailPanel ticket={ticket} />
        <StatusControl
          ticketId={ticket.id}
          status={ticket.status}
          onStatusChanged={(updatedTicket) => {
            setTicket(updatedTicket);
            setSuccessTitle('Status updated');
            setSuccessMessage(`Ticket status changed to "${updatedTicket.status}".`);
          }}
        />
        <CommentsPanel
          ticketId={ticket.id}
          initialComments={ticket.comments ?? []}
          onCommentsUpdated={(comments) => {
            setTicket((current) => (current ? { ...current, comments } : current));
          }}
        />
      </>
    );
  };

  return (
    <PageContainer>
      <PageHeader
        title={ticket ? ticket.title : `Ticket #${ticketId}`}
        description="View ticket details, change status, and add comments."
        backTo={ROUTES.TICKETS}
        backLabel="Back to Tickets"
        actions={
          !isLoading && !isNotFound && !error && ticket ? (
            <Link to={ticketEditPath(ticketId)} className="btn btn--secondary">
              Edit Ticket
            </Link>
          ) : null
        }
      />
      <div className="page-container__body ticket-details-page__body">
        {successMessage && (
          <SuccessMessage
            title={successTitle}
            message={successMessage}
            onDismiss={() => {
              setSuccessMessage(null);
              setSuccessTitle('Success');
            }}
          />
        )}
        {renderContent()}
      </div>
    </PageContainer>
  );
}

export default TicketDetailsPage;
