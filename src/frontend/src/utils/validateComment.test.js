import { describe, expect, it } from 'vitest';
import { toCommentPayload, validateCommentMessage } from './validateComment';

describe('validateCommentMessage', () => {
  it('accepts non-empty messages', () => {
    expect(validateCommentMessage('Looking into it')).toBeNull();
  });

  it('rejects blank messages', () => {
    expect(validateCommentMessage('   ')).toBe('Comment message is required.');
  });
});

describe('toCommentPayload', () => {
  it('trims the message', () => {
    expect(toCommentPayload('  Hello  ')).toEqual({ message: 'Hello' });
  });
});
