import { useCallback, useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import PageContainer from '../components/layout/PageContainer';
import PageHeader from '../components/layout/PageHeader';
import PriorityBadge from '../components/tickets/PriorityBadge';
import StatusBadge from '../components/tickets/StatusBadge';
import { Button, Card, EmptyState, ErrorMessage, LoadingSpinner } from '../components/ui';
import { TICKET_STATUSES } from '../constants/ticket';
import { ROUTES, ticketDetailsPath } from '../routes/routes';
import ticketService from '../services/ticketService';
import userService from '../services/userService';
import { getCurrentUserId, setCurrentUserId } from '../services/userContext';
import { formatDateTime } from '../utils/formatDate';
import './DashboardPage.css';

const RECENT_LIMIT = 5;

/** Count tickets per status for the dashboard breakdown panel. */
function countByStatus(tickets) {
  const counts = Object.fromEntries(TICKET_STATUSES.map((status) => [status, 0]));
  for (const ticket of tickets) {
    if (counts[ticket.status] != null) {
      counts[ticket.status] += 1;
    }
  }
  return counts;
}

function DashboardPage() {
  const navigate = useNavigate();
  const [tickets, setTickets] = useState([]);
  const [currentUser, setCurrentUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadDashboard = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const [users, ticketData] = await Promise.all([
        userService.listUsers(),
        ticketService.listTickets(),
      ]);

      const userId = getCurrentUserId();
      const activeUser =
        users.find((user) => String(user.id) === String(userId)) ?? users[0] ?? null;

      if (activeUser && userId == null) {
        // Bootstrap X-User-Id for export/create flows when no user is selected yet.
        setCurrentUserId(activeUser.id);
      }

      setCurrentUser(activeUser);
      setTickets(ticketData);
    } catch (err) {
      setTickets([]);
      setCurrentUser(null);
      setError(err.message || 'Failed to load dashboard data. Please try again.');
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  const statusCounts = useMemo(() => countByStatus(tickets), [tickets]);

  const myTickets = useMemo(() => {
    if (!currentUser) {
      return [];
    }
    return tickets.filter((ticket) => ticket.createdBy?.id === currentUser.id);
  }, [tickets, currentUser]);

  const recentlyUpdated = useMemo(() => {
    return [...tickets]
      .sort((a, b) => new Date(b.updatedAt) - new Date(a.updatedAt))
      .slice(0, RECENT_LIMIT);
  }, [tickets]);

  const openCount = statusCounts.Open ?? 0;
  const inProgressCount = statusCounts['In Progress'] ?? 0;
  // Summary card groups Resolved + Closed as "completed" work.
  const closedCount = (statusCounts.Resolved ?? 0) + (statusCounts.Closed ?? 0);

  const description = currentUser
    ? `Overview: ${tickets.length} total ticket${tickets.length === 1 ? '' : 's'} in the system.`
    : 'Overview of support ticket activity.';

  const renderTicketItems = (items, emptyMessage) => {
    if (items.length === 0) {
      return (
        <EmptyState
          title="Nothing here yet"
          message={emptyMessage}
          action={
            <Button variant="primary" onClick={() => navigate(ROUTES.CREATE_TICKET)}>
              Create Ticket
            </Button>
          }
        />
      );
    }

    return (
      <ul className="dashboard-ticket-list">
        {items.map((ticket) => (
          <li key={ticket.id}>
            <button
              type="button"
              className="dashboard-ticket-item"
              onClick={() => navigate(ticketDetailsPath(ticket.id))}
            >
              <div className="dashboard-ticket-item__main">
                <span className="dashboard-ticket-item__title">{ticket.title}</span>
                <span className="dashboard-ticket-item__meta">
                  Updated {formatDateTime(ticket.updatedAt)}
                  {ticket.assignee ? ` · ${ticket.assignee.name}` : ' · Unassigned'}
                </span>
              </div>
              <div className="dashboard-ticket-item__badges">
                <PriorityBadge priority={ticket.priority} />
                <StatusBadge status={ticket.status} />
              </div>
            </button>
          </li>
        ))}
      </ul>
    );
  };

  return (
    <PageContainer>
      <PageHeader
        title="Dashboard"
        description={description}
        actions={
          <Button to={ROUTES.TICKETS} variant="secondary">
            View All Tickets
          </Button>
        }
      />
      <div className="page-container__body">
        {isLoading ? (
          <div className="page-state">
            <LoadingSpinner size="lg" label="Loading dashboard..." centered />
          </div>
        ) : error ? (
          <div className="page-state page-state--wide">
            <ErrorMessage title="Unable to load dashboard" message={error} />
            <Button variant="secondary" onClick={loadDashboard}>
              Try again
            </Button>
          </div>
        ) : (
          <>
            <div className="dashboard-stats">
              <Card padding="md">
                <div className="dashboard-stat">
                  <span className="dashboard-stat__value">{tickets.length}</span>
                  <span className="dashboard-stat__label">Total tickets</span>
                </div>
              </Card>
              <Card padding="md">
                <div className="dashboard-stat">
                  <span className="dashboard-stat__value dashboard-stat__value--open">
                    {openCount}
                  </span>
                  <span className="dashboard-stat__label">Open</span>
                </div>
              </Card>
              <Card padding="md">
                <div className="dashboard-stat">
                  <span className="dashboard-stat__value dashboard-stat__value--progress">
                    {inProgressCount}
                  </span>
                  <span className="dashboard-stat__label">In progress</span>
                </div>
              </Card>
              <Card padding="md">
                <div className="dashboard-stat">
                  <span className="dashboard-stat__value dashboard-stat__value--resolved">
                    {closedCount}
                  </span>
                  <span className="dashboard-stat__label">Resolved / closed</span>
                </div>
              </Card>
            </div>

            <div className="dashboard-sections">
              <Card padding="md">
                <h2 className="dashboard-section__title">
                  Your tickets ({myTickets.length})
                </h2>
                {renderTicketItems(
                  myTickets,
                  'You have not created any tickets yet. Create one to see it here.',
                )}
              </Card>

              <Card padding="md">
                <h2 className="dashboard-section__title">Recently updated</h2>
                {renderTicketItems(
                  recentlyUpdated,
                  'No tickets in the system yet.',
                )}
              </Card>

              <Card padding="md">
                <h2 className="dashboard-section__title">Status breakdown</h2>
                <div className="dashboard-status-breakdown">
                  {TICKET_STATUSES.map((status) => (
                    <div key={status} className="dashboard-status-row">
                      <StatusBadge status={status} />
                      <span className="dashboard-status-row__count">
                        {statusCounts[status] ?? 0}
                      </span>
                    </div>
                  ))}
                </div>
              </Card>

              <Card padding="md">
                <h2 className="dashboard-section__title">Quick actions</h2>
                <div className="dashboard-quick-actions">
                  <Button to={ROUTES.CREATE_TICKET} variant="primary">
                    Create Ticket
                  </Button>
                  <Button to={ROUTES.TICKETS} variant="secondary">
                    Browse Tickets
                  </Button>
                </div>
              </Card>
            </div>
          </>
        )}
      </div>
    </PageContainer>
  );
}

export default DashboardPage;
