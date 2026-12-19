
function exportAuditTableCsv() {
  const rows = Array.from(document.querySelectorAll('table tr'));
  const lines = rows.map(row =>
    Array.from(row.querySelectorAll('th, td'))
      .map(cell => '"' + (cell.innerText || '').replace(/\s+/g, ' ').trim().replace(/"/g, '""') + '"')
      .join(';')
  );
  const blob = new Blob(['\uFEFF' + lines.join('\n')], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = 'historique_operations_fce.csv';
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}
