import { describe, expect, it } from "vitest";

import { formatDuration, formatNumber } from "./format";

describe("spacecraft formatting", () => {
  it("preserves values as numeric input and formats units at the display", () => {
    expect(formatNumber(25958157807.65422)).toBe("25,958,157,807.65");
  });

  it("uses human-readable geometric durations", () => {
    expect(formatDuration(86587)).toBe("24.05 hours");
    expect(formatDuration(59)).toBe("59 seconds");
  });
});
