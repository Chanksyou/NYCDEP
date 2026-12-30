import type { AddressDossier, OutfallSummary } from "@contracts/schema";
import { formatDistance } from "@/lib/format";

export type MapPinKind = "rain_gardens" | "floodnet" | "basins" | "outfall";

export interface MapPinFact {
  label: string;
  value: string;
}

export interface MapPinItem {
  id: string;
  kind: MapPinKind;
  lat: number;
  lon: number;
  title: string;
  subtitle: string;
  badge: string;
  sourceId: string;
  color: string;
  facts: MapPinFact[];
  note?: string;
  isExactCoord: boolean;
}

function fallbackOffset(
  lat: number,
  lon: number,
  distanceMeters: number,
  bearingDeg: number,
): { lat: number; lon: number } {
  const clamped = Math.min(distanceMeters, 900);
  const rad = (bearingDeg * Math.PI) / 180;
  const dLat = (clamped * Math.cos(rad)) / 111320;
  const dLon =
    (clamped * Math.sin(rad)) / (111320 * Math.cos((lat * Math.PI) / 180));
  return { lat: lat + dLat, lon: lon + dLon };
}

export function buildMapPins(dossier: AddressDossier): MapPinItem[] {
  const center = dossier.address.coordinates;
  const items: MapPinItem[] = [];

  // 1. DEP Green Infrastructure (df32-vzax) — real coordinates
  (dossier.green_infrastructure ?? []).forEach((gi) => {
    items.push({
      id: `gi-${gi.asset_id}`,
      kind: "rain_gardens",
      lat: gi.coordinates.lat,
      lon: gi.coordinates.lon,
      title: gi.asset_type,
      subtitle: gi.project_name ?? `DEP Asset #${gi.asset_id}`,
      badge: "Green Infrastructure",
      sourceId: "df32-vzax",
      color: "#1E824C",
      isExactCoord: true,
      facts: [
        { label: "Status", value: gi.status },
        { label: "Distance", value: formatDistance(gi.distance_meters) },
        { label: "Sewer Type", value: gi.sewer_type ?? "NYC Sewer" },
        { label: "Asset ID", value: gi.asset_id },
      ],
    });
  });

  // 2. FloodNet Street Flood Sensors (kb2e-tjy3 + aq7i-eu5q) — real coordinates
  (dossier.flood_sensors ?? []).forEach((sensor, idx) => {
    const pos =
      sensor.coordinates ??
      fallbackOffset(center.lat, center.lon, sensor.distance_meters, 45 + idx * 115);
    const depthText =
      sensor.max_depth_inches != null ? `${sensor.max_depth_inches} in` : "0 in recorded";
    items.push({
      id: `fn-${sensor.deployment_id}`,
      kind: "floodnet",
      lat: pos.lat,
      lon: pos.lon,
      title: sensor.sensor_name,
      subtitle: `FloodNet Sensor · ${sensor.deployment_id}`,
      badge: "FloodNet Sensor",
      sourceId: "kb2e-tjy3",
      color: "#C26A0A",
      isExactCoord: Boolean(sensor.coordinates),
      facts: [
        { label: "Distance", value: formatDistance(sensor.distance_meters) },
        { label: "Recorded Events", value: String(sensor.recent_event_count ?? 0) },
        { label: "Peak Depth", value: depthText },
        { label: "Latest Event", value: sensor.last_event_date ?? "None logged" },
      ],
      note: sensor.elevation_offset_note ?? undefined,
    });
  });

  // 3. NYCDEP Citywide Catch Basins (2w2g-fk3i) — up to 30 real street-corner drains
  const basinPoints = dossier.catch_basins.nearby_points ?? [];
  if (basinPoints.length > 0) {
    basinPoints.forEach((pt) => {
      items.push({
        id: `cb-${pt.unit_id}`,
        kind: "basins",
        lat: pt.coordinates.lat,
        lon: pt.coordinates.lon,
        title: `Catch Basin ${pt.unit_id}`,
        subtitle: "NYCDEP Stormwater Street Drain",
        badge: "Catch Basin",
        sourceId: "2w2g-fk3i",
        color: "#00A5CF",
        isExactCoord: true,
        facts: [
          { label: "Distance", value: formatDistance(pt.distance_meters) },
          { label: "Within 250 m", value: `${dossier.catch_basins.nearby_count_250m ?? basinPoints.length} basins` },
          { label: "Unit ID", value: pt.unit_id },
        ],
        note: "Report clogged or flooded street catch basins to NYC DEP via 311.",
      });
    });
  } else if ((dossier.catch_basins.nearby_count_250m ?? 0) > 0) {
    const pos = fallbackOffset(
      center.lat,
      center.lon,
      dossier.catch_basins.nearest_distance_meters ?? 45,
      215,
    );
    items.push({
      id: `cb-${dossier.catch_basins.nearest_unit_id ?? "nearest"}`,
      kind: "basins",
      lat: pos.lat,
      lon: pos.lon,
      title: `Catch Basin ${dossier.catch_basins.nearest_unit_id ?? ""}`.trim(),
      subtitle: "Nearest DEP Street Drain",
      badge: "Catch Basin",
      sourceId: "2w2g-fk3i",
      color: "#00A5CF",
      isExactCoord: false,
      facts: [
        { label: "Nearest", value: formatDistance(dossier.catch_basins.nearest_distance_meters) },
        { label: "Within 250 m", value: `${dossier.catch_basins.nearby_count_250m} basins` },
      ],
    });
  }

  // 4. Nearest DEP Citywide Outfall (8rjn-kpsh) — real waterfront coordinates
  if (dossier.nearest_outfall) {
    const of: OutfallSummary = dossier.nearest_outfall;
    const pos = of.coordinates ?? fallbackOffset(center.lat, center.lon, 520, 310);
    items.push({
      id: `of-${of.unit_id}`,
      kind: "outfall",
      lat: pos.lat,
      lon: pos.lon,
      title: `DEP Outfall ${of.unit_id}`,
      subtitle: of.receiving_water ?? "NYC Receiving Waterway",
      badge: of.outfall_type ?? "DEP Outfall",
      sourceId: "8rjn-kpsh",
      color: "#0A3B5C",
      isExactCoord: Boolean(of.coordinates),
      facts: [
        { label: "Outfall Type", value: of.outfall_type ?? "DEP Outfall" },
        { label: "Receiving Water", value: of.receiving_water ?? "NYC Waterway" },
        { label: "WRRF Plant", value: of.treatment_plant ?? "NYC DEP WRRF" },
        { label: "Distance", value: formatDistance(of.distance_meters) },
      ],
      note: "Shows the nearest NYC DEP sewer/stormwater outfall on the local waterway.",
    });
  }

  return items;
}

