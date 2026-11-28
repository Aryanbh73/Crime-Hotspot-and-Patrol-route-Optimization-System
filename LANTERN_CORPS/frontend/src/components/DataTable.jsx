import React, { useState, useMemo } from 'react';
import { ArrowUpDown, ArrowUp, ArrowDown, Database, ChevronLeft, ChevronRight } from 'lucide-react';

export default function DataTable({
  columns = [],
  data = [],
  onSort,
  sortField,
  sortDirection = 'asc',
  emptyMessage = 'No records found matching criteria.',
  pageSize = 10,
  enablePagination = true
}) {
  const [currentPage, setCurrentPage] = useState(1);
  const [internalSortField, setInternalSortField] = useState(sortField || null);
  const [internalSortDir, setInternalSortDir] = useState(sortDirection || 'asc');

  // Handle local sorting if onSort not provided externally
  const handleSort = (key) => {
    if (onSort) {
      onSort(key);
      return;
    }
    if (internalSortField === key) {
      setInternalSortDir(prev => prev === 'asc' ? 'desc' : 'asc');
    } else {
      setInternalSortField(key);
      setInternalSortDir('asc');
    }
    setCurrentPage(1);
  };

  const currentSortField = sortField !== undefined ? sortField : internalSortField;
  const currentSortDir = sortDirection !== undefined ? sortDirection : internalSortDir;

  const sortedData = useMemo(() => {
    if (!Array.isArray(data)) return [];
    if (!currentSortField || onSort) return data;

    return [...data].sort((a, b) => {
      let valA = a[currentSortField];
      let valB = b[currentSortField];

      if (valA === undefined || valA === null) return 1;
      if (valB === undefined || valB === null) return -1;

      if (typeof valA === 'number' && typeof valB === 'number') {
        return currentSortDir === 'asc' ? valA - valB : valB - valA;
      }

      valA = String(valA).toLowerCase();
      valB = String(valB).toLowerCase();
      if (valA < valB) return currentSortDir === 'asc' ? -1 : 1;
      if (valA > valB) return currentSortDir === 'asc' ? 1 : -1;
      return 0;
    });
  }, [data, currentSortField, currentSortDir, onSort]);

  // Pagination logic
  const totalItems = sortedData.length;
  const totalPages = Math.ceil(totalItems / pageSize) || 1;
  const paginatedData = useMemo(() => {
    if (!enablePagination) return sortedData;
    const start = (currentPage - 1) * pageSize;
    return sortedData.slice(start, start + pageSize);
  }, [sortedData, currentPage, pageSize, enablePagination]);

  return (
    <div className="table-container">
      <div className="table-responsive">
        <table className="data-table">
          <thead>
            <tr>
              {columns.map((col) => {
                const isSorted = currentSortField === col.key;
                const canSort = col.sortable !== false;
                return (
                  <th
                    key={col.key}
                    onClick={() => canSort && handleSort(col.key)}
                    className={canSort ? 'sortable' : ''}
                    style={{ cursor: canSort ? 'pointer' : 'default', width: col.width }}
                  >
                    <div className="th-content">
                      <span>{col.label}</span>
                      {canSort && (
                        <span>
                          {isSorted ? (
                            currentSortDir === 'asc' ? <ArrowUp size={13} color="var(--teal-400)" /> : <ArrowDown size={13} color="var(--teal-400)" />
                          ) : (
                            <ArrowUpDown size={12} style={{ opacity: 0.3 }} />
                          )}
                        </span>
                      )}
                    </div>
                  </th>
                );
              })}
            </tr>
          </thead>
          <tbody>
            {paginatedData.length > 0 ? (
              paginatedData.map((row, rowIndex) => (
                <tr key={row.id || row.incident_id || row.hotspot_id || rowIndex}>
                  {columns.map((col) => {
                    const value = row[col.key];
                    const content = col.render ? col.render(value, row, rowIndex) : (value ?? '—');
                    return (
                      <td key={col.key} className={col.mono ? 'mono' : ''}>
                        {content}
                      </td>
                    );
                  })}
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={columns.length}>
                  <div className="table-empty-state">
                    <Database className="table-empty-icon" />
                    <span>{emptyMessage}</span>
                  </div>
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {enablePagination && totalItems > pageSize && (
        <div className="table-footer">
          <div>
            Showing {(currentPage - 1) * pageSize + 1} to {Math.min(currentPage * pageSize, totalItems)} of {totalItems} entries
          </div>
          <div className="table-pagination">
            <button
              className="pagination-btn"
              disabled={currentPage <= 1}
              onClick={() => setCurrentPage(p => Math.max(p - 1, 1))}
              title="Previous Page"
            >
              <ChevronLeft size={14} />
            </button>
            <span style={{ padding: '0 8px', fontFamily: 'JetBrains Mono, monospace' }}>
              {currentPage} / {totalPages}
            </span>
            <button
              className="pagination-btn"
              disabled={currentPage >= totalPages}
              onClick={() => setCurrentPage(p => Math.min(p + 1, totalPages))}
              title="Next Page"
            >
              <ChevronRight size={14} />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
