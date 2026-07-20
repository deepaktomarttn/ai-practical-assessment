import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it } from 'vitest';
import TicketList from './TicketList';

const sampleTickets = [
  {
    id: 1,
    title: 'Login page error',
    priority: 'High',
    status: 'Open',
    assignee: { id: 2, name: 'Bob Admin', email: 'bob@example.com', role: 'admin' },
    createdBy: { id: 1, name: 'Alice Agent', email: 'alice@example.com', role: 'agent' },
    createdAt: '2026-07-20T12:00:00Z',
    updatedAt: '2026-07-20T12:00:00Z',
  },
  {
    id: 2,
    title: 'Printer offline',
    priority: 'Low',
    status: 'Closed',
    assignee: null,
    createdBy: { id: 1, name: 'Alice Agent', email: 'alice@example.com', role: 'agent' },
    createdAt: '2026-07-19T10:00:00Z',
    updatedAt: '2026-07-19T11:00:00Z',
  },
];

describe('TicketList', () => {
  it('renders ticket rows with title, badges, and assignee labels', () => {
    render(
      <MemoryRouter>
        <TicketList tickets={sampleTickets} />
      </MemoryRouter>,
    );

    expect(screen.getByRole('columnheader', { name: 'Title' })).toBeInTheDocument();
    expect(screen.getByText('Login page error')).toBeInTheDocument();
    expect(screen.getByText('Printer offline')).toBeInTheDocument();
    expect(screen.getByText('Bob Admin')).toBeInTheDocument();
    expect(screen.getByText('Unassigned')).toBeInTheDocument();
    expect(screen.getByLabelText('View ticket: Login page error')).toBeInTheDocument();
  });
});
