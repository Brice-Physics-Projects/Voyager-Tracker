import { describe, expectTypeOf, it } from "vitest";

import type {
  DetailErrorResponse,
  SpacecraftId,
  SpacecraftResponse,
  SpacecraftSummary,
  TimelineResponse,
  VoyagerImageResponse,
} from "./api";

describe("backend API types", () => {
  it("use the backend spacecraft route identifiers", () => {
    expectTypeOf<SpacecraftId>().toEqualTypeOf<"voyager-1" | "voyager-2">();
  });

  it("preserve numeric spacecraft values", () => {
    expectTypeOf<SpacecraftResponse["earth_distance_km"]>().toBeNumber();
    expectTypeOf<
      SpacecraftResponse["state"]["distance_from_sun_km"]
    >().toBeNumber();
  });

  it("cover response and detail error contracts", () => {
    expectTypeOf<SpacecraftSummary>().toBeObject();
    expectTypeOf<VoyagerImageResponse>().toBeObject();
    expectTypeOf<TimelineResponse>().toBeObject();
    expectTypeOf<DetailErrorResponse["detail"]>().toBeString();
  });
});
