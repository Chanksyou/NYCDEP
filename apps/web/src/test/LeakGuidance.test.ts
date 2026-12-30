import { describe, expect, it } from "vitest";
import { evaluateLeakForgivenessOffline } from "@/lib/offlineRules";

describe("Leak guidance without a server", () => {
  it.each([true, false])("does not assume eligibility with repair proof = %s", (proof) => {
    const result = evaluateLeakForgivenessOffline({
      sudden_unexpected_leak: true,
      leak_repaired_with_proof: proof,
      bill_exceeds_normal_usage: true,
    });
    expect(result.outcome).toBe("needs_verification");
    expect(result.summary).toMatch(/200%.*150%/);
    expect(result.next_steps?.join(" ")).toMatch(/120 days.*AMR.*two years/);
    expect(result.citations?.[0].url).toContain("/leak-forgiveness-program.page");
  });
});
