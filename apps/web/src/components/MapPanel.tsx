"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { Crosshair } from "lucide-react";
import type { AddressDossier } from "@contracts/schema";
import { formatDistance, formatStreetTitle } from "@/lib/format";
import type { MapAssetLayer } from "./OverviewTab";
import styles from "./MapPanel.module.css";

interface MapPanelProps {
  dossier: AddressDossier;
  activeLayer: MapAssetLayer;
  onSelectLayer: (layer: MapAssetLayer) => void;
}

interface MapPinItem {
  id: string;
  kind: "rain_gardens" | "floodnet" | "basins" | "outfall";
  lat: number;
  lon: number;
  title: string;
  detail: string;
  color: string;
}

const POSITRON_STYLE_URL =
  "https://basemaps.cartocdn.com/gl/positron-gl-style/style.json";

const LAYER_OPTIONS: Array<{ id: MapAssetLayer; label: string }> = [
  { id: "all", label: "All Assets" },
  { id: "floodnet", label: "FloodNet" },
  { id: "rain_gardens", label: "Rain Gardens" },
  { id: "outfall", label: "Outfall" },
];

function offsetCoords(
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

function canUseWebGL(): boolean {
  if (typeof window === "undefined" || typeof document === "undefined") {
    return false;
  }
  try {
    const canvas = document.createElement("canvas");
    return Boolean(
      canvas.getContext("webgl2") || canvas.getContext("webgl"),
    );
  } catch {
    return false;
  }
}

export function MapPanel({
  dossier,
  activeLayer,
  onSelectLayer,
}: MapPanelProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<import("maplibre-gl").Map | null>(null);
  const markersRef = useRef<import("maplibre-gl").Marker[]>([]);
  const [webglReady, setWebglReady] = useState(false);
  const [selectedPin, setSelectedPin] = useState<MapPinItem | null>(null);

  const center = dossier.address.coordinates;
  const streetTitle = formatStreetTitle(dossier.address.normalized_label);

  const pins = useMemo<MapPinItem[]>(() => {
    const items: MapPinItem[] = [];

    // Green infrastructure (real coordinates from DEP df32-vzax)
    (dossier.green_infrastructure ?? []).forEach((gi) => {
      items.push({
        id: `gi-${gi.asset_id}`,
        kind: "rain_gardens",
        lat: gi.coordinates.lat,
        lon: gi.coordinates.lon,
        title: `${gi.asset_type} · #${gi.asset_id}`,
        detail: `${gi.project_name ?? "DEP Green Infrastructure"} · ${gi.status} · ${formatDistance(gi.distance_meters)}`,
        color: "#1E824C",
      });
    });

    // FloodNet sensors (placed at deterministic bearings using verified distances)
    (dossier.flood_sensors ?? []).forEach((sensor, idx) => {
      const pos = offsetCoords(
        center.lat,
        center.lon,
        sensor.distance_meters,
        45 + idx * 115,
      );
      items.push({
        id: `fn-${sensor.deployment_id}`,
        kind: "floodnet",
        lat: pos.lat,
        lon: pos.lon,
        title: `FloodNet · ${sensor.sensor_name}`,
        detail: `${formatDistance(sensor.distance_meters)} away · ${sensor.recent_event_count ?? 0} recent events. ${sensor.elevation_offset_note ?? ""}`,
        color: "#C26A0A",
      });
    });

    // Nearest Catch Basin indicator
    if ((dossier.catch_basins.nearby_count_250m ?? 0) > 0) {
      const pos = offsetCoords(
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
        title: `Catch Basin ${dossier.catch_basins.nearest_unit_id ?? ""}`,
        detail: `${dossier.catch_basins.nearby_count_250m} catch basins within 250 m · nearest ${formatDistance(dossier.catch_basins.nearest_distance_meters)}`,
        color: "#00A5CF",
      });
    }

    // Nearest Outfall indicator
    if (dossier.nearest_outfall) {
      const pos = offsetCoords(center.lat, center.lon, 520, 310);
      items.push({
        id: `of-${dossier.nearest_outfall.unit_id}`,
        kind: "outfall",
        lat: pos.lat,
        lon: pos.lon,
        title: `Outfall ${dossier.nearest_outfall.unit_id} (${dossier.nearest_outfall.outfall_type ?? "DEP"})`,
        detail: `Receiving water: ${dossier.nearest_outfall.receiving_water ?? "NYC Waterway"} · ${formatDistance(dossier.nearest_outfall.distance_meters)}`,
        color: "#0A3B5C",
      });
    }

    return items;
  }, [center.lat, center.lon, dossier]);

  const visiblePins = useMemo(() => {
    if (activeLayer === "all") return pins;
    return pins.filter((p) => p.kind === activeLayer);
  }, [activeLayer, pins]);

  // Initialize MapLibre GL if WebGL is supported
  useEffect(() => {
    if (!canUseWebGL() || !containerRef.current) {
      setWebglReady(false);
      return;
    }

    let cancelled = false;
    let mapInstance: import("maplibre-gl").Map | null = null;

    void import("maplibre-gl").then((mod) => {
      if (cancelled || !containerRef.current) return;
      const maplibregl = mod.default;
      try {
        mapInstance = new maplibregl.Map({
          container: containerRef.current,
          style: POSITRON_STYLE_URL,
          center: [center.lon, center.lat],
          zoom: 15.2,
          attributionControl: { compact: true },
        });
        mapInstance.addControl(
          new maplibregl.NavigationControl({ showCompass: false }),
          "top-right",
        );

        mapInstance.on("style.load", () => {
          try {
            const style = mapInstance?.getStyle();
            for (const layer of style?.layers ?? []) {
              if (
                layer.type === "fill" &&
                layer.id.toLowerCase().includes("water")
              ) {
                mapInstance?.setPaintProperty(layer.id, "fill-color", "#7CC8E6");
              }
            }
          } catch {
            // Keep default basemap water style if style lacks fill layer
          }
        });

        mapRef.current = mapInstance;
        setWebglReady(true);
      } catch {
        setWebglReady(false);
      }
    });

    return () => {
      cancelled = true;
      markersRef.current.forEach((m) => m.remove());
      markersRef.current = [];
      mapInstance?.remove();
      mapRef.current = null;
    };
    // Initialize map once; recenter & markers update in dedicated effect
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Fly to selected address and render MapLibre markers
  useEffect(() => {
    setSelectedPin(null);
    const map = mapRef.current;
    if (!webglReady || !map) return;

    map.flyTo({
      center: [center.lon, center.lat],
      zoom: 15.2,
      duration: 650,
    });

    let active = true;
    void import("maplibre-gl").then((mod) => {
      if (!active || !mapRef.current) return;
      const maplibregl = mod.default;

      markersRef.current.forEach((m) => m.remove());
      markersRef.current = [];

      // Concentric aqua water-ripple address pin
      const heroEl = document.createElement("div");
      heroEl.style.width = "36px";
      heroEl.style.height = "36px";
      heroEl.style.position = "relative";
      heroEl.style.display = "grid";
      heroEl.style.placeItems = "center";
      heroEl.innerHTML = `
        <span class="dep-ripple-ring" style="position:absolute;inset:2px;border-radius:50%;border:2px solid #00A5CF;background:rgba(0,165,207,0.18);"></span>
        <span style="position:relative;width:15px;height:15px;border-radius:50%;background:#0066A1;border:3px solid #FFFFFF;box-shadow:0 2px 8px rgba(10,59,92,0.35);"></span>
      `;
      const heroPopup = new maplibregl.Popup({ offset: 18 }).setHTML(
        `<strong>${streetTitle}</strong><div style="font-size:12px;color:#48647A;">BBL ${dossier.address.bbl} · ${dossier.address.borough}</div>`,
      );
      const heroMarker = new maplibregl.Marker({ element: heroEl })
        .setLngLat([center.lon, center.lat])
        .setPopup(heroPopup)
        .addTo(map);
      markersRef.current.push(heroMarker);

      // Asset pins
      visiblePins.forEach((pin) => {
        const el = document.createElement("button");
        el.type = "button";
        el.setAttribute("aria-label", pin.title);
        el.style.width = "16px";
        el.style.height = "16px";
        el.style.borderRadius = "50%";
        el.style.background = pin.color;
        el.style.border = "2.5px solid #FFFFFF";
        el.style.boxShadow = "0 2px 6px rgba(10,59,92,0.28)";
        el.style.cursor = "pointer";
        el.style.padding = "0";

        const popup = new maplibregl.Popup({ offset: 12 }).setHTML(
          `<strong style="color:#0A3B5C;">${pin.title}</strong><div style="font-size:12px;color:#48647A;margin-top:3px;">${pin.detail}</div>`,
        );

        const marker = new maplibregl.Marker({ element: el })
          .setLngLat([pin.lon, pin.lat])
          .setPopup(popup)
          .addTo(map);
        markersRef.current.push(marker);
      });
    });

    return () => {
      active = false;
    };
  }, [center.lat, center.lon, dossier.address.bbl, dossier.address.borough, streetTitle, visiblePins, webglReady]);

  function handleRecenter() {
    mapRef.current?.flyTo({
      center: [center.lon, center.lat],
      zoom: 15.2,
      duration: 500,
    });
    setSelectedPin(null);
  }

  return (
    <section className={styles.wrapper} aria-label="Interactive NYC DEP water infrastructure map">
      <div className={styles.topOverlay}>
        <div className={styles.legendPill}>
          <span className={styles.legendItem}>
            <span className={`${styles.dot} ${styles.dotAddress}`} />
            <span>{streetTitle}</span>
          </span>
          <span className={styles.legendItem}>
            <span className={`${styles.dot} ${styles.dotGarden}`} />
            <span>Rain Gardens</span>
          </span>
          <span className={styles.legendItem}>
            <span className={`${styles.dot} ${styles.dotFlood}`} />
            <span>FloodNet</span>
          </span>
          <span className={styles.legendItem}>
            <span className={`${styles.dot} ${styles.dotBasin}`} />
            <span>Basins</span>
          </span>
        </div>

        <button
          type="button"
          className={styles.recenterBtn}
          onClick={handleRecenter}
          aria-label="Recenter map on selected address"
        >
          <Crosshair size={13} aria-hidden="true" />
          <span>Recenter</span>
        </button>
      </div>

      {/* Live MapLibre GL container */}
      <div
        ref={containerRef}
        className={styles.mapCanvas}
        style={{ display: webglReady ? "block" : "none" }}
      />

      {/* Crisp Interactive SVG Fallback when WebGL is unavailable (e.g. headless CI / jsdom) */}
      {!webglReady && (
        <div className={styles.fallbackSurface} data-testid="map-fallback-canvas">
          <svg
            className={styles.fallbackSvg}
            viewBox="0 0 600 500"
            role="img"
            aria-label={`Neighborhood water infrastructure map centered on ${streetTitle}`}
          >
            {/* Subtle NYC street grid */}
            <defs>
              <pattern id="blockGrid" width="48" height="48" patternUnits="userSpaceOnUse">
                <path
                  d="M 48 0 L 0 0 0 48"
                  fill="none"
                  stroke="#D6E8F2"
                  strokeWidth="1"
                />
              </pattern>
            </defs>
            <rect width="600" height="500" fill="#F2F8FB" />
            <rect width="600" height="500" fill="url(#blockGrid)" />

            {/* Stylized DEP Aqua Waterway ribbon */}
            <path
              d="M -20 390 C 120 340, 210 430, 360 385 C 480 350, 540 310, 620 295 L 620 345 C 530 362, 465 405, 355 435 C 210 475, 115 395, -20 440 Z"
              fill="#7CC8E6"
              fillOpacity="0.52"
            />

            {/* 250m Catch Basin radius ring */}
            <circle
              cx="300"
              cy="240"
              r="118"
              fill="rgba(0, 165, 207, 0.06)"
              stroke="#7CC8E6"
              strokeWidth="1.5"
              strokeDasharray="6 6"
            />

            {/* Concentric aqua ripple marker at address */}
            <circle
              cx="300"
              cy="240"
              r="28"
              fill="rgba(0, 165, 207, 0.16)"
              stroke="#00A5CF"
              strokeWidth="1.5"
              className="dep-ripple-ring"
              style={{ transformOrigin: "300px 240px" }}
            />
            <circle cx="300" cy="240" r="9" fill="#0066A1" stroke="#FFFFFF" strokeWidth="3" />

            {/* Plotted asset markers */}
            {visiblePins.map((pin) => {
              const dx = (pin.lon - center.lon) * 32000;
              const dy = -(pin.lat - center.lat) * 32000;
              const x = Math.max(52, Math.min(548, 300 + dx));
              const y = Math.max(66, Math.min(420, 240 + dy));
              return (
                <g
                  key={pin.id}
                  style={{ cursor: "pointer" }}
                  onClick={() => setSelectedPin(pin)}
                >
                  <circle
                    cx={x}
                    cy={y}
                    r="8"
                    fill={pin.color}
                    stroke="#FFFFFF"
                    strokeWidth="2.5"
                  />
                  <title>{pin.title}</title>
                </g>
              );
            })}
          </svg>

          {selectedPin && (
            <div className={styles.fallbackPopup} role="dialog" aria-label={selectedPin.title}>
              <div className={styles.popupTitle}>{selectedPin.title}</div>
              <div className={styles.popupMeta}>{selectedPin.detail}</div>
            </div>
          )}
        </div>
      )}

      {/* Frosted-Glass Bottom-End Layer Switcher */}
      <div className={styles.layerDock} role="group" aria-label="Map layer switcher">
        {LAYER_OPTIONS.map((opt) => (
          <button
            key={opt.id}
            type="button"
            className={`${styles.layerBtn} ${activeLayer === opt.id ? styles.layerBtnActive : ""}`}
            aria-pressed={activeLayer === opt.id}
            onClick={() => onSelectLayer(opt.id)}
          >
            {opt.label}
          </button>
        ))}
      </div>
    </section>
  );
}
