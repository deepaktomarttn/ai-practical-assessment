import { describe, expect, it } from 'vitest';
import {
  getAvailableTransitions,
  isTerminalStatus,
} from './statusTransitions';

describe('statusTransitions', () => {
  it('returns allowed transitions for Open', () => {
    expect(getAvailableTransitions('Open')).toEqual([
      { target: 'In Progress', label: 'Start Progress' },
      { target: 'Cancelled', label: 'Cancel' },
    ]);
  });

  it('returns no transitions for terminal statuses', () => {
    expect(getAvailableTransitions('Closed')).toEqual([]);
    expect(isTerminalStatus('Closed')).toBe(true);
    expect(isTerminalStatus('Cancelled')).toBe(true);
  });

  it('treats non-terminal statuses as active', () => {
    expect(isTerminalStatus('In Progress')).toBe(false);
  });
});
