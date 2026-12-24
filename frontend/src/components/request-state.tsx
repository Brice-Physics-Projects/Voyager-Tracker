import type { RequestFailure } from "@/lib/request-state";

export function LoadingState() {
  return (
    <div className="status-card" role="status" aria-live="polite">
      <span className="status-dot" aria-hidden="true" />
      <div>
        <strong>Loading spacecraft data</strong>
        <p>Calculated ephemeris data has not arrived yet.</p>
      </div>
    </div>
  );
}

export function FailureState({
  failure,
  onRetry,
}: {
  failure: RequestFailure;
  onRetry: () => void;
}) {
  return (
    <div className="status-card status-error" role="alert">
      <div>
        <strong>{failure.title}</strong>
        <p>{failure.detail}</p>
      </div>
      <button type="button" onClick={onRetry}>
        Try again
      </button>
    </div>
  );
}
