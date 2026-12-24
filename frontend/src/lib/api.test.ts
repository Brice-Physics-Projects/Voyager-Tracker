import { afterEach, describe, expect, it, vi } from "vitest";

import {
  ApiError,
  ApiTimeoutError,
  getImages,
  getTimeline,
  fetchJson,
} from "./api";

afterEach(() => {
  vi.restoreAllMocks();
});

describe("backend API client", () => {
  it("returns parsed JSON", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ status: "ok" }), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        }),
      ),
    );

    await expect(fetchJson<{ status: "ok" }>("/health")).resolves.toEqual({
      status: "ok",
    });
  });

  it("preserves backend detail errors", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ detail: "Horizons unavailable." }), {
          status: 503,
          headers: { "Content-Type": "application/json" },
        }),
      ),
    );

    await expect(fetchJson("/api/spacecraft/voyager-1")).rejects.toMatchObject({
      status: 503,
      detail: "Horizons unavailable.",
    } satisfies Partial<ApiError>);
  });

  it("surfaces aborted requests as timeout errors", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockImplementation(
        (_url, init: RequestInit) =>
          new Promise((_resolve, reject) => {
            init.signal?.addEventListener("abort", () => {
              reject(new DOMException("Aborted", "AbortError"));
            });
          }),
      ),
    );

    await expect(fetchJson("/health", 1)).rejects.toBeInstanceOf(
      ApiTimeoutError,
    );
  });

  it("builds bounded image and timeline queries", async () => {
    const fetchMock = vi.fn().mockImplementation(() =>
      Promise.resolve(
        new Response(JSON.stringify({ items: [] }), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        }),
      ),
    );
    vi.stubGlobal("fetch", fetchMock);

    await getImages({ spacecraftId: "voyager-2", page: 0, pageSize: 100 });
    expect(fetchMock.mock.calls[0][0]).toContain(
      "spacecraft_id=voyager-2&page=1&page_size=20",
    );

    await getTimeline("voyager-1");
    expect(fetchMock.mock.calls[1][0]).toContain("spacecraft_id=voyager-1");
  });
});
