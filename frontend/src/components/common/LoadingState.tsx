export default function LoadingState({ message = "Loading…" }: { message?: string }) {
  return <div className="loading-state" role="status" aria-live="polite">{message}</div>;
}
