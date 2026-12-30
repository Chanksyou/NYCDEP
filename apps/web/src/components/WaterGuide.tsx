"use client";

import { useState, useRef } from "react";
import { Cloud, Droplet, FlaskConical, Gauge, Palette, Wind } from "lucide-react";
import type { AddressDossier, LeadStatus } from "@contracts/schema";
import { retrievalTime, sourceLabel } from "@/lib/sourceStatus";
import styles from "./WaterGuide.module.css";

const faq = "https://www.nyc.gov/site/dep/water/drinking-water-frequently-asked-questions.page";
const kit = "https://www.nyc.gov/site/dep/water/lead-in-drinking-water-test-kit.page";
const nyc311 = "https://portal.311.nyc.gov/article/?kanumber=";
const discolored = "Don’t drink visibly discolored water. Report the change to 311.";

const topics = [
  {
    label: "Brown or rusty", icon: Droplet,
    action: discolored,
    detail: "Note whether it started suddenly or keeps recurring. Work on a water main can stir up sediment. Recurring color can also come from pipes or a water heater in the building. Let management know if it persists.",
  },
  {
    label: "Cloudy or milky", icon: Cloud,
    action: "Fill a clear glass and watch whether the cloudiness clears quickly.",
    detail: "Tiny air bubbles can make water look milky for a short time. Tell 311 how long it lasts and which taps are affected. Avoid drinking visibly discolored water.",
  },
  {
    label: "Blue or green", icon: Palette,
    action: discolored,
    detail: "Check whether you see the color in a clear glass or only as a stain on a fixture. Note the affected taps and when it started. Color alone can’t identify the cause.",
  },
  {
    label: "Odor or taste", icon: Wind,
    action: "Report a new smell or taste to 311. Describe what changed and when.",
    detail: "DEP uses chlorine for disinfection. Its smell can be stronger in warm weather, but the cause of a new odor at your tap needs investigation.",
  },
  {
    label: "Low or no flow", icon: Gauge,
    action: "Check which taps are affected and whether neighbors have the same problem.",
    detail: "Renting? Contact the superintendent or landlord first and record when you called. If unresolved, use the tenant option at NYC311. Owners can use the property owner option for building-wide pressure problems.",
  },
  {
    label: "Lead concerns", icon: FlaskConical,
    action: "Test the water at your tap. You can’t see, smell or taste lead.",
    detail: "Pipes, solder and fixtures inside a building can add lead even when the service line is recorded as non-lead.",
  },
] as const;

const serviceLine: Record<LeadStatus, string> = {
  lead: "Records identify a lead service line.",
  potential_lead: "Records indicate possible lead. The material is unconfirmed.",
  galvanized_requiring_replacement: "Records identify a galvanized line requiring replacement.",
  unknown: "The pipe material is unknown.",
  not_lead: "Records identify the line as non-lead.",
};

type Props = { dossier: AddressDossier; demo: boolean };

function WaterRecords({ dossier, demo }: Props) {
  function available(id: string) {
    const status = sourceLabel(dossier, id);
    return status === "Retrieved" || (demo && status === "Demo");
  }
  function stamp(id: string) {
    const source = dossier.sources?.find(s => s.source_id === id);
    const date = source && retrievalTime(source);
    return <small>{sourceLabel(dossier, id)}{date && " · " + date}</small>;
  }
  const readings = available("bkwf-xfky") ? dossier.water_quality.latest_readings : [];
  const requests = available("erm2-nwe9")
    ? Object.entries(dossier.complaints_311.top_complaint_types ?? {})
      .filter(([type]) => /water|hydrant|pressure/i.test(type))
    : [];

  return (
    <section className={styles.records} aria-label="Water records">
      <h3>{demo ? "Example water records" : "Water records"}</h3>
      <p><strong>Street-to-building pipe</strong> · {available("jqfp-uff7")
        ? serviceLine[dossier.lead_service_line.status]
        : "Service line record unavailable."}<br />{stamp("jqfp-uff7")}</p>
      <p>These records cannot establish whether water at your faucet is safe.</p>
      <details>
        <summary>Borough water samples</summary>
        {stamp("bkwf-xfky")}
        {readings?.length ? readings.map((r,i) => (
          <p key={i}>
            {r.analyte} · <strong>{r.value || "No result"} {r.units}</strong><br />
            {r.site_station} · {r.sample_datetime.slice(0, 10) || "Date unavailable"}
          </p>
        )) : <p>No sample results available.</p>}
        <a href="https://data.cityofnewyork.us/d/bkwf-xfky">DEP distribution samples</a>
      </details>
      <details>
        <summary>Nearby water reports</summary>
        {stamp("erm2-nwe9")}
        <p>Selected 311 categories within 400 m over 90 days. These reports cannot confirm an active break or explain a change at your tap.</p>
        {requests.length ? requests.map(([type, count]) => (
          <p key={type}>{type} · <strong>{count}</strong></p>
        )) : <p>No water categories available in this summary.</p>}
        <a href="https://data.cityofnewyork.us/d/erm2-nwe9">NYC311 service requests</a>
      </details>
    </section>
  );
}

export function WaterGuide({ dossier, demo }: Props) {
  const [selected, select] = useState<typeof topics[number] | null>(null);
  const result = useRef<HTMLDivElement>(null);
  const lead = selected?.label === "Lead concerns";
  const pressure = selected?.label === "Low or no flow";
  return (
    <section className={styles.guide} aria-label="Drinking water guide" lang="en" dir="ltr">
      <h2>What’s happening with your water?</h2>
      <div className={styles.options}>
        {topics.map(topic => (
          <button type="button" key={topic.label} aria-pressed={selected === topic}
            onClick={() => {
              select(topic);
              if (window.innerWidth < 768) requestAnimationFrame(() =>
                result.current?.scrollIntoView?.({block:"center"}));
            }}>
            <topic.icon size={18} aria-hidden="true" />{topic.label}
          </button>
        ))}
      </div>
      <div ref={result} aria-live="polite" aria-atomic="true">
        {selected && <div className={styles.next}>
          <strong>{selected.action}</strong>
          <p>{selected.detail}</p>
          {lead ? <>
            <ol>
              <li>Order a free kit for your NYC home through NYC311 or call 311.</li>
              <li>Collect samples following the kit instructions and complete the enclosed form.</li>
              <li>Mail the bottles and form using the prepaid label. DEP mails your results.</li>
            </ol>
            <a className={styles.action} href={nyc311 + "KA-01403"}>Request a free lead test kit</a>
            <a href={kit}>DEP sampling instructions and translations</a>
          </> : <>
            <a className={styles.action} href={nyc311 + (pressure ? "KA-01405" : "KA-01402")}>
              {pressure ? "Get pressure help from NYC311" : "Report a water change to NYC311"}
            </a>
            {!pressure && <a href={faq}>DEP drinking water guidance</a>}
          </>}
        </div>}
      </div>
      <WaterRecords dossier={dossier} demo={demo} />
      {!lead && <a href={nyc311 + "KA-01403"}>Request a free residential lead test kit</a>}
    </section>
  );
}
