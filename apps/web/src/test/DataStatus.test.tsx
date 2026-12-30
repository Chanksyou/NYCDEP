import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it, vi } from "vitest";
import * as api from "@/lib/api";
import { BOROUGH_PRESETS, FALLBACK_LL35_MODEL_CARD } from "@/lib/fixtures";
import { extractPrimaryWaterMetric } from "@/lib/format";
import { statusOf, retrievalTime } from "@/lib/sourceStatus";
import { MyBlockApp } from "@/components/MyBlockApp";

it("keeps demo state after a successful governance request and failed address lookup", async () => {
  const trust = vi.spyOn(api, "fetchLL35Card").mockResolvedValue({
    data: FALLBACK_LL35_MODEL_CARD, mode: "live",
  });
  const user = userEvent.setup();
  render(<MyBlockApp />);
  await user.type(screen.getByRole("searchbox"), "Unresolved address{Enter}");
  expect(await screen.findByText(/Address unavailable/)).toHaveTextContent("Demonstration");
  expect(screen.getByText("Demonstration map")).toBeInTheDocument();
  trust.mockRestore();
});

it("does not manufacture water results or freshness", () => {
  const dossier = BOROUGH_PRESETS[0].dossier;
  expect(extractPrimaryWaterMetric({...dossier, water_quality: { latest_readings: [] }})).toBeNull();
  const source = {...dossier.sources![0], status: "degraded" as const};
  expect(statusOf(source)).toBe("Delayed");
  expect(statusOf(undefined)).toBe("Unavailable");
  expect(retrievalTime({...source, note: "upstream_error:Timeout"})).toBe("");
});
