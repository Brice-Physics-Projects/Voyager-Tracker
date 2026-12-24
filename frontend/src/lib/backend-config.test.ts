import { describe, expect, it } from "vitest";

import { DEFAULT_BACKEND_URL, normalizeBackendUrl } from "./backend-config";

describe("normalizeBackendUrl", () => {
  it("defaults to the local backend", () => {
    expect(normalizeBackendUrl()).toBe(DEFAULT_BACKEND_URL);
  });

  it("removes a trailing slash", () => {
    expect(normalizeBackendUrl("https://example.com/api/")).toBe(
      "https://example.com/api",
    );
  });

  it("rejects unsafe and malformed values", () => {
    expect(normalizeBackendUrl("javascript:alert(1)")).toBe(
      DEFAULT_BACKEND_URL,
    );
    expect(normalizeBackendUrl("not a URL")).toBe(DEFAULT_BACKEND_URL);
  });

  it("supports same-origin relative paths", () => {
    expect(normalizeBackendUrl("/api")).toBe("/api");
  });
});
