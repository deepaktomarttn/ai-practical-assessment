import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import ticketService from '../../services/ticketService';
import { setCurrentUserId } from '../../services/userContext';
import { downloadBlob } from '../../utils/downloadFile';
import ExportButton from './ExportButton';

vi.mock('../../services/ticketService', () => ({
  default: {
    exportTicketsCsv: vi.fn(),
  },
}));

vi.mock('../../services/userService', () => ({
  default: {
    listUsers: vi.fn().mockResolvedValue([{ id: 1, name: 'Alice Agent' }]),
  },
}));

vi.mock('../../utils/downloadFile', () => ({
  downloadBlob: vi.fn(),
  getFilenameFromContentDisposition: vi.fn(() => 'tickets-export.csv'),
}));

describe('ExportButton', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    setCurrentUserId(1);
  });

  it('downloads CSV on successful export', async () => {
    const user = userEvent.setup();
    const blob = new Blob(['Ticket ID,Title\n1,Test'], { type: 'text/csv' });

    ticketService.exportTicketsCsv.mockResolvedValue({
      data: blob,
      headers: { 'content-disposition': 'attachment; filename="tickets-export.csv"' },
    });

    render(<ExportButton />);

    await user.click(screen.getByRole('button', { name: 'Export CSV' }));

    await waitFor(() => {
      expect(ticketService.exportTicketsCsv).toHaveBeenCalled();
      expect(downloadBlob).toHaveBeenCalledWith(blob, 'tickets-export.csv');
      expect(screen.getByText('Export complete')).toBeInTheDocument();
    });
  });

  it('shows an error when export fails', async () => {
    const user = userEvent.setup();

    ticketService.exportTicketsCsv.mockRejectedValue(new Error('Export failed'));

    render(<ExportButton />);

    await user.click(screen.getByRole('button', { name: 'Export CSV' }));

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent('Export failed');
    });
  });
});
