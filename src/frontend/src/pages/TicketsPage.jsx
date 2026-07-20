import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import PageContainer from '../components/layout/PageContainer';
import PageHeader from '../components/layout/PageHeader';
import TicketFilters from '../components/tickets/TicketFilters';
import TicketList from '../components/tickets/TicketList';
import { Button, EmptyState, ErrorMessage, LoadingSpinner } from '../components/ui';
import { EMPTY_TICKET_FILTERS } from '../constants/ticket';
import { ROUTES } from '../routes/routes';
import ticketService from '../services/ticketService';
import userService from '../services/userService';
import { hasActiveFilters, toTicketListParams } from '../utils/ticketFilters';
import { useDebouncedValue } from '../utils/useDebouncedValue';

/**
 * Ticket list with server-side filters. Debounces the title field to limit API
 * calls while typing. Uses isInitialMount to show a full-page spinner on first
 * load and a lighter inline refresh indicator on subsequent filter changes.
 */
function TicketsPage() {
  const navigate = useNavigate();
  const [filters, setFilters] = useState(EMPTY_TICKET_FILTERS);
  const [users, setUsers] = useState([]);
  const [tickets, setTickets] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [error, setError] = useState(null);
  const [usersError, setUsersError] = useState(null);
  const isInitialMount = useRef(true);

  const debouncedTitle = useDebouncedValue(filters.title);

  const queryFilters = useMemo(
    () => ({ ...filters, title: debouncedTitle }),
    [filters, debouncedTitle],
  );

  const loadUsers = useCallback(async () => {
    setUsersError(null);

    try {
      const data = await userService.listUsers();
      setUsers(data);
    } catch (err) {
      setUsers([]);
      setUsersError(err.message || 'Failed to load users for filters.');
    }
  }, []);

  const loadTickets = useCallback(async (activeFilters, { initial = false } = {}) => {
    if (initial) {
      setIsLoading(true);
    } else {
      setIsRefreshing(true);
    }

    setError(null);

    try {
      const data = await ticketService.listTickets(toTicketListParams(activeFilters));
      setTickets(data);
    } catch (err) {
      setTickets([]);
      setError(err.message || 'Failed to load tickets. Please try again.');
    } finally {
      if (initial) {
        setIsLoading(false);
      } else {
        setIsRefreshing(false);
      }
    }
  }, []);

  useEffect(() => {
    loadUsers();
  }, [loadUsers]);

  useEffect(() => {
    loadTickets(queryFilters, { initial: isInitialMount.current });
    isInitialMount.current = false;
  }, [queryFilters, loadTickets]);

  const handleFilterChange = (name, value) => {
    setFilters((current) => ({ ...current, [name]: value }));
  };

  const handleClearFilters = () => {
    setFilters(EMPTY_TICKET_FILTERS);
  };

  const renderListContent = () => {
    if (error) {
      return (
        <div className="page-state page-state--wide">
          <ErrorMessage title="Unable to load tickets" message={error} />
          <Button variant="secondary" onClick={() => loadTickets(queryFilters)}>
            Try again
          </Button>
        </div>
      );
    }

    if (tickets.length === 0) {
      if (hasActiveFilters(queryFilters)) {
        return (
          <EmptyState
            panel
            title="No matching tickets"
            message="No tickets match the current filters. Try adjusting or clearing them."
            action={
              <Button variant="secondary" onClick={handleClearFilters}>
                Clear Filters
              </Button>
            }
          />
        );
      }

      return (
        <EmptyState
          panel
          title="No tickets yet"
          message="Create your first support ticket to get started."
          action={
            <Button variant="primary" onClick={() => navigate(ROUTES.CREATE_TICKET)}>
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
          <Button to={ROUTES.CREATE_TICKET} variant="primary">
            Create Ticket
          </Button>
        }
      />
      <div className="page-container__body">
        {usersError && (
          <ErrorMessage title="Filter options limited" message={usersError} />
        )}

        <TicketFilters
          filters={filters}
          onChange={handleFilterChange}
          onClear={handleClearFilters}
          users={users}
          disabled={isLoading}
          isRefreshing={isRefreshing}
        />

        {isLoading ? (
          <div className="page-state">
            <LoadingSpinner size="lg" label="Loading tickets..." centered />
          </div>
        ) : (
          renderListContent()
        )}
      </div>
    </PageContainer>
  );
}

export default TicketsPage;
