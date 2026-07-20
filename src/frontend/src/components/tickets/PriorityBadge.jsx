import Badge from '../ui/Badge';
import './PriorityBadge.css';

const PRIORITY_VARIANT = {
  Low: 'priority-badge--low',
  Medium: 'priority-badge--medium',
  High: 'priority-badge--high',
  Critical: 'priority-badge--critical',
};

function PriorityBadge({ priority }) {
  const priorityClass = PRIORITY_VARIANT[priority] || 'priority-badge--default';

  return (
    <Badge className={['priority-badge', priorityClass].join(' ')}>
      {priority}
    </Badge>
  );
}

export default PriorityBadge;
