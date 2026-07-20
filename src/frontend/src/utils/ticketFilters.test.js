import { describe, expect, it } from 'vitest';
import { EMPTY_TICKET_FILTERS } from '../constants/ticket';
import { hasActiveFilters, toTicketListParams } from './ticketFilters';

describe('ticketFilters', () => {
  it('detects active filters', () => {
    expect(hasActiveFilters(EMPTY_TICKET_FILTERS)).toBe(false);
    expect(hasActiveFilters({ ...EMPTY_TICKET_FILTERS, title: 'login' })).toBe(true);
    expect(hasActiveFilters({ ...EMPTY_TICKET_FILTERS, assignedToId: 'unassigned' })).toBe(true);
  });

  it('maps UI filters to API params', () => {
    expect(
      toTicketListParams({
        ...EMPTY_TICKET_FILTERS,
        title: '  login  ',
        priority: 'High',
        status: 'Open',
        assignedToId: '2',
        createdById: '1',
      }),
    ).toEqual({
      title: 'login',
      priority: 'High',
      status: 'Open',
      assignedToId: 2,
      createdById: 1,
    });
  });

  it('maps unassigned assignee filter', () => {
    expect(
      toTicketListParams({
        ...EMPTY_TICKET_FILTERS,
        assignedToId: 'unassigned',
      }),
    ).toEqual({ unassigned: true });
  });
});
