// @vitest-environment jsdom

import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import type { SpacecraftResponse } from "@/types/api";
import { SpacecraftCard } from "./spacecraft-card";

const response: SpacecraftResponse = {
  spacecraft: "Voyager 1",
  source: "NASA/JPL Horizons",
  origin: "Sun",
  frame: "ICRF",
  time_scale: "UTC",
  position_unit: "km",
  velocity_unit: "km/s",
  correction: "geometric",
  earth_origin: "Earth center",
  earth_distance_km: 25958157807.65422,
  one_way_light_time_seconds: 86587,
  round_trip_light_time_seconds: 173174,
  light_time_method: "geometric approximation",
  retrieved_at_utc: "2026-10-19T02:00:00Z",
  cache_status: "stale",
  cache_expires_at_utc: "2026-10-19T02:05:00Z",
  state: {
    epoch_utc: "2026-10-19T02:00:00Z",
    julian_date: 2461332.5,
    x_km: 3,
    y_km: 4,
    z_km: 0,
    vx_km_s: 6,
    vy_km_s: 8,
    vz_km_s: 0,
    distance_from_sun_km: 5,
    speed_relative_to_sun_km_s: 10,
  },
};

describe("SpacecraftCard", () => {
  it("labels stale calculated ephemeris data and units", () => {
    render(<SpacecraftCard response={response} />);

    expect(screen.getByText("Voyager 1")).toBeTruthy();
    expect(screen.getByText("Stale cached data")).toBeTruthy();
    expect(screen.getByText("5 km")).toBeTruthy();
    expect(screen.getByText("10 km/s")).toBeTruthy();
    expect(screen.getByText(/not live engineering telemetry/i)).toBeTruthy();
  });
});
