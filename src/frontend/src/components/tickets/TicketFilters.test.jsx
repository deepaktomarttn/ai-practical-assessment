import { fireEvent, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import { EMPTY_TICKET_FILTERS } from '../../constants/ticket';
import TicketFilters from './TicketFilters';

const users = [
  { id: 1, name: 'Alice Agent', email: 'alice@example.com', role: 'agent' },
  { id: 2, name: 'Bob Admin', email: 'bob@example.com', role: 'admin' },
];

describe('TicketFilters', () => {
  it('renders filter controls and reports changes', async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();

    render(
      <TicketFilters
        filters={EMPTY_TICKET_FILTERS}
        onChange={onChange}
        onClear={vi.fn()}
        users={users}
      />,
    );

    expect(screen.getByRole('heading', { name: 'Search & Filter' })).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText('Title'), {
      target: { name: 'title', value: 'login' },
    });
    expect(onChange).toHaveBeenCalledWith('title', 'login');

    await user.selectOptions(screen.getByLabelText('Priority'), 'High');
    expect(onChange).toHaveBeenCalledWith('priority', 'High');
  });

  it('shows clear action when filters are active', async () => {
    const user = userEvent.setup();
    const onClear = vi.fn();

    render(
      <TicketFilters
        filters={{ ...EMPTY_TICKET_FILTERS, status: 'Open' }}
        onChange={vi.fn()}
        onClear={onClear}
        users={users}
      />,
    );

    await user.click(screen.getByRole('button', { name: 'Clear Filters' }));
    expect(onClear).toHaveBeenCalled();
  });
});
