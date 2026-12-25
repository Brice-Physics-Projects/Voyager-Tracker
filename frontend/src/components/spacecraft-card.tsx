import {
  formatCacheStatus,
  formatDuration,
  formatNumber,
  formatTimestamp,
} from "@/lib/format";
import type { SpacecraftResponse } from "@/types/api";

export function SpacecraftCard({ response }: { response: SpacecraftResponse }) {
  const stale = response.cache_status === "stale";

  return (
    <article className={stale ? "spacecraft-card stale" : "spacecraft-card"}>
      <header>
        <h2>{response.spacecraft}</h2>
        <span className={stale ? "stale-label" : "cache-label"}>
          {formatCacheStatus(response.cache_status)}
        </span>
      </header>

      <dl>
        <div>
          <dt>Position epoch (ephemeris data)</dt>
          <dd>{formatTimestamp(response.state.epoch_utc)}</dd>
        </div>
        <div>
          <dt>Retrieved at (UTC data)</dt>
          <dd>{formatTimestamp(response.retrieved_at_utc)}</dd>
        </div>
        <div>
          <dt>Distance from Sun</dt>
          <dd>{formatNumber(response.state.distance_from_sun_km)} km</dd>
        </div>
        <div>
          <dt>Speed relative to Sun</dt>
          <dd>
            {formatNumber(response.state.speed_relative_to_sun_km_s)} km/s
          </dd>
        </div>
        <div>
          <dt>Earth distance</dt>
          <dd>{formatNumber(response.earth_distance_km)} km</dd>
        </div>
        <div>
          <dt>Geometric one-way signal time</dt>
          <dd>{formatDuration(response.one_way_light_time_seconds)}</dd>
        </div>
        <div>
          <dt>Geometric round-trip signal time</dt>
          <dd>{formatDuration(response.round_trip_light_time_seconds)}</dd>
        </div>
        {response.cache_expires_at_utc && (
          <div>
            <dt>Cache expiration (server metadata)</dt>
            <dd>{formatTimestamp(response.cache_expires_at_utc)}</dd>
          </div>
        )}
      </dl>

      <dl className="provenance">
        <div>
          <dt>Reference origin / frame</dt>
          <dd>
            {response.origin} / {response.frame}
          </dd>
        </div>
        <div>
          <dt>Earth origin / time scale</dt>
          <dd>
            {response.earth_origin} / {response.time_scale}
          </dd>
        </div>
        <div>
          <dt>Units</dt>
          <dd>
            {response.position_unit} / {response.velocity_unit}
          </dd>
        </div>
        <div>
          <dt>Source / correction</dt>
          <dd>
            {response.source} / {response.correction}
          </dd>
        </div>
        <div>
          <dt>Light-time method</dt>
          <dd>{response.light_time_method}</dd>
        </div>
      </dl>

      <p className="ephemeris-note">
        Calculated ephemeris data, not live engineering telemetry. The geometric
        signal times exclude spacecraft motion during transmission and
        processing or scheduling delays.
      </p>
    </article>
  );
}
