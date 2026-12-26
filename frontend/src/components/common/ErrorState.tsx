export default function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return <div className="error-state" role="alert"><strong>Unable to load this section</strong><p>{message}</p>{onRetry && <button type="button" onClick={onRetry}>Try again</button>}</div>;
}
