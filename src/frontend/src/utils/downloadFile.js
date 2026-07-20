/**
 * Trigger a file download in the browser from a Blob.
 *
 * @param {Blob} blob
 * @param {string} filename
 */
export function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

/**
 * Extract a filename from a Content-Disposition header value.
 *
 * @param {string|undefined} header
 * @param {string} [fallback]
 * @returns {string}
 */
export function getFilenameFromContentDisposition(header, fallback = 'download.csv') {
  if (!header) {
    return fallback;
  }

  const match = header.match(/filename="?([^"]+)"?/i);
  return match?.[1] ?? fallback;
}
