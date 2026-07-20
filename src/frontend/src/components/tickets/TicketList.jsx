import TicketRow from './TicketRow';
import './TicketList.css';

function TicketList({ tickets }) {
  return (
    <div className="ticket-list">
      <table className="ticket-list__table">
        <thead className="ticket-list__head">
          <tr>
            <th scope="col">Title</th>
            <th scope="col">Priority</th>
            <th scope="col">Status</th>
            <th scope="col">Assigned User</th>
            <th scope="col">Created Date</th>
          </tr>
        </thead>
        <tbody>
          {tickets.map((ticket) => (
            <TicketRow key={ticket.id} ticket={ticket} />
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default TicketList;
