import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { WaterGuide } from "@/components/WaterGuide";
import { BOROUGH_PRESETS } from "@/lib/fixtures";

const dossier = BOROUGH_PRESETS[2].dossier;

describe("Water guide", () => {
  it("routes each symptom to the corresponding NYC311 service", async () => {
    const user = userEvent.setup();
    render(<WaterGuide dossier={dossier} demo />);
    for (const name of ["Brown or rusty", "Blue or green", "Cloudy or milky", "Odor or taste"]) {
      await user.click(screen.getByRole("button", { name }));
      expect(screen.getByRole("link", { name: /Report a water change/ })).toHaveAttribute(
        "href", "https://portal.311.nyc.gov/article/?kanumber=KA-01402",
      );
    }
    await user.click(screen.getByRole("button", { name: "Low or no flow" }));
    expect(screen.getByRole("link", { name: /pressure help/ })).toHaveAttribute(
      "href", expect.stringContaining("KA-01405"),
    );
    await user.click(screen.getByRole("button", { name: "Lead concerns" }));
    expect(screen.getByRole("link", { name: /Request a free lead/ })).toHaveAttribute(
      "href", expect.stringContaining("KA-01403"),
    );
    expect(screen.getByText(/prepaid label/)).toBeVisible();
  });

  it("separates demo samples from a live address and avoids faucet conclusions", async () => {
    const user = userEvent.setup();
    const { rerender } = render(<WaterGuide dossier={dossier} demo />);
    expect(screen.getByText(/cannot establish/)).toBeVisible();
    await user.click(screen.getByText("Borough water samples"));
    expect(screen.getByText(/Chlorine - Free Residual/)).toBeVisible();
    await user.click(screen.getByText("Nearby water reports"));
    expect(screen.getByText(/Water Maintenance/)).toBeVisible();
    rerender(<WaterGuide dossier={dossier} demo={false} />);
    expect(screen.queryByText(/Chlorine - Free Residual/)).toBeNull();
    expect(screen.queryByText(/Water Maintenance/)).toBeNull();
    expect(screen.getByText(/Service line record unavailable/)).toBeVisible();
  });
});
