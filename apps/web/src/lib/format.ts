import type { AddressDossier, WaterQualityReading } from "@contracts/schema";

export function formatStreetTitle(normalizedLabel: string): string {
  const firstSegment = normalizedLabel.split(",")[0]?.trim() || normalizedLabel;
  return firstSegment
    .toLowerCase()
    .replace(/\b([a-z])/g, (m) => m.toUpperCase())
    .replace(/\b(Plns)\b/gi, "Plains")
    .replace(/\b(Fr)\b/gi, "Father")
    .replace(/\b(St)\b/gi, "St")
    .replace(/\b(Rd)\b/gi, "Rd")
    .replace(/\b(Blvd)\b/gi, "Blvd");
}

export function formatShortDate(isoString?: string | null): string {
  if (!isoString) return "Date unavailable";
  const parsed = new Date(isoString);
  if (Number.isNaN(parsed.getTime())) return isoString.slice(0, 10);
  return parsed.toLocaleDateString("en-US", {
    year: "numeric", month: "short",
    day: "numeric",
    timeZone: "UTC",
  });
}

export function formatDistance(meters?: number | null): string {
  if (meters == null || Number.isNaN(meters)) return "—";
  if (meters >= 1000) {
    return `${(meters / 1000).toFixed(1)} km`;
  }
  return `${Math.round(meters)} m`;
}

export function extractPrimaryWaterMetric(dossier: AddressDossier) {
  const readings: WaterQualityReading[] = dossier.water_quality.latest_readings ?? [];
  const reading = readings.find(r => /chlorine/i.test(r.analyte) && r.value.trim())
    ?? readings.find(r => r.value.trim());
  if (!reading) return null;
  return {
    label: reading.analyte,
    displayValue: reading.value,
    units: reading.units,
    sampleDate: formatShortDate(reading.sample_datetime),
  };
}
