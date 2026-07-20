import { useNavigate } from 'react-router-dom';
import { ticketDetailsPath } from '../../routes/routes';
import { formatDate } from '../../utils/formatDate';
import PriorityBadge from './PriorityBadge';
import StatusBadge from './StatusBadge';
import './TicketRow.css';

function TicketRow({ ticket }) {
  const navigate = useNavigate();

  const handleClick = () => {
    navigate(ticketDetailsPath(ticket.id));
  };

  const handleKeyDown = (event) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      handleClick();
    }
  };

  const assigneeName = ticket.assignee?.name ?? 'Unassigned';

  return (
    <tr
      className="ticket-row"
      onClick={handleClick}
      onKeyDown={handleKeyDown}
      tabIndex={0}
      role="link"
      aria-label={`View ticket: ${ticket.title}`}
    >
      <td className="ticket-row__cell ticket-row__cell--title" data-label="Title">
        <span className="ticket-row__title">{ticket.title}</span>
      </td>
      <td className="ticket-row__cell" data-label="Priority">
        <PriorityBadge priority={ticket.priority} />
      </td>
      <td className="ticket-row__cell" data-label="Status">
        <StatusBadge status={ticket.status} />
      </td>
      <td className="ticket-row__cell" data-label="Assigned User">
        <span className={ticket.assignee ? '' : 'ticket-row__unassigned'}>
          {assigneeName}
        </span>
      </td>
      <td className="ticket-row__cell" data-label="Created Date">
        <time dateTime={ticket.createdAt}>{formatDate(ticket.createdAt)}</time>
      </td>
    </tr>
  );
}

export default TicketRow;
