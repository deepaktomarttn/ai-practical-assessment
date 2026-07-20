import { useCallback, useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import PageContainer from '../components/layout/PageContainer';
import PageHeader from '../components/layout/PageHeader';
import TicketForm from '../components/tickets/TicketForm';
import { Button, ErrorMessage, LoadingSpinner } from '../components/ui';
import { EMPTY_TICKET_FORM } from '../constants/ticket';
import { ROUTES, ticketDetailsPath } from '../routes/routes';
import ticketService from '../services/ticketService';
import { getCurrentUserId, setCurrentUserId } from '../services/userContext';
import userService from '../services/userService';
import { toTicketCreatePayload, validateTicketForm } from '../utils/validateTicketForm';

/** Create flow — sets X-User-Id from first seeded user when none is selected. */
function CreateTicketPage() {
  const navigate = useNavigate();
  const [values, setValues] = useState(EMPTY_TICKET_FORM);
  const [users, setUsers] = useState([]);
  const [fieldErrors, setFieldErrors] = useState({});
  const [submitError, setSubmitError] = useState(null);
  const [loadError, setLoadError] = useState(null);
  const [isLoadingUsers, setIsLoadingUsers] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const loadUsers = useCallback(async () => {
    setIsLoadingUsers(true);
    setLoadError(null);

    try {
      const data = await userService.listUsers();
      setUsers(data);

      if (!getCurrentUserId() && data.length > 0) {
        // Required for POST /tickets — backend rejects requests without X-User-Id.
        setCurrentUserId(data[0].id);
      }
    } catch (err) {
      setUsers([]);
      setLoadError(err.message || 'Failed to load users. Please try again.');
    } finally {
      setIsLoadingUsers(false);
    }
  }, []);

  useEffect(() => {
    loadUsers();
  }, [loadUsers]);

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

    if (!getCurrentUserId()) {
      setSubmitError('A current user is required to create a ticket.');
      return;
    }

    setIsSubmitting(true);
    setSubmitError(null);
    setFieldErrors({});

    try {
      const ticket = await ticketService.createTicket(toTicketCreatePayload(values));
      navigate(ticketDetailsPath(ticket.id), {
        replace: true,
        state: {
          successTitle: 'Ticket created',
          successMessage: `Ticket "${ticket.title}" was created successfully.`,
        },
      });
    } catch (err) {
      if (err.fieldErrors && Object.keys(err.fieldErrors).length > 0) {
        setFieldErrors(err.fieldErrors);
        setSubmitError(err.message);
      } else {
        setSubmitError(err.message || 'Failed to create ticket. Please try again.');
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const renderContent = () => {
    if (isLoadingUsers) {
      return (
        <div className="page-state">
          <LoadingSpinner size="lg" label="Loading form..." centered />
        </div>
      );
    }

    if (loadError) {
      return (
        <div className="page-state page-state--wide">
          <ErrorMessage title="Unable to load form" message={loadError} />
          <Button variant="secondary" onClick={loadUsers}>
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
        submitErrorTitle="Unable to create ticket"
        isSubmitting={isSubmitting}
        onCancel={() => navigate(ROUTES.TICKETS)}
      />
    );
  };

  return (
    <PageContainer>
      <PageHeader
        title="Create Ticket"
        description="Submit a new support ticket."
        backTo={ROUTES.TICKETS}
        backLabel="Back to Tickets"
      />
      <div className="page-container__body">
        {renderContent()}
      </div>
    </PageContainer>
  );
}

export default CreateTicketPage;
