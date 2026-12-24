export function formatTimestamp(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString();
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
