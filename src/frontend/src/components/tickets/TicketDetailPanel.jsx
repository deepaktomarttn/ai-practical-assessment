import Card from '../ui/Card';
import { formatDate } from '../../utils/formatDate';
import AssigneeDisplay from './AssigneeDisplay';
import PriorityBadge from './PriorityBadge';
import StatusBadge from './StatusBadge';
import './TicketDetailPanel.css';

function DetailField({ label, children }) {
  return (
    <div className="ticket-detail-panel__field">
      <dt className="ticket-detail-panel__label">{label}</dt>
      <dd className="ticket-detail-panel__value">{children}</dd>
    </div>
  );
}

function TicketDetailPanel({ ticket }) {
  return (
    <Card className="ticket-detail-panel">
      <Card.Header>
        <h2 className="ticket-detail-panel__title">{ticket.title}</h2>
      </Card.Header>
      <Card.Body>
        <section className="ticket-detail-panel__section">
          <h3 className="ticket-detail-panel__section-title">Description</h3>
          <p className="ticket-detail-panel__description">{ticket.description}</p>
        </section>

        <dl className="ticket-detail-panel__meta">
          <DetailField label="Priority">
            <PriorityBadge priority={ticket.priority} />
          </DetailField>
          <DetailField label="Status">
            <StatusBadge status={ticket.status} />
          </DetailField>
          <DetailField label="Assigned User">
            <AssigneeDisplay user={ticket.assignee} />
          </DetailField>
          <DetailField label="Created By">
            {ticket.createdBy?.name ?? '—'}
          </DetailField>
          <DetailField label="Created Date">
            <time dateTime={ticket.createdAt}>{formatDate(ticket.createdAt)}</time>
          </DetailField>
          <DetailField label="Updated Date">
            <time dateTime={ticket.updatedAt}>{formatDate(ticket.updatedAt)}</time>
          </DetailField>
        </dl>
      </Card.Body>
    </Card>
  );
}

export default TicketDetailPanel;
