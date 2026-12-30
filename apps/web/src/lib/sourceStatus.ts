import type { SourceFreshness, AddressDossier } from "@contracts/schema";

export function statusOf(source?: SourceFreshness) {
  if (!source || source.status === "unavailable" || source.note?.startsWith("upstream_error"))
    return "Unavailable";
  if (source.status === "fixture") return "Demo";
  if (source.status === "degraded") return "Delayed";
  return "Retrieved";
}

export function sourceLabel(dossier: AddressDossier, id: string) {
  return statusOf(dossier.sources?.find(s => s.source_id === id));
}

export function retrievalTime(source: SourceFreshness) {
  const date = new Date(source.fetched_at_utc);
  if (["Demo", "Unavailable"].includes(statusOf(source)) || !Number.isFinite(+date)) return "";
  return date.toLocaleString("en-US", {timeZone:"America/New_York", month:"short",
    day:"numeric", year:"numeric", hour:"numeric", minute:"2-digit", timeZoneName:"short"});
}
