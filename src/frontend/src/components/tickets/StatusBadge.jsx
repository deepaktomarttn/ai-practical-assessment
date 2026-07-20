import Badge from '../ui/Badge';
import './StatusBadge.css';

const STATUS_VARIANT = {
  Open: 'status-badge--open',
  'In Progress': 'status-badge--in-progress',
  Resolved: 'status-badge--resolved',
  Closed: 'status-badge--closed',
  Cancelled: 'status-badge--cancelled',
};

function StatusBadge({ status }) {
  const statusClass = STATUS_VARIANT[status] || 'status-badge--default';

  return (
    <Badge className={['status-badge', statusClass].join(' ')}>
      {status}
    </Badge>
  );
}

export default StatusBadge;
