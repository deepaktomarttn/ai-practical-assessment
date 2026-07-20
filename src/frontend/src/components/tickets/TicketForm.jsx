import { TICKET_PRIORITIES } from '../../constants/ticket';
import { Button, ErrorMessage, Input, Select, TextArea } from '../ui';
import './TicketForm.css';

function TicketForm({
  values,
  onChange,
  onSubmit,
  users,
  fieldErrors = {},
  submitError,
  submitErrorTitle = 'Unable to save ticket',
  isSubmitting = false,
  submitLabel = 'Create Ticket',
  onCancel,
}) {
  const handleChange = (event) => {
    const { name, value } = event.target;
    onChange(name, value);
  };

  return (
    <form className="ticket-form" onSubmit={onSubmit} noValidate>
      {submitError && (
        <ErrorMessage title={submitErrorTitle} message={submitError} />
      )}

      <Input
        name="title"
        label="Title"
        value={values.title}
        onChange={handleChange}
        error={fieldErrors.title}
        required
        maxLength={255}
        disabled={isSubmitting}
        placeholder="Brief summary of the issue"
      />

      <TextArea
        name="description"
        label="Description"
        value={values.description}
        onChange={handleChange}
        error={fieldErrors.description}
        required
        disabled={isSubmitting}
        placeholder="Describe the issue in detail"
        rows={6}
      />

      <Select
        name="priority"
        label="Priority"
        value={values.priority}
        onChange={handleChange}
        error={fieldErrors.priority}
        required
        disabled={isSubmitting}
        placeholder="Select priority"
      >
        {TICKET_PRIORITIES.map((priority) => (
          <option key={priority} value={priority}>
            {priority}
          </option>
        ))}
      </Select>

      <Select
        name="assignedToId"
        label="Assigned User"
        value={values.assignedToId}
        onChange={handleChange}
        error={fieldErrors.assignedToId}
        disabled={isSubmitting}
        placeholder="Unassigned"
      >
        {users.map((user) => (
          <option key={user.id} value={String(user.id)}>
            {user.name}
          </option>
        ))}
      </Select>

      <div className="ticket-form__actions">
        {onCancel && (
          <Button type="button" variant="secondary" onClick={onCancel} disabled={isSubmitting}>
            Cancel
          </Button>
        )}
        <Button type="submit" variant="primary" isLoading={isSubmitting}>
          {submitLabel}
        </Button>
      </div>
    </form>
  );
}

export default TicketForm;
