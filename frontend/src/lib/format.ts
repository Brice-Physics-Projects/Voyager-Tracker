export function formatTimestamp(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return `${new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "medium",
    timeZone: "UTC",
  }).format(date)} UTC`;
}

export function formatNumber(value: number, maximumFractionDigits = 2): string {
  return new Intl.NumberFormat(undefined, {
    maximumFractionDigits,
  }).format(value);
}

export function formatDuration(seconds: number): string {
  if (seconds < 3600) {
    return `${formatNumber(seconds)} seconds`;
  }
  const hours = seconds / 3600;
  return `${formatNumber(hours)} hours`;
}

export function formatCacheStatus(status: "current" | "stale"): string {
  return status === "stale" ? "Stale cached data" : "Server cache: current";
}
