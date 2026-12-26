import type { ReactNode } from "react";
import EmptyState from "../common/EmptyState";
import LoadingState from "../common/LoadingState";

export interface DataColumn<T> { key: string; header: string; render: (row: T) => ReactNode; }

export default function DataTable<T extends { id?: number | string }>({
  columns, rows, loading, emptyMessage = "No records found.", onRowClick,
}: { columns: DataColumn<T>[]; rows: T[]; loading?: boolean; emptyMessage?: string; onRowClick?: (row: T) => void }) {
  if (loading) return <LoadingState />;
  if (!rows.length) return <EmptyState message={emptyMessage} />;
  return <div className="table-card"><table><thead><tr>{columns.map((column) => <th key={column.key}>{column.header}</th>)}</tr></thead><tbody>{rows.map((row, index) => <tr key={row.id ?? index} onClick={() => onRowClick?.(row)} className={onRowClick ? "clickable-row" : undefined}>{columns.map((column) => <td key={column.key}>{column.render(row)}</td>)}</tr>)}</tbody></table></div>;
}