export function buildCircleGeoJson(
  lat: number,
  lon: number,
  radiusMeters: number,
  steps = 64,
): GeoJSON.FeatureCollection {
  const ring: [number, number][] = [];
  const cosLat = Math.cos((lat * Math.PI) / 180);
  for (let i = 0; i <= steps; i += 1) {
    const angle = (i / steps) * 2 * Math.PI;
    const dLat = (radiusMeters * Math.cos(angle)) / 111320;
    const dLon = (radiusMeters * Math.sin(angle)) / (111320 * cosLat);
    ring.push([lon + dLon, lat + dLat]);
  }
  return {
    type: "FeatureCollection",
    features: [
      {
        type: "Feature",
        properties: { radiusMeters },
        geometry: {
          type: "Polygon",
          coordinates: [ring],
        },
      },
    ],
  };
}

export function buildOutfallLineGeoJson(
  lat: number,
  lon: number,
  outfallPin: MapPinItem | undefined,
): GeoJSON.FeatureCollection {
  if (!outfallPin) {
    return { type: "FeatureCollection", features: [] };
  }
  return {
    type: "FeatureCollection",
    features: [
      {
        type: "Feature",
        properties: { unitId: outfallPin.title },
        geometry: {
          type: "LineString",
          coordinates: [
            [lon, lat],
            [outfallPin.lon, outfallPin.lat],
          ],
        },
      },
    ],
  };
}
