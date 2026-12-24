"use client";

import { useEffect, useState } from "react";

import { FailureState, LoadingState } from "@/components/request-state";
import { getTimeline } from "@/lib/api";
import { classifyRequestError, type RequestFailure } from "@/lib/request-state";
import { chronologicalMilestones } from "@/lib/timeline";
import type { SpacecraftId, TimelineResponse } from "@/types/api";

type TimelineFilter = "all" | SpacecraftId;

function safeExternalUrl(value: string): string | null {
  try {
    const url = new URL(value);
    return url.protocol === "http:" || url.protocol === "https:"
      ? url.toString()
      : null;
  } catch {
    return null;
  }
}

function formatHistoricalDate(value: string): string {
  const date = new Date(`${value}T00:00:00Z`);
  return Number.isNaN(date.getTime())
    ? value
    : date.toLocaleDateString(undefined, {
        year: "numeric",
        month: "long",
        day: "numeric",
        timeZone: "UTC",
      });
}

export function MissionTimeline() {
  const [filter, setFilter] = useState<TimelineFilter>("all");
  const [data, setData] = useState<TimelineResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [failure, setFailure] = useState<RequestFailure | null>(null);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let active = true;

    getTimeline(filter === "all" ? undefined : filter)
      .then((timeline) => {
        if (active) {
          setData(timeline);
          setFailure(null);
          setLoading(false);
        }
      })
      .catch((error: unknown) => {
        if (active) {
          setData(null);
          setFailure(classifyRequestError(error));
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, [filter, attempt]);

  const selectFilter = (nextFilter: TimelineFilter) => {
    setLoading(true);
    setFailure(null);
    setData(null);
    setFilter(nextFilter);
  };

  const retry = () => {
    setLoading(true);
    setFailure(null);
    setData(null);
    setAttempt((value) => value + 1);
  };

  const milestones = data ? chronologicalMilestones(data.items) : [];

  return (
    <section className="timeline-section" aria-labelledby="timeline-heading">
      <header className="section-header">
        <div>
          <p className="eyebrow">Historical mission milestones</p>
          <h2 id="timeline-heading">Mission Timeline</h2>
        </div>
        <nav className="view-toggle" aria-label="Timeline spacecraft filter">
          {[
            ["all", "All milestones"],
            ["voyager-1", "Voyager 1"],
            ["voyager-2", "Voyager 2"],
          ].map(([value, label]) => (
            <button
              key={value}
              type="button"
              aria-pressed={filter === value}
              onClick={() => selectFilter(value as TimelineFilter)}
            >
              {label}
            </button>
          ))}
        </nav>
      </header>

      <p className="historical-note">
        These are historical events, not current spacecraft status or live
        telemetry.
      </p>

      {loading && <LoadingState />}
      {!loading && failure && (
        <FailureState failure={failure} onRetry={retry} />
      )}
      {!loading && !failure && data && milestones.length === 0 && (
        <div className="partial-state" role="status">
          <strong>No milestones found</strong>
          <p>No historical events are available for this filter.</p>
        </div>
      )}
      {!loading && !failure && milestones.length > 0 && (
        <ol className="timeline-list">
          {milestones.map((milestone) => {
            const sourceUrl = safeExternalUrl(milestone.source_url);
            return (
              <li key={`${milestone.date}-${milestone.title}`}>
                <time dateTime={milestone.date}>
                  {formatHistoricalDate(milestone.date)}
                </time>
                <article>
                  <p className="timeline-spacecraft">{milestone.spacecraft}</p>
                  <h3>{milestone.title}</h3>
                  <p>{milestone.description}</p>
                  {sourceUrl ? (
                    <a
                      href={sourceUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      View source
                      <span className="external-label">
                        {" "}
                        (opens in new tab)
                      </span>
                    </a>
                  ) : (
                    <p className="source-unavailable">
                      Source link unavailable.
                    </p>
                  )}
                </article>
              </li>
            );
          })}
        </ol>
      )}
    </section>
  );
}
