import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { MyBlockApp } from "@/components/MyBlockApp";

describe("MyBlock DEP Civic Frontend", () => {
  it("renders initial Brooklyn dossier and switches cleanly across all 5 boroughs", async () => {
    const user = userEvent.setup();
    render(<MyBlockApp />);

    // Default Brooklyn Gowanus dossier
    expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(
      /450 Union Street/i,
    );
    expect(screen.getByText(/EJNYC Area/i)).toBeInTheDocument();
    expect(screen.getByText(/Free Test Kit/i)).toBeInTheDocument();

    // Expand Tap Water lab readings
    await user.click(screen.getByRole("button", { name: /View lab readings/i }));
    expect(within(screen.getByRole('table')).getByText(/Chlorine - Free Residual/i)).toBeInTheDocument();

    // Switch to Queens HQ
    await user.click(screen.getByRole("button", { name: "Queens HQ" }));
    await waitFor(() => {
      expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(
        /59-17 Junction Boulevard/i,
      );
    });
    expect(screen.getByText("Non-Lead")).toBeInTheDocument();

    // Switch to Bronx (active free LSL replacement zone)
    await user.click(screen.getByRole("button", { name: "Bronx" }));
    await waitFor(() => {
      expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(
        /3915 White Plains Road/i,
      );
    });
    expect(screen.getByText(/Free Replacement Zone/i)).toBeInTheDocument();

    // Switch to Manhattan
    await user.click(screen.getByRole("button", { name: "Manhattan" }));
    await waitFor(() => {
      expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(
        /215 West 125 Street/i,
      );
    });

    // Switch to Staten Island
    await user.click(screen.getByRole("button", { name: "Staten Is." }));
    await waitFor(() => {
      expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(
        /17 Father Capodanno Boulevard/i,
      );
    });
  });

  it("flips document direction to RTL when Arabic (ar) or Urdu (ur) is selected", async () => {
    const user = userEvent.setup();
    render(<MyBlockApp />);

    const langSelect = screen.getByLabelText(/Select Local Law 30 language/i);
    expect(document.documentElement.dir).toBe("ltr");

    await user.selectOptions(langSelect, "ar");
    expect(document.documentElement.dir).toBe("rtl");
    expect(document.documentElement.lang).toBe("ar");

    await user.selectOptions(langSelect, "ur");
    expect(document.documentElement.dir).toBe("rtl");
    expect(document.documentElement.lang).toBe("ur");

    await user.selectOptions(langSelect, "en");
    expect(document.documentElement.dir).toBe("ltr");
    expect(document.documentElement.lang).toBe("en");
  });

  it("runs deterministic Eligibility screeners (HWAP, Asbestos ACP-7, and 311 Triage)", async () => {
    const user = userEvent.setup();
    render(<MyBlockApp />);

    await user.click(screen.getByRole("tab", { name: /Check Eligibility/i }));

    // Do not silently convert the 158-unit demo property to a qualifying home.
    const units = screen.getByLabelText(/Residential units in property/);
    expect(units).toHaveValue(158);
    await user.clear(units);
    await user.type(units, "2");
    await user.click(screen.getByLabelText("Homeowner"));
    await user.click(screen.getByLabelText("HEAP Benefit"));
    await user.click(
      screen.getByRole("button", { name: /Run Deterministic Check/i }),
    );
    await waitFor(() => {
      expect(screen.getByText(/\$191 \/ yr/i)).toBeInTheDocument();
    });
    expect(screen.getByText(/\[RULE:HWAP-2026\]/i)).toBeInTheDocument();

    // Switch to Asbestos screener (450 Union St built 2025 -> check pre-1987 to test ACP-7 > 25 LF)
    await user.click(screen.getByRole("tab", { name: /Asbestos/i }));
    await user.click(screen.getByLabelText(/Built before Apr 1, 1987/i));
    const lfInput = screen.getByLabelText(/Linear feet/i);
    await user.clear(lfInput);
    await user.type(lfInput, "40");
    await user.click(
      screen.getByRole("button", { name: /Run Deterministic Check/i }),
    );
    await waitFor(() => {
      expect(screen.getByText(/ACP-7 Filing Required/i)).toBeInTheDocument();
    });

    // Switch to Stormwater (USWR) screener (default 22,000 sq ft >= 20,000 triggers permit)
    await user.click(screen.getByRole("tab", { name: /Stormwater \(USWR\)/i }));
    await user.click(
      screen.getByRole("button", { name: /Run Deterministic Check/i }),
    );
    await waitFor(() => {
      expect(
        screen.getByText(/DEP Stormwater Construction Permit & SWPPP Required/i),
      ).toBeInTheDocument();
    });

    // Switch to Smart 311 Triage and test NYPD neighbor noise boundary
    await user.click(screen.getByRole("tab", { name: /Smart 311 Triage/i }));
    await user.selectOptions(
      screen.getByLabelText(/Select civic issue/i),
      "Residential neighbor noise / loud music",
    );
    await user.click(
      screen.getByRole("button", { name: /Run Deterministic Check/i }),
    );
    await waitFor(() => {
      expect(screen.getByText(/NYPD \(NOT NYC DEP\)/i)).toBeInTheDocument();
    });
  });

  it("opens inline Citation Inspector and renders Agency Boundary Refusal Banner in Ask DEP", async () => {
    const user = userEvent.setup();
    render(<MyBlockApp />);

    // Tap quick-ask chip from Overview -> transitions straight to Ask DEP
    await user.click(screen.getByRole("button", { name: /Estimated bill\?/i }));

    await waitFor(() => {
      expect(screen.getByText(/Cited DEP Guidance/i)).toBeInTheDocument();
    });

    // Click citation pill to open inline Citation Inspector
    const citationPill = screen.getByRole("button", {
      name: /\[DOC:dep-amr-estimated-bills-2026\]/i,
    });
    await user.click(citationPill);

    const inspector = screen.getByRole("region", { name: /Citation Inspector/i });
    expect(within(inspector).getByText(/Automated Meter Reading/i)).toBeInTheDocument();
    expect(
      within(inspector).getByRole("link", { name: /Open official source/i }),
    ).toHaveAttribute(
      "href",
      "https://www.nyc.gov/site/dep/pay-my-bills/my-dep-account.page",
    );

    // Trigger Agency Boundary Refusal for residential neighbor noise
    await user.click(
      screen.getByRole("button", { name: /Neighbor playing loud music at 2am/i }),
    );
    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent(
        /Outside NYC DEP Jurisdiction/i,
      );
    });
    expect(
      screen.getByRole("link", { name: /Route to Responsible NYC Agency via 311/i }),
    ).toHaveAttribute("href", "https://portal.311.nyc.gov/");
  });

  it("renders Local Law 35 Trust Drawer with 100% eval ring, ADR-002 tiers, and JSON export", async () => {
    const user = userEvent.setup();
    const createUrlSpy = vi.spyOn(URL, "createObjectURL");
    render(<MyBlockApp />);

    await user.click(screen.getByRole("button", { name: /Trust & Data/i }));

    const dialog = screen.getByRole("dialog", {
      name: /AI Trust & Live Data — Local Law 35/i,
    });
    expect(within(dialog).getByText("100%")).toBeInTheDocument();
    expect(within(dialog).getByText(/Safety Checks Passed/i)).toBeInTheDocument();
    expect(within(dialog).getByText(/50 \/ 50/i)).toBeInTheDocument();
    expect(within(dialog).getAllByText(/30d cache/i).length).toBeGreaterThanOrEqual(2);
    expect(within(dialog).getByText(/24h sync/i)).toBeInTheDocument();
    expect(within(dialog).getByText(/30m sync/i)).toBeInTheDocument();
    expect(within(dialog).getByText("Zero PII")).toBeInTheDocument();
    expect(within(dialog).getByText("US Hosted")).toBeInTheDocument();
    expect(within(dialog).getByText("Open-Weight Ready")).toBeInTheDocument();

    // Verify Download LL35 JSON triggers blob creation
    await user.click(
      within(dialog).getByRole("button", { name: /Download LL35 JSON/i }),
    );
    expect(createUrlSpy).toHaveBeenCalled();
  });

  it("toggles interactive DEP map asset layers and opens the frosted-glass Asset Inspector card", async () => {
    const user = userEvent.setup();
    render(<MyBlockApp />);

    const layerDock = screen.getByRole("group", { name: /Map layer switcher/i });
    expect(within(layerDock).getByRole("button", { name: /Basins/i })).toBeInTheDocument();
    expect(within(layerDock).getByRole("button", { name: /FloodNet/i })).toBeInTheDocument();
    expect(within(layerDock).getByRole("button", { name: /Rain Gardens/i })).toBeInTheDocument();
    expect(within(layerDock).getByRole("button", { name: /Outfall/i })).toBeInTheDocument();

    // Filter to Outfall layer and open its Asset Inspector card
    await user.click(within(layerDock).getByRole("button", { name: /Outfall/i }));
    const outfallPin = screen.getByRole("button", { name: /DEP Outfall/i });
    await user.click(outfallPin);

    const card = screen.getByRole("dialog", { name: /DEP Asset Details/i });
    expect(within(card).getByText("8rjn-kpsh")).toBeInTheDocument();
    expect(within(card).getByText(/Receiving Water/i)).toBeInTheDocument();

    // Close inspector card
    await user.click(within(card).getByRole("button", { name: /Close asset details/i }));
    expect(screen.queryByRole("dialog", { name: /DEP Asset Details/i })).not.toBeInTheDocument();
  });
});
