export default function EmptyState({ title = "No records found", message = "There is nothing to display yet." }: { title?: string; message?: string }) {
  return <div className="empty-state"><strong>{title}</strong><p>{message}</p></div>;
}
