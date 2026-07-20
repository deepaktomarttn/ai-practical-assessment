import { useEffect, useState } from 'react';
import ticketService from '../../services/ticketService';
import { getAvailableTransitions, isTerminalStatus } from '../../utils/statusTransitions';
import Card from '../ui/Card';
import { Button, ErrorMessage, Select } from '../ui';
import StatusBadge from './StatusBadge';
import './StatusControl.css';

/**
 * Status transition UI. Dropdown only shows valid next states (mirrors backend).
 * Invalid transitions that bypass the UI still return 409 from the API.
 */
function StatusControl({ ticketId, status, onStatusChanged }) {
  const transitions = getAvailableTransitions(status);
  const [selectedStatus, setSelectedStatus] = useState('');
  const [fieldError, setFieldError] = useState(null);
  const [submitError, setSubmitError] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    // Reset form when parent refreshes ticket after a successful transition.
    setSelectedStatus('');
    setFieldError(null);
    setSubmitError(null);
  }, [status]);

  const handleSubmit = async (event) => {
    event.preventDefault();

    if (!selectedStatus) {
      setFieldError('Select a status to continue.');
      setSubmitError(null);
      return;
    }

    setIsSubmitting(true);
    setFieldError(null);
    setSubmitError(null);

    try {
      const updatedTicket = await ticketService.changeTicketStatus(ticketId, selectedStatus);
      setSelectedStatus('');
      onStatusChanged?.(updatedTicket);
    } catch (err) {
      if (err.fieldErrors?.status) {
        setFieldError(err.fieldErrors.status);
      } else {
        setSubmitError(err.message || 'Failed to update ticket status. Please try again.');
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <Card className="status-control">
      <Card.Header>
        <h2 className="status-control__title">Status</h2>
      </Card.Header>
      <Card.Body>
        <div className="status-control__current">
          <span className="status-control__current-label">Current status</span>
          <StatusBadge status={status} />
        </div>

        {isTerminalStatus(status) ? (
          <p className="status-control__terminal-message">
            This ticket is in a terminal state and cannot be changed further.
          </p>
        ) : (
          <form className="status-control__form" onSubmit={handleSubmit} noValidate>
            {submitError && (
              <ErrorMessage title="Unable to update status" message={submitError} />
            )}

            <Select
              name="status"
              label="Change status to"
              value={selectedStatus}
              onChange={(event) => {
                setSelectedStatus(event.target.value);
                if (fieldError) {
                  setFieldError(null);
                }
                if (submitError) {
                  setSubmitError(null);
                }
              }}
              error={fieldError}
              disabled={isSubmitting}
              placeholder="Select a transition"
            >
              {transitions.map((transition) => (
                <option key={transition.target} value={transition.target}>
                  {transition.label}
                </option>
              ))}
            </Select>

            <div className="status-control__actions">
              <Button
                type="submit"
                variant="primary"
                isLoading={isSubmitting}
                disabled={!selectedStatus}
              >
                Update Status
              </Button>
            </div>
          </form>
        )}
      </Card.Body>
    </Card>
  );
}

export default StatusControl;
