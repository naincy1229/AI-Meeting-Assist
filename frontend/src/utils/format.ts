export function formatDuration(seconds: number | null): string {
  if (!seconds) return "—";
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  if (h > 0) return `${h}h ${m}m`;
  return `${m}m`;
}

export function formatDate(dateString: string): string {
  return new Date(dateString).toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

export function formatDateTime(dateString: string): string {
  return new Date(dateString).toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function statusColor(status: string): string {
  const map: Record<string, string> = {
    completed: "bg-emerald-500/15 text-emerald-400 border-emerald-500/30",
    processing: "bg-amber-500/15 text-amber-400 border-amber-500/30",
    transcribing: "bg-amber-500/15 text-amber-400 border-amber-500/30",
    summarizing: "bg-amber-500/15 text-amber-400 border-amber-500/30",
    uploaded: "bg-blue-500/15 text-blue-400 border-blue-500/30",
    failed: "bg-red-500/15 text-red-400 border-red-500/30",
    archived: "bg-gray-500/15 text-gray-400 border-gray-500/30",
  };
  return map[status] || map.uploaded;
}

export function priorityColor(priority: string): string {
  const map: Record<string, string> = {
    low: "bg-gray-500/15 text-gray-400",
    medium: "bg-blue-500/15 text-blue-400",
    high: "bg-amber-500/15 text-amber-400",
    urgent: "bg-red-500/15 text-red-400",
  };
  return map[priority] || map.medium;
}
