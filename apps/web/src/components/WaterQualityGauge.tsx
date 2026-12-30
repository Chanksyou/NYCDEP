"use client";

import type { PrimaryWaterMetric } from "@/lib/format";

interface WaterQualityGaugeProps {
  metric: PrimaryWaterMetric;
}

export function WaterQualityGauge({ metric }: WaterQualityGaugeProps) {
  const radius = 44;
  const cx = 60;
  const cy = 54;
  const circumference = Math.PI * radius; // semicircle arc length
  const strokeDashoffset = circumference * (1 - metric.ratio);

  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: "2px" }}>
      <svg
        width="120"
        height="64"
        viewBox="0 0 120 64"
        role="img"
        aria-label={`${metric.label}: ${metric.displayValue} ${metric.units} — ${metric.statusLabel}`}
      >
        <defs>
          <linearGradient id="depAquaArc" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#0066A1" />
            <stop offset="100%" stopColor="#00A5CF" />
          </linearGradient>
        </defs>
        <path
          d={`M ${cx - radius} ${cy} A ${radius} ${radius} 0 0 1 ${cx + radius} ${cy}`}
          fill="none"
          stroke="#E0F5FB"
          strokeWidth="9"
          strokeLinecap="round"
        />
        <path
          d={`M ${cx - radius} ${cy} A ${radius} ${radius} 0 0 1 ${cx + radius} ${cy}`}
          fill="none"
          stroke="url(#depAquaArc)"
          strokeWidth="9"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={strokeDashoffset}
        />
        <text
          x={cx}
          y={cy - 4}
          textAnchor="middle"
          fill="#0A3B5C"
          fontSize="19"
          fontWeight="700"
          fontFamily="var(--font-mono)"
        >
          {metric.displayValue}
        </text>
      </svg>
      <span
        style={{
          fontSize: "0.72rem",
          fontWeight: 600,
          color: "var(--ink-secondary)",
          lineHeight: 1.2,
          textAlign: "center",
        }}
      >
        {metric.units} · {metric.label}
      </span>
    </div>
  );
}
