import { describe, expect, it } from 'vitest';
import { EMPTY_TICKET_FILTERS } from '../constants/ticket';
import { hasActiveFilters, toTicketListParams } from './ticketFilters';

describe('ticketFilters', () => {
  it('detects active filters', () => {
    expect(hasActiveFilters(EMPTY_TICKET_FILTERS)).toBe(false);
    expect(hasActiveFilters({ ...EMPTY_TICKET_FILTERS, title: 'login' })).toBe(true);
    expect(hasActiveFilters({ ...EMPTY_TICKET_FILTERS, assignedToId: 'unassigned' })).toBe(true);
    expect(hasActiveFilters({ ...EMPTY_TICKET_FILTERS, createdFrom: '2026-07-01' })).toBe(true);
    expect(hasActiveFilters({ ...EMPTY_TICKET_FILTERS, createdTo: '2026-07-31' })).toBe(true);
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

  it('maps created date range filters', () => {
    expect(
      toTicketListParams({
        ...EMPTY_TICKET_FILTERS,
        createdFrom: '2026-07-01',
        createdTo: '2026-07-31',
      }),
    ).toEqual({
      createdFrom: '2026-07-01',
      createdTo: '2026-07-31',
    });
  });
});
