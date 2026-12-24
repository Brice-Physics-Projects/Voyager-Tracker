import { describe, expect, it } from "vitest";

import { ApiError, ApiTimeoutError } from "./api";
import { classifyRequestError } from "./request-state";

describe("classifyRequestError", () => {
  it("classifies unavailable backend responses", () => {
    expect(
      classifyRequestError(new ApiError("Unavailable", 503)),
    ).toMatchObject({ status: "unavailable" });
  });

  it("classifies upstream failures", () => {
    expect(
      classifyRequestError(new ApiError("Bad upstream", 502)),
    ).toMatchObject({ status: "upstream-error" });
  });

  it("classifies timeout failures", () => {
    expect(classifyRequestError(new ApiTimeoutError())).toMatchObject({
      status: "timeout",
    });
  });
});
