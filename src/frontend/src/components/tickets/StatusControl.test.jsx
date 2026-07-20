import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import ticketService from '../../services/ticketService';
import StatusControl from './StatusControl';

vi.mock('../../services/ticketService', () => ({
  default: {
    changeTicketStatus: vi.fn(),
  },
}));

describe('StatusControl', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('shows transition options for an Open ticket', () => {
    render(
      <StatusControl
        ticketId={1}
        status="Open"
        onStatusChanged={vi.fn()}
      />,
    );

    expect(screen.getByText('Current status')).toBeInTheDocument();
    expect(screen.getByRole('option', { name: 'Start Progress' })).toBeInTheDocument();
    expect(screen.getByRole('option', { name: 'Cancel' })).toBeInTheDocument();
  });

  it('calls the status API and parent callback on success', async () => {
    const user = userEvent.setup();
    const onStatusChanged = vi.fn();
    const updatedTicket = { id: 1, status: 'In Progress', title: 'Ticket' };

    ticketService.changeTicketStatus.mockResolvedValue(updatedTicket);

    render(
      <StatusControl
        ticketId={1}
        status="Open"
        onStatusChanged={onStatusChanged}
      />,
    );

    await user.selectOptions(screen.getByLabelText('Change status to'), 'In Progress');
    await user.click(screen.getByRole('button', { name: 'Update Status' }));

    expect(ticketService.changeTicketStatus).toHaveBeenCalledWith(1, 'In Progress');
    expect(onStatusChanged).toHaveBeenCalledWith(updatedTicket);
  });

  it('shows a terminal-state message for Closed tickets', () => {
    render(
      <StatusControl
        ticketId={1}
        status="Closed"
        onStatusChanged={vi.fn()}
      />,
    );

    expect(
      screen.getByText('This ticket is in a terminal state and cannot be changed further.'),
    ).toBeInTheDocument();
    expect(screen.queryByLabelText('Change status to')).not.toBeInTheDocument();
  });

  it('requires a selected transition before submit', () => {
    render(
      <StatusControl
        ticketId={1}
        status="Open"
        onStatusChanged={vi.fn()}
      />,
    );

    expect(screen.getByRole('button', { name: 'Update Status' })).toBeDisabled();
    expect(ticketService.changeTicketStatus).not.toHaveBeenCalled();
  });
});
