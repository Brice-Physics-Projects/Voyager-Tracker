import { ApiTimeoutError, ApiError } from "./api";

export type RequestStatus =
  | "loading"
  | "success"
  | "partial"
  | "unavailable"
  | "upstream-error"
  | "timeout"
  | "error";

export interface RequestFailure {
  status: RequestStatus;
  title: string;
  detail: string;
}

export function classifyRequestError(error: unknown): RequestFailure {
  if (
    error instanceof ApiTimeoutError ||
    (error instanceof ApiError && error.status === 504)
  ) {
    return {
      status: "timeout",
      title: "Request timed out",
      detail:
        "The backend did not respond in time. No new telemetry was loaded.",
    };
  }
  if (error instanceof ApiError && error.status === 503) {
    return {
      status: "unavailable",
      title: "Backend unavailable",
      detail: "The backend or upstream service is temporarily unavailable.",
    };
  }
  if (error instanceof ApiError && error.status === 502) {
    return {
      status: "upstream-error",
      title: "Upstream data error",
      detail: "The upstream service returned an error or invalid data.",
    };
  }
  return {
    status: "error",
    title: "Unable to load data",
    detail:
      error instanceof Error ? error.message : "An unexpected error occurred.",
  };
}
