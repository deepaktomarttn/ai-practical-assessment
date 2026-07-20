import { describe, expect, it } from 'vitest';
import { ApiError, parseApiError, parseValidationErrors } from './apiError';

describe('parseValidationErrors', () => {
  it('maps pydantic loc arrays to field keys', () => {
    expect(
      parseValidationErrors([
        { loc: ['body', 'title'], msg: 'must not be empty' },
        { loc: ['body', 'priority'], msg: 'invalid enum' },
      ]),
    ).toEqual({
      title: 'must not be empty',
      priority: 'invalid enum',
    });
  });
});

describe('parseApiError', () => {
  it('handles network failures', async () => {
    const result = await parseApiError({ response: undefined, code: 'ERR_NETWORK' });

    expect(result.status).toBe(0);
    expect(result.message).toContain('Unable to reach the server');
  });

  it('handles 422 validation responses', async () => {
    const result = await parseApiError({
      response: {
        status: 422,
        data: {
          detail: [{ loc: ['body', 'title'], msg: 'must not be empty' }],
        },
      },
    });

    expect(result.status).toBe(422);
    expect(result.fieldErrors).toEqual({ title: 'must not be empty' });
  });

  it('handles string detail responses', async () => {
    const result = await parseApiError({
      response: {
        status: 409,
        data: { detail: "Invalid status transition from 'Open' to 'Resolved'." },
      },
    });

    expect(result.message).toContain('Invalid status transition');
  });

  it('parses blob error bodies from CSV export failures', async () => {
    const blob = new Blob(
      [JSON.stringify({ detail: 'User with id 999 not found' })],
      { type: 'application/json' },
    );
    blob.text = async () => JSON.stringify({ detail: 'User with id 999 not found' });

    const result = await parseApiError({
      response: {
        status: 404,
        data: blob,
      },
    });

    expect(result.status).toBe(404);
    expect(result.message).toBe('User with id 999 not found');
  });
});

describe('ApiError', () => {
  it('exposes normalized fields', () => {
    const error = new ApiError({
      status: 404,
      message: 'Ticket with id 1 not found',
      fieldErrors: null,
    });

    expect(error).toBeInstanceOf(Error);
    expect(error.status).toBe(404);
    expect(error.message).toBe('Ticket with id 1 not found');
  });
});
