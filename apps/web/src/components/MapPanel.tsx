"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { Crosshair, MapPin, X } from "lucide-react";
import type { AddressDossier } from "@contracts/schema";
import { formatStreetTitle } from "@/lib/format";
import type { MapAssetLayer } from "./OverviewTab";
import {
  buildCircleGeoJson,
  buildMapPins,
  buildOutfallLineGeoJson,
  type MapPinItem,
} from "./mapAssets";
import styles from "./MapPanel.module.css";

interface MapPanelProps {
  dossier: AddressDossier;
  activeLayer: MapAssetLayer;
  onSelectLayer: (layer: MapAssetLayer) => void;
}

const POSITRON_STYLE_URL =
  "https://basemaps.cartocdn.com/gl/positron-gl-style/style.json";

const RADIUS_SOURCE_ID = "dep-basin-radius-src";
const OUTFALL_LINE_SOURCE_ID = "dep-outfall-line-src";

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

function buildMarkerElement(
  pin: MapPinItem,
  isSelected: boolean,
  isFocusedLayer: boolean,
): HTMLButtonElement {
  const el = document.createElement("button");
  el.type = "button";
  el.setAttribute("aria-label", `${pin.badge}: ${pin.title}`);
  el.style.cursor = "pointer";
  el.style.padding = "0";
  el.style.border = "2.5px solid #FFFFFF";
  el.style.background = pin.color;
  el.style.transition = "transform 150ms ease, box-shadow 150ms ease";

  if (pin.kind === "basins") {
    const size = isSelected ? 17 : isFocusedLayer ? 14 : 11;
    el.style.width = `${size}px`;
    el.style.height = `${size}px`;
    el.style.borderRadius = "50%";
    el.style.borderWidth = isFocusedLayer || isSelected ? "2px" : "1.5px";
    el.style.boxShadow = isSelected
      ? "0 0 0 4px rgba(0,165,207,0.35), 0 2px 6px rgba(10,59,92,0.3)"
      : "0 1px 4px rgba(10,59,92,0.28)";
  } else if (pin.kind === "floodnet") {
    const size = isSelected ? 20 : 17;
    el.style.width = `${size}px`;
    el.style.height = `${size}px`;
    el.style.borderRadius = "4px";
    el.style.transform = "rotate(45deg)";
    el.style.boxShadow = isSelected
      ? "0 0 0 4px rgba(194,106,10,0.35), 0 3px 8px rgba(10,59,92,0.35)"
      : "0 0 0 3px rgba(194,106,10,0.18), 0 2px 6px rgba(10,59,92,0.3)";
  } else if (pin.kind === "outfall") {
    const size = isSelected ? 22 : 19;
    el.style.width = `${size}px`;
    el.style.height = `${size}px`;
    el.style.borderRadius = "6px";
    el.style.boxShadow = isSelected
      ? "0 0 0 4px rgba(10,59,92,0.35), 0 3px 8px rgba(10,59,92,0.4)"
      : "0 2px 8px rgba(10,59,92,0.38)";
  } else {
    const size = isSelected ? 19 : 15;
    el.style.width = `${size}px`;
    el.style.height = `${size}px`;
    el.style.borderRadius = "50%";
    el.style.boxShadow = isSelected
      ? "0 0 0 4px rgba(30,130,76,0.32), 0 2px 8px rgba(10,59,92,0.35)"
      : "0 2px 6px rgba(10,59,92,0.28)";
  }
  return el;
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
  const [styleLoaded, setStyleLoaded] = useState(false);
  const [selectedPin, setSelectedPin] = useState<MapPinItem | null>(null);

  const center = dossier.address.coordinates;
  const streetTitle = formatStreetTitle(dossier.address.normalized_label);

  const pins = useMemo<MapPinItem[]>(() => buildMapPins(dossier), [dossier]);

  const counts = useMemo(
    () => ({
      floodnet: dossier.flood_sensors?.length ?? 0,
      basins: dossier.catch_basins.nearby_count_250m ?? 0,
      rain_gardens: dossier.green_infrastructure?.length ?? 0,
      outfall: dossier.nearest_outfall ? 1 : 0,
    }),
    [dossier],
  );

  const layerOptions = useMemo<Array<{ id: MapAssetLayer; label: string; count?: number }>>(
    () => [
      { id: "all", label: "All Assets" },
      { id: "floodnet", label: "FloodNet", count: counts.floodnet },
      { id: "basins", label: "Basins", count: counts.basins },
      { id: "rain_gardens", label: "Rain Gardens", count: counts.rain_gardens },
      { id: "outfall", label: "Outfall", count: counts.outfall },
    ],
    [counts],
  );

  const visiblePins = useMemo(() => {
    if (activeLayer === "all") return pins;
    return pins.filter((p) => p.kind === activeLayer);
  }, [activeLayer, pins]);

  const outfallPin = useMemo(
    () => pins.find((p) => p.kind === "outfall"),
    [pins],
  );

  // Dismiss asset inspector with Escape
  useEffect(() => {
    if (!selectedPin) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setSelectedPin(null);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [selectedPin]);

  // Clear selected pin when switching addresses
  useEffect(() => {
    setSelectedPin(null);
  }, [dossier.address.bbl]);

  // Initialize MapLibre GL once if WebGL is supported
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
          zoom: 15.4,
          attributionControl: { compact: true },
        });
        mapInstance.addControl(
          new maplibregl.NavigationControl({ showCompass: false }),
          "top-right",
        );

        mapInstance.on("style.load", () => {
          if (!mapInstance) return;
          try {
            const style = mapInstance.getStyle();
            for (const layer of style?.layers ?? []) {
              if (
                layer.type === "fill" &&
                layer.id.toLowerCase().includes("water")
              ) {
                mapInstance.setPaintProperty(layer.id, "fill-color", "#7CC8E6");
              }
            }
          } catch {
            // Keep default basemap water style if style lacks fill layer
          }

          // Native GeoJSON source & layers for 250m Catch Basin radius
          if (!mapInstance.getSource(RADIUS_SOURCE_ID)) {
            mapInstance.addSource(RADIUS_SOURCE_ID, {
              type: "geojson",
              data: buildCircleGeoJson(center.lat, center.lon, 250),
            });
            mapInstance.addLayer({
              id: "dep-basin-radius-fill",
              type: "fill",
              source: RADIUS_SOURCE_ID,
              paint: {
                "fill-color": "#00A5CF",
                "fill-opacity": 0.06,
              },
            });
            mapInstance.addLayer({
              id: "dep-basin-radius-stroke",
              type: "line",
              source: RADIUS_SOURCE_ID,
              paint: {
                "line-color": "#00A5CF",
                "line-width": 1.5,
                "line-dasharray": [4, 4],
                "line-opacity": 0.65,
              },
            });
          }

          // Native GeoJSON source & layer for parcel -> nearest outfall flow line
          if (!mapInstance.getSource(OUTFALL_LINE_SOURCE_ID)) {
            mapInstance.addSource(OUTFALL_LINE_SOURCE_ID, {
              type: "geojson",
              data: { type: "FeatureCollection", features: [] },
            });
            mapInstance.addLayer({
              id: "dep-outfall-flow-line",
              type: "line",
              source: OUTFALL_LINE_SOURCE_ID,
              paint: {
                "line-color": "#0A3B5C",
                "line-width": 2,
                "line-dasharray": [5, 4],
                "line-opacity": 0.55,
              },
            });
          }

          setStyleLoaded(true);
        });

        mapRef.current = mapInstance;
        setWebglReady(true);
      } catch {
        setWebglReady(false);
      }
    });

    return () => {
      cancelled = true;
      setStyleLoaded(false);
      markersRef.current.forEach((m) => m.remove());
      markersRef.current = [];
      mapInstance?.remove();
      mapRef.current = null;
    };
    // Initialize map once; recenter, GeoJSON overlays, and markers update in dedicated effects
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Sync native GeoJSON overlays (250m basin radius + outfall drainage vector)
  useEffect(() => {
    const map = mapRef.current;
    if (!webglReady || !styleLoaded || !map) return;

    const radiusSrc = map.getSource(RADIUS_SOURCE_ID) as
      | import("maplibre-gl").GeoJSONSource
      | undefined;
    if (radiusSrc) {
      radiusSrc.setData(buildCircleGeoJson(center.lat, center.lon, 250));
    }

    const lineSrc = map.getSource(OUTFALL_LINE_SOURCE_ID) as
      | import("maplibre-gl").GeoJSONSource
      | undefined;
    if (lineSrc) {
      const showLine = activeLayer === "all" || activeLayer === "outfall";
      lineSrc.setData(
        buildOutfallLineGeoJson(
          center.lat,
          center.lon,
          showLine ? outfallPin : undefined,
        ),
      );
    }
  }, [activeLayer, center.lat, center.lon, outfallPin, styleLoaded, webglReady]);

  // Frame camera smoothly when switching addresses or selecting a specific asset layer
  useEffect(() => {
    const map = mapRef.current;
    if (!webglReady || !map) return;

    if (activeLayer !== "all" && visiblePins.length > 0) {
      void import("maplibre-gl").then((mod) => {
        if (!mapRef.current) return;
        const bounds = new mod.default.LngLatBounds();
        bounds.extend([center.lon, center.lat]);
        visiblePins.forEach((p) => bounds.extend([p.lon, p.lat]));
        mapRef.current.fitBounds(bounds, {
          padding: { top: 82, right: 64, bottom: 96, left: 64 },
          maxZoom: activeLayer === "basins" ? 16.3 : 15.6,
          duration: 650,
        });
      });
    } else {
      map.flyTo({
        center: [center.lon, center.lat],
        zoom: 15.4,
        duration: 650,
      });
    }
  }, [activeLayer, center.lat, center.lon, visiblePins, webglReady]);

  // Render MapLibre address ripple pin + real DEP asset markers
  useEffect(() => {
    const map = mapRef.current;
    if (!webglReady || !map) return;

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

      // Interactive DEP asset pins (open rich frosted-glass inspector card on click)
      visiblePins.forEach((pin) => {
        const el = buildMarkerElement(
          pin,
          selectedPin?.id === pin.id,
          activeLayer === pin.kind,
        );
        el.addEventListener("click", (evt) => {
          evt.stopPropagation();
          setSelectedPin(pin);
        });

        const marker = new maplibregl.Marker({ element: el })
          .setLngLat([pin.lon, pin.lat])
          .addTo(map);
        markersRef.current.push(marker);
      });
    });

    return () => {
      active = false;
    };
  }, [
    activeLayer,
    center.lat,
    center.lon,
    dossier.address.bbl,
    dossier.address.borough,
    selectedPin?.id,
    streetTitle,
    visiblePins,
    webglReady,
  ]);

  function handleRecenter() {
    onSelectLayer("all");
    setSelectedPin(null);
    mapRef.current?.flyTo({
      center: [center.lon, center.lat],
      zoom: 15.4,
      duration: 500,
    });
  }

  return (
    <section
      className={styles.wrapper}
      aria-label="Interactive NYC DEP water infrastructure map"
    >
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
            <span>Basins (250m)</span>
          </span>
          <span className={styles.legendItem}>
            <span className={`${styles.dot} ${styles.dotOutfall}`} />
            <span>Outfall</span>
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

            {/* Outfall flow line */}
            {outfallPin && (activeLayer === "all" || activeLayer === "outfall") && (() => {
              const ox = Math.max(52, Math.min(548, 300 + (outfallPin.lon - center.lon) * 32000));
              const oy = Math.max(66, Math.min(420, 240 - (outfallPin.lat - center.lat) * 32000));
              return (
                <line
                  x1="300"
                  y1="240"
                  x2={ox}
                  y2={oy}
                  stroke="#0A3B5C"
                  strokeWidth="2"
                  strokeDasharray="5 4"
                  strokeOpacity="0.55"
                />
              );
            })()}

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

            {/* Plotted real DEP asset markers */}
            {visiblePins.map((pin) => {
              const dx = (pin.lon - center.lon) * 32000;
              const dy = -(pin.lat - center.lat) * 32000;
              const x = Math.max(52, Math.min(548, 300 + dx));
              const y = Math.max(66, Math.min(420, 240 + dy));
              const r = pin.kind === "basins" ? 5.5 : pin.kind === "outfall" ? 9 : 7.5;
              return (
                <g
                  key={pin.id}
                  role="button"
                  tabIndex={0}
                  aria-label={`${pin.badge}: ${pin.title}`}
                  style={{ cursor: "pointer" }}
                  onClick={() => setSelectedPin(pin)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" || e.key === " ") {
                      e.preventDefault();
                      setSelectedPin(pin);
                    }
                  }}
                >
                  <circle
                    cx={x}
                    cy={y}
                    r={r}
                    fill={pin.color}
                    stroke="#FFFFFF"
                    strokeWidth="2"
                  />
                  <title>{pin.title}</title>
                </g>
              );
            })}
          </svg>
        </div>
      )}

      {/* Rich Frosted-Glass DEP Asset Inspector Card (Works in WebGL + SVG modes) */}
      {selectedPin && (
        <aside
          className={styles.assetCard}
          role="dialog"
          aria-label={`DEP Asset Details: ${selectedPin.title}`}
        >
          <div className={styles.assetCardTop}>
            <div className={styles.assetBadges}>
              <span
                className={styles.assetTypeBadge}
                style={{ backgroundColor: selectedPin.color }}
              >
                {selectedPin.badge}
              </span>
              <span className={styles.assetSourceChip}>{selectedPin.sourceId}</span>
            </div>
            <button
              type="button"
              className={styles.assetCloseBtn}
              onClick={() => setSelectedPin(null)}
              aria-label="Close asset details"
            >
              <X size={14} aria-hidden="true" />
            </button>
          </div>

          <div className={styles.popupTitle}>{selectedPin.title}</div>
          <div className={styles.popupSubtitle}>
            <MapPin size={12} aria-hidden="true" />
            <span>{selectedPin.subtitle}</span>
          </div>

          <dl className={styles.assetFactsGrid}>
            {selectedPin.facts.map((f) => (
              <div key={f.label} className={styles.assetFact}>
                <dt>{f.label}</dt>
                <dd className="mono-num">{f.value}</dd>
              </div>
            ))}
          </dl>

          {selectedPin.note && (
            <p className={styles.assetNote}>{selectedPin.note}</p>
          )}
        </aside>
      )}

      {/* Frosted-Glass Bottom-End Layer Switcher */}
      <div className={styles.layerDock} role="group" aria-label="Map layer switcher">
        {layerOptions.map((opt) => (
          <button
            key={opt.id}
            type="button"
            className={`${styles.layerBtn} ${activeLayer === opt.id ? styles.layerBtnActive : ""}`}
            aria-pressed={activeLayer === opt.id}
            onClick={() => {
              setSelectedPin(null);
              onSelectLayer(opt.id);
            }}
          >
            <span>{opt.label}</span>
            {opt.count !== undefined && (
              <span
                className={`${styles.layerCount} ${activeLayer === opt.id ? styles.layerCountActive : ""}`}
              >
                {opt.count}
              </span>
            )}
          </button>
        ))}
      </div>
    </section>
  );
}
