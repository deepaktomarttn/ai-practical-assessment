import './AssigneeDisplay.css';

function AssigneeDisplay({ user, className = '' }) {
  const classes = ['assignee-display', className].filter(Boolean).join(' ');

  if (!user) {
    return <span className={`${classes} assignee-display--unassigned`}>Unassigned</span>;
  }

  return <span className={classes}>{user.name}</span>;
}

export default AssigneeDisplay;
