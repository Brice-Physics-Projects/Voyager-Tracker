"use client";

import { useCallback, useEffect, useState } from "react";

import { FailureState, LoadingState } from "@/components/request-state";
import { SpacecraftCard } from "@/components/spacecraft-card";
import { ImageGallery } from "@/components/image-gallery";
import { MissionTimeline } from "@/components/timeline";
import { getSpacecraft, getSpacecraftSummary } from "@/lib/api";
import { classifyRequestError, type RequestFailure } from "@/lib/request-state";
import type { SpacecraftResponse, SpacecraftSummary } from "@/types/api";

type ViewMode = "combined" | "detailed";

export default function TrackerPage() {
  const [mode, setMode] = useState<ViewMode>("combined");
  const [summary, setSummary] = useState<SpacecraftSummary | null>(null);
  const [details, setDetails] = useState<SpacecraftResponse[]>([]);
  const [detailUnavailable, setDetailUnavailable] = useState<string[]>([]);
  const [failure, setFailure] = useState<RequestFailure | null>(null);
  const [loading, setLoading] = useState(true);
  const [attempt, setAttempt] = useState(0);

  const retry = useCallback(() => {
    setLoading(true);
    setFailure(null);
    setSummary(null);
    setDetails([]);
    setDetailUnavailable([]);
    setAttempt((value) => value + 1);
  }, []);

  useEffect(() => {
    let active = true;

    const load =
      mode === "combined"
        ? getSpacecraftSummary()
        : Promise.allSettled([
            getSpacecraft("voyager-1"),
            getSpacecraft("voyager-2"),
          ]).then((results) => results);

    load
      .then((data) => {
        if (!active) return;
        if (mode === "combined") {
          setSummary(data as SpacecraftSummary);
          setDetails([]);
        } else {
          const results = data as PromiseSettledResult<SpacecraftResponse>[];
          setDetails(
            results
              .filter(
                (
                  result,
                ): result is PromiseFulfilledResult<SpacecraftResponse> =>
                  result.status === "fulfilled",
              )
              .map((result) => result.value),
          );
          setDetailUnavailable(
            results
              .map((result, index) =>
                result.status === "rejected"
                  ? `Voyager ${index + 1}: ${classifyRequestError(result.reason).detail}`
                  : null,
              )
              .filter((detail): detail is string => detail !== null),
          );
          setSummary(null);
        }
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
  }, [attempt, mode]);

  const selectMode = (nextMode: ViewMode) => {
    setLoading(true);
    setFailure(null);
    setSummary(null);
    setDetails([]);
    setDetailUnavailable([]);
    setMode(nextMode);
  };

  const displayResponses =
    mode === "combined" ? (summary?.spacecraft ?? []) : details;

  return (
    <main id="main-content" className="page-shell" tabIndex={-1}>
      <header className="page-header">
        <p className="eyebrow">Calculated positions</p>
        <h1>Voyager Tracker</h1>
      </header>

      <nav className="view-toggle" aria-label="Spacecraft view">
        <button
          type="button"
          aria-pressed={mode === "combined"}
          onClick={() => selectMode("combined")}
        >
          Combined summary
        </button>
        <button
          type="button"
          aria-pressed={mode === "detailed"}
          onClick={() => selectMode("detailed")}
        >
          Detailed views
        </button>
      </nav>

      {loading && <LoadingState />}
      {!loading && failure && (
        <FailureState failure={failure} onRetry={retry} />
      )}
      {!loading && summary && summary.unavailable.length > 0 && (
        <div className="partial-state" role="status">
          <strong>Partial data</strong>
          <p>
            One or more spacecraft could not be retrieved. Available calculated
            states are shown below.
          </p>
          {summary.unavailable.map((item) => (
            <p key={item.spacecraft}>
              {item.spacecraft}: {item.detail}
            </p>
          ))}
        </div>
      )}
      {!loading && detailUnavailable.length > 0 && (
        <div className="partial-state" role="status">
          <strong>Partial data</strong>
          {detailUnavailable.map((detail) => (
            <p key={detail}>{detail}</p>
          ))}
        </div>
      )}
      {!loading && displayResponses.length > 0 && (
        <section className="card-grid" aria-label="Voyager spacecraft">
          {displayResponses.map((response) => (
            <SpacecraftCard key={response.spacecraft} response={response} />
          ))}
        </section>
      )}
      <ImageGallery />
      <MissionTimeline />
      <footer className="attribution-footer">
        <p>
          Position data: NASA/JPL Horizons. Historical dates and public mission
          information: NASA Voyager Mission Timeline.
        </p>
        <p>
          Image assets: NASA Image and Video Library. Each asset retains its own
          NASA ID and asset-specific credit.
        </p>
      </footer>
    </main>
  );
}
