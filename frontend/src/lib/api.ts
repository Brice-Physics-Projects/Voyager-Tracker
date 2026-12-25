import { API_BASE_URL } from "./backend-config";
import type {
  DetailErrorResponse,
  SpacecraftId,
  SpacecraftResponse,
  SpacecraftSummary,
  TimelineResponse,
  VoyagerImageResponse,
} from "@/types/api";

export const DEFAULT_REQUEST_TIMEOUT_MS = 10_000;

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number | null,
    readonly detail?: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export class ApiTimeoutError extends ApiError {
  constructor(detail = "Request timed out.") {
    super(detail, 504, detail);
    this.name = "ApiTimeoutError";
  }
}

async function readErrorDetail(
  response: Response,
): Promise<string | undefined> {
  try {
    const body = (await response.json()) as DetailErrorResponse;
    return typeof body.detail === "string" ? body.detail : undefined;
  } catch {
    return undefined;
  }
}

export async function fetchJson<T>(
  path: string,
  timeoutMs = DEFAULT_REQUEST_TIMEOUT_MS,
): Promise<T> {
  const base = API_BASE_URL.replace(/\/$/, "");
  const url = `${base}${path.startsWith("/") ? path : `/${path}`}`;
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(url, {
      method: "GET",
      headers: { Accept: "application/json" },
      signal: controller.signal,
    });

    if (!response.ok) {
      const detail = await readErrorDetail(response);
      throw new ApiError(
        detail ?? `Backend request failed with status ${response.status}.`,
        response.status,
        detail,
      );
    }

    return (await response.json()) as T;
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    if (error instanceof DOMException && error.name === "AbortError") {
      throw new ApiTimeoutError();
    }
    throw new ApiError(
      error instanceof Error ? error.message : "Unable to reach the backend.",
      null,
    );
  } finally {
    clearTimeout(timeout);
  }
}

export interface HealthResponse {
  status: "ok";
}

export function getHealth(): Promise<HealthResponse> {
  return fetchJson<HealthResponse>("/health");
}

export function getSpacecraft(
  spacecraftId: SpacecraftId,
): Promise<SpacecraftResponse> {
  if (spacecraftId !== "voyager-1" && spacecraftId !== "voyager-2") {
    throw new ApiError(
      "Unsupported spacecraft identifier.",
      422,
      "Invalid spacecraft identifier.",
    );
  }
  return fetchJson<SpacecraftResponse>(`/api/spacecraft/${spacecraftId}`);
}

export function getSpacecraftSummary(): Promise<SpacecraftSummary> {
  return fetchJson<SpacecraftSummary>("/api/spacecraft");
}

export interface ImageQuery {
  spacecraftId: SpacecraftId;
  page: number;
  pageSize: number;
}

export function getImages({
  spacecraftId,
  page,
  pageSize,
}: ImageQuery): Promise<VoyagerImageResponse> {
  const boundedPage = Math.min(100, Math.max(1, Math.trunc(page)));
  const boundedPageSize = Math.min(20, Math.max(1, Math.trunc(pageSize)));
  const params = new URLSearchParams({
    spacecraft_id: spacecraftId,
    page: String(boundedPage),
    page_size: String(boundedPageSize),
  });
  return fetchJson<VoyagerImageResponse>(`/api/images?${params.toString()}`);
}

export function getTimeline(
  spacecraftId?: SpacecraftId,
): Promise<TimelineResponse> {
  if (!spacecraftId) {
    return fetchJson<TimelineResponse>("/api/timeline");
  }
  const params = new URLSearchParams({ spacecraft_id: spacecraftId });
  return fetchJson<TimelineResponse>(`/api/timeline?${params.toString()}`);
}
