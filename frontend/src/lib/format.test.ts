import { describe, expect, it } from "vitest";

import {
  formatCacheStatus,
  formatDuration,
  formatNumber,
  formatTimestamp,
} from "./format";

describe("spacecraft formatting", () => {
  it("preserves values as numeric input and formats units at the display", () => {
    expect(formatNumber(25958157807.65422)).toBe("25,958,157,807.65");
  });

  it("uses human-readable geometric durations", () => {
    expect(formatDuration(86587)).toBe("24.05 hours");
    expect(formatDuration(59)).toBe("59 seconds");
  });

  it("formats timestamps as UTC and labels stale cache state", () => {
    expect(formatTimestamp("2026-10-19T02:00:00Z")).toContain("UTC");
    expect(formatCacheStatus("stale")).toBe("Stale cached data");
    expect(formatCacheStatus("current")).toBe("Server cache: current");
  });
});
