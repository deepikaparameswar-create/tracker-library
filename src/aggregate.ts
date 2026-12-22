import type { TrackerRecord, Count } from "./types.js";

export function aggregateBy<K extends "status" | "category" | "owner">(
  records: readonly TrackerRecord[],
  key: K,
): Array<Count<TrackerRecord[K]>> {
  const counts = new Map<TrackerRecord[K], number>();

  for (const record of records) {
    const value = record[key];
    counts.set(value, (counts.get(value) ?? 0) + 1);
  }

  return Array.from(counts, ([value, count]) => ({
    key: value,
    count,
  })).sort((a, b) => b.count - a.count || (a.key < b.key ? -1 : a.key > b.key ? 1 : 0));
}