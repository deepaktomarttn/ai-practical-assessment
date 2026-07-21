import { EMPTY_TICKET_FILTERS, TICKET_PRIORITIES, TICKET_STATUSES } from '../../constants/ticket';
import { hasActiveFilters } from '../../utils/ticketFilters';
import Card from '../ui/Card';
import { Button, Input, LoadingSpinner, Select } from '../ui';
import './TicketFilters.css';

function TicketFilters({
  filters,
  onChange,
  onClear,
  users,
  disabled = false,
  isRefreshing = false,
}) {
  const handleChange = (event) => {
    const { name, value } = event.target;
    onChange(name, value);
  };

  return (
    <Card className="ticket-filters" padding="md">
      <div className="ticket-filters__header">
        <h2 className="ticket-filters__title">Search &amp; Filter</h2>
        {isRefreshing && (
          <span className="ticket-filters__refreshing" aria-live="polite">
            <LoadingSpinner size="sm" label="Updating..." />
          </span>
        )}
      </div>

      <div className="ticket-filters__grid">
        <Input
          name="title"
          label="Title"
          value={filters.title}
          onChange={handleChange}
          disabled={disabled}
          placeholder="Filter by title"
        />

        <Select
          name="priority"
          label="Priority"
          value={filters.priority}
          onChange={handleChange}
          disabled={disabled}
          placeholder="All priorities"
        >
          {TICKET_PRIORITIES.map((priority) => (
            <option key={priority} value={priority}>
              {priority}
            </option>
          ))}
        </Select>

        <Select
          name="status"
          label="Status"
          value={filters.status}
          onChange={handleChange}
          disabled={disabled}
          placeholder="All statuses"
        >
          {TICKET_STATUSES.map((status) => (
            <option key={status} value={status}>
              {status}
            </option>
          ))}
        </Select>

        <Select
          name="assignedToId"
          label="Assigned User"
          value={filters.assignedToId}
          onChange={handleChange}
          disabled={disabled}
          placeholder="All assignees"
        >
          <option value="unassigned">Unassigned</option>
          {users.map((user) => (
            <option key={user.id} value={String(user.id)}>
              {user.name}
            </option>
          ))}
        </Select>

        <Select
          name="createdById"
          label="Created User"
          value={filters.createdById}
          onChange={handleChange}
          disabled={disabled}
          placeholder="All creators"
        >
          {users.map((user) => (
            <option key={user.id} value={String(user.id)}>
              {user.name}
            </option>
          ))}
        </Select>

        <Input
          name="createdFrom"
          type="date"
          label="Created From"
          value={filters.createdFrom}
          onChange={handleChange}
          disabled={disabled}
        />

        <Input
          name="createdTo"
          type="date"
          label="Created To"
          value={filters.createdTo}
          onChange={handleChange}
          disabled={disabled}
        />
      </div>

      {hasActiveFilters(filters) && (
        <div className="ticket-filters__actions">
          <Button
            type="button"
            variant="secondary"
            onClick={onClear}
            disabled={disabled}
          >
            Clear Filters
          </Button>
        </div>
      )}
    </Card>
  );
}

export default TicketFilters;
