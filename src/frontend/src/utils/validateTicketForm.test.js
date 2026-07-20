import { describe, expect, it } from 'vitest';
import {
  ticketToFormValues,
  toTicketCreatePayload,
  toTicketUpdatePayload,
  validateTicketForm,
} from './validateTicketForm';

describe('validateTicketForm', () => {
  it('returns no errors for valid values', () => {
    const errors = validateTicketForm({
      title: 'Login issue',
      description: 'Cannot sign in',
      priority: 'High',
      assignedToId: '',
    });

    expect(errors).toEqual({});
  });

  it('requires title and description', () => {
    const errors = validateTicketForm({
      title: '   ',
      description: '',
      priority: '',
      assignedToId: '',
    });

    expect(errors.title).toBe('Title is required.');
    expect(errors.description).toBe('Description is required.');
    expect(errors.priority).toBe('Priority is required.');
  });

  it('rejects invalid priority', () => {
    const errors = validateTicketForm({
      title: 'Valid',
      description: 'Valid',
      priority: 'Urgent',
      assignedToId: '',
    });

    expect(errors.priority).toBe('Select a valid priority.');
  });
});

describe('toTicketCreatePayload', () => {
  it('trims text fields and omits empty assignee', () => {
    expect(
      toTicketCreatePayload({
        title: '  Title  ',
        description: '  Description  ',
        priority: 'Low',
        assignedToId: '',
      }),
    ).toEqual({
      title: 'Title',
      description: 'Description',
      priority: 'Low',
    });
  });

  it('includes assignee id when provided', () => {
    expect(
      toTicketCreatePayload({
        title: 'Title',
        description: 'Description',
        priority: 'Medium',
        assignedToId: '2',
      }),
    ).toEqual({
      title: 'Title',
      description: 'Description',
      priority: 'Medium',
      assignedToId: 2,
    });
  });
});

describe('ticketToFormValues', () => {
  it('maps ticket detail to form state', () => {
    expect(
      ticketToFormValues({
        title: 'Printer offline',
        description: 'Jam',
        priority: 'Low',
        assignee: { id: 2, name: 'Bob Admin' },
      }),
    ).toEqual({
      title: 'Printer offline',
      description: 'Jam',
      priority: 'Low',
      assignedToId: '2',
    });
  });
});

describe('toTicketUpdatePayload', () => {
  it('sends null assignee when cleared', () => {
    expect(
      toTicketUpdatePayload({
        title: 'Updated',
        description: 'Updated description',
        priority: 'High',
        assignedToId: '',
      }),
    ).toEqual({
      title: 'Updated',
      description: 'Updated description',
      priority: 'High',
      assignedToId: null,
    });
  });
});
