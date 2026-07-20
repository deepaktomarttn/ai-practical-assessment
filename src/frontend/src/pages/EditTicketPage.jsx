import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import PageContainer from '../components/layout/PageContainer';
import PageHeader from '../components/layout/PageHeader';
import TicketForm from '../components/tickets/TicketForm';
import { Button, EmptyState, ErrorMessage, LoadingSpinner } from '../components/ui';
import { ROUTES, ticketDetailsPath } from '../routes/routes';
import ticketService from '../services/ticketService';
import userService from '../services/userService';
import {
  ticketToFormValues,
  toTicketUpdatePayload,
  validateTicketForm,
} from '../utils/validateTicketForm';
import './EditTicketPage.css';

function EditTicketPage() {
  const { ticketId } = useParams();
  const navigate = useNavigate();
  const [values, setValues] = useState(null);
  const [users, setUsers] = useState([]);
  const [fieldErrors, setFieldErrors] = useState({});
  const [submitError, setSubmitError] = useState(null);
  const [loadError, setLoadError] = useState(null);
  const [isNotFound, setIsNotFound] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const loadFormData = useCallback(async () => {
    setIsLoading(true);
    setLoadError(null);
    setIsNotFound(false);
    setValues(null);

    try {
      const [ticket, userList] = await Promise.all([
        ticketService.getTicket(ticketId),
        userService.listUsers(),
      ]);

      setUsers(userList);
      setValues(ticketToFormValues(ticket));
    } catch (err) {
      if (err.status === 404) {
        setIsNotFound(true);
      } else {
        setLoadError(err.message || 'Failed to load ticket. Please try again.');
      }
    } finally {
      setIsLoading(false);
    }
  }, [ticketId]);

  useEffect(() => {
    loadFormData();
  }, [loadFormData]);

  const handleChange = (name, value) => {
    setValues((current) => ({ ...current, [name]: value }));

    if (fieldErrors[name]) {
      setFieldErrors((current) => {
        const next = { ...current };
        delete next[name];
        return next;
      });
    }

    if (submitError) {
      setSubmitError(null);
    }
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    const validationErrors = validateTicketForm(values);
    if (Object.keys(validationErrors).length > 0) {
      setFieldErrors(validationErrors);
      setSubmitError(null);
      return;
    }

    setIsSubmitting(true);
    setSubmitError(null);
    setFieldErrors({});

    try {
      const ticket = await ticketService.updateTicket(
        ticketId,
        toTicketUpdatePayload(values),
      );

      navigate(ticketDetailsPath(ticket.id), {
        replace: true,
        state: {
          successTitle: 'Ticket updated',
          successMessage: `Ticket "${ticket.title}" was updated successfully.`,
        },
      });
    } catch (err) {
      if (err.status === 404) {
        setSubmitError(err.message || 'Ticket not found.');
      } else if (err.fieldErrors && Object.keys(err.fieldErrors).length > 0) {
        setFieldErrors(err.fieldErrors);
        setSubmitError(err.message);
      } else {
        setSubmitError(err.message || 'Failed to update ticket. Please try again.');
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const renderContent = () => {
    if (isLoading) {
      return (
        <div className="edit-ticket-page__state">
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

    if (loadError) {
      return (
        <div className="edit-ticket-page__state">
          <ErrorMessage title="Unable to load ticket" message={loadError} />
          <Button variant="secondary" onClick={loadFormData}>
            Try again
          </Button>
        </div>
      );
    }

    return (
      <TicketForm
        values={values}
        onChange={handleChange}
        onSubmit={handleSubmit}
        users={users}
        fieldErrors={fieldErrors}
        submitError={submitError}
        submitErrorTitle="Unable to update ticket"
        isSubmitting={isSubmitting}
        submitLabel="Save Changes"
        onCancel={() => navigate(ticketDetailsPath(ticketId))}
      />
    );
  };

  return (
    <PageContainer>
      <PageHeader
        title={`Edit Ticket #${ticketId}`}
        description="Update ticket fields such as title, description, priority, and assignee."
        backTo={ticketDetailsPath(ticketId)}
        backLabel="Back to Ticket"
      />
      <div className="page-container__body edit-ticket-page__body">
        {renderContent()}
      </div>
    </PageContainer>
  );
}

export default EditTicketPage;
