"use client";

import { useCallback, useEffect, useState } from "react";

import { FailureState, LoadingState } from "@/components/request-state";
import { getSpacecraftSummary } from "@/lib/api";
import { classifyRequestError, type RequestFailure } from "@/lib/request-state";
import type { SpacecraftResponse, SpacecraftSummary } from "@/types/api";

function formatTimestamp(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString();
}

function SpacecraftCard({ response }: { response: SpacecraftResponse }) {
  const stale = response.cache_status === "stale";

  return (
    <article className={stale ? "spacecraft-card stale" : "spacecraft-card"}>
      <header>
        <h2>{response.spacecraft}</h2>
        {stale && <span className="stale-label">Stale cached data</span>}
      </header>
      <dl>
        <div>
          <dt>Position epoch</dt>
          <dd>{formatTimestamp(response.state.epoch_utc)}</dd>
        </div>
        <div>
          <dt>Retrieved at</dt>
          <dd>{formatTimestamp(response.retrieved_at_utc)}</dd>
        </div>
        {response.cache_expires_at_utc && (
          <div>
            <dt>Cache expiration</dt>
            <dd>{formatTimestamp(response.cache_expires_at_utc)}</dd>
          </div>
        )}
      </dl>
      <p className="ephemeris-note">
        Calculated ephemeris data, not live engineering telemetry.
      </p>
    </article>
  );
}

export default function Home() {
  const [summary, setSummary] = useState<SpacecraftSummary | null>(null);
  const [failure, setFailure] = useState<RequestFailure | null>(null);
  const [loading, setLoading] = useState(true);
  const [attempt, setAttempt] = useState(0);

  const retry = useCallback(() => {
    setLoading(true);
    setFailure(null);
    setSummary(null);
    setAttempt((value) => value + 1);
  }, []);

  useEffect(() => {
    let active = true;

    getSpacecraftSummary()
      .then((data) => {
        if (active) setSummary(data);
      })
      .catch((error: unknown) => {
        if (active) setFailure(classifyRequestError(error));
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [attempt]);

  return (
    <main className="page-shell">
      <header className="page-header">
        <p className="eyebrow">Calculated positions</p>
        <h1>Voyager Tracker</h1>
      </header>

      {loading && <LoadingState />}
      {!loading && failure && (
        <FailureState failure={failure} onRetry={retry} />
      )}
      {!loading && summary && (
        <>
          {summary.unavailable.length > 0 && (
            <div className="partial-state" role="status">
              <strong>Partial data</strong>
              <p>
                One or more spacecraft could not be retrieved. Available
                calculated states are shown below.
              </p>
              {summary.unavailable.map((item) => (
                <p key={item.spacecraft}>
                  {item.spacecraft}: {item.detail}
                </p>
              ))}
            </div>
          )}
          <section className="card-grid" aria-label="Voyager spacecraft">
            {summary.spacecraft.map((response) => (
              <SpacecraftCard key={response.spacecraft} response={response} />
            ))}
          </section>
        </>
      )}
    </main>
  );
}
