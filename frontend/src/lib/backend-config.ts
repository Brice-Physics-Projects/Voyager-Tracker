export const DEFAULT_BACKEND_URL = "http://localhost:8000";

export function normalizeBackendUrl(value?: string): string {
  const candidate = value?.trim();

  if (!candidate) {
    return DEFAULT_BACKEND_URL;
  }

  if (candidate.startsWith("/")) {
    return candidate.replace(/\/$/, "") || "/";
  }

  try {
    const url = new URL(candidate);
    if (url.protocol !== "http:" && url.protocol !== "https:") {
      return DEFAULT_BACKEND_URL;
    }
    return url.toString().replace(/\/$/, "");
  } catch {
    return DEFAULT_BACKEND_URL;
  }
}

export const API_BASE_URL = normalizeBackendUrl(
  process.env.NEXT_PUBLIC_API_URL,
);
export const BACKEND_BASE_URL = API_BASE_URL;
