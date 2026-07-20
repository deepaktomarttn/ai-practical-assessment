import { useEffect, useState } from 'react';
import { Button, ErrorMessage, SuccessMessage } from '../ui';
import ticketService from '../../services/ticketService';
import { getCurrentUserId, setCurrentUserId } from '../../services/userContext';
import userService from '../../services/userService';
import { downloadBlob, getFilenameFromContentDisposition } from '../../utils/downloadFile';
import './ExportButton.css';

/**
 * Downloads tickets created by the current user (X-User-Id) as CSV.
 * Uses responseType blob; errors may arrive as JSON inside a Blob (see apiError.js).
 */
function ExportButton() {
  const [isExporting, setIsExporting] = useState(false);
  const [feedback, setFeedback] = useState(null);

  useEffect(() => {
    const ensureUserContext = async () => {
      if (getCurrentUserId()) {
        return;
      }

      try {
        const users = await userService.listUsers();
        if (users.length > 0) {
          setCurrentUserId(users[0].id);
        }
      } catch {
        // Export handler will surface an error if user context is still missing.
      }
    };

    ensureUserContext();
  }, []);

  const handleExport = async () => {
    setFeedback(null);

    if (!getCurrentUserId()) {
      setFeedback({
        type: 'error',
        title: 'Export unavailable',
        message: 'A current user is required to export tickets.',
      });
      return;
    }

    setIsExporting(true);

    try {
      const response = await ticketService.exportTicketsCsv();
      const filename = getFilenameFromContentDisposition(
        response.headers['content-disposition'],
        'tickets-export.csv',
      );

      downloadBlob(response.data, filename);
      setFeedback({
        type: 'success',
        title: 'Export complete',
        message: 'Your CSV file has been downloaded.',
      });
    } catch (err) {
      setFeedback({
        type: 'error',
        title: 'Export failed',
        message: err.message || 'Unable to export tickets. Please try again.',
      });
    } finally {
      setIsExporting(false);
    }
  };

  return (
    <div className="export-button">
      <Button
        type="button"
        variant="secondary"
        size="sm"
        onClick={handleExport}
        isLoading={isExporting}
        className="export-button__trigger"
      >
        Export CSV
      </Button>

      {feedback && (
        <div className="export-button__feedback" role="status">
          {feedback.type === 'success' ? (
            <SuccessMessage
              title={feedback.title}
              message={feedback.message}
              onDismiss={() => setFeedback(null)}
            />
          ) : (
            <ErrorMessage
              title={feedback.title}
              message={feedback.message}
              onDismiss={() => setFeedback(null)}
            />
          )}
        </div>
      )}
    </div>
  );
}

export default ExportButton;
