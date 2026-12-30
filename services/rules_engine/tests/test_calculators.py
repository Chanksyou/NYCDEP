"""Exhaustive boundary & statutory tests for services/rules_engine."""

from __future__ import annotations

import pytest
from dep_contracts import (
    AsbestosInput,
    Borough,
    BuildingContext,
    EligibilityOutcome,
    HWAPInput,
    LeadServiceLineStatus,
    LeadStatus,
    LeakForgivenessInput,
    Triage311Input,
    USWRInput,
)

from .. import (
    evaluate_asbestos,
    evaluate_hwap,
    evaluate_leak_forgiveness,
    evaluate_lsl_guidance,
    evaluate_uswr,
    triage_311,
)


class TestHWAP:
    @pytest.mark.parametrize(
        "benefit_kwargs",
        [
            {"has_heap_benefit": True},
            {"has_sche_exemption": True},
            {"has_dhe_exemption": True},
            {"has_veterans_exemption": True},
        ],
    )
    def test_hwap_4_units_eligible_each_benefit(self, benefit_kwargs: dict[str, bool]) -> None:
        res = evaluate_hwap(
            HWAPInput(residential_units=4, owner_occupied_or_homeowner=True, **benefit_kwargs)
        )
        assert res.outcome == EligibilityOutcome.LIKELY_ELIGIBLE
        assert res.rule_id == "DEP-HWAP-2026-ELIGIBLE"
        assert res.estimated_benefit and "$191" in res.estimated_benefit
        assert res.deterministic is True
        assert res.citations and "nyc.gov/site/dep/pay-my-bills" in res.citations[0].url

    def test_hwap_5_units_not_eligible_boundary(self) -> None:
        res = evaluate_hwap(
            HWAPInput(
                residential_units=5,
                owner_occupied_or_homeowner=True,
                has_heap_benefit=True,
                has_sche_exemption=True,
            )
        )
        assert res.outcome == EligibilityOutcome.NOT_ELIGIBLE
        assert res.rule_id == "DEP-HWAP-2026-INELIGIBLE-UNITS"
        assert res.estimated_benefit is None

    def test_hwap_non_homeowner_not_eligible(self) -> None:
        res = evaluate_hwap(
            HWAPInput(residential_units=2, owner_occupied_or_homeowner=False, has_heap_benefit=True)
        )
        assert res.outcome == EligibilityOutcome.NOT_ELIGIBLE
        assert res.rule_id == "DEP-HWAP-2026-INELIGIBLE-OWNER"

    def test_hwap_no_qualifying_benefit_needs_verification(self) -> None:
        res = evaluate_hwap(HWAPInput(residential_units=1, owner_occupied_or_homeowner=True))
        assert res.outcome == EligibilityOutcome.NEEDS_VERIFICATION
        assert res.rule_id == "DEP-HWAP-2026-NEEDS-BENEFIT"


class TestLeakForgiveness:
    def test_repair_proof_alone_cannot_establish_eligibility(self) -> None:
        res = evaluate_leak_forgiveness(
            LeakForgivenessInput(
                sudden_unexpected_leak=True,
                leak_repaired_with_proof=True,
                bill_exceeds_normal_usage=True,
            )
        )
        assert res.outcome == EligibilityOutcome.NEEDS_VERIFICATION
        assert res.rule_id == "DEP-LEAK-2026-VERIFY"
        assert "200%" in res.summary and "150%" in res.summary
        assert res.estimated_benefit is None
        assert "120 days" in " ".join(res.next_steps)
        assert "two years" in " ".join(res.next_steps)
        assert "leak-forgiveness-program.page" in str(res.citations[0].url)

    def test_pending_repair_needs_verification(self) -> None:
        res = evaluate_leak_forgiveness(
            LeakForgivenessInput(
                sudden_unexpected_leak=True,
                leak_repaired_with_proof=False,
                bill_exceeds_normal_usage=True,
            )
        )
        assert res.outcome == EligibilityOutcome.NEEDS_VERIFICATION
        assert res.rule_id == "DEP-LEAK-2026-PENDING-REPAIR"

    def test_gradual_leak_not_excluded(self) -> None:
        res = evaluate_leak_forgiveness(
            LeakForgivenessInput(
                sudden_unexpected_leak=False,
                leak_repaired_with_proof=False,
                bill_exceeds_normal_usage=True,
            )
        )
        assert res.outcome == EligibilityOutcome.NEEDS_VERIFICATION
        steps = " ".join(res.next_steps)
        assert "AMR" in steps and "plumber’s receipt" in steps
        assert "Estimated" in steps and "running toilet" in steps


class TestAsbestosBoundaries:
    def test_exact_25_lf_and_10_sf_is_acp5_minor(self) -> None:
        res = evaluate_asbestos(
            AsbestosInput(
                will_disturb_acm=True, disturbed_linear_feet=25.0, disturbed_square_feet=10.0
            )
        )
        assert res.rule_id == "DEP-ASBESTOS-ACP5-MINOR"
        assert "ACP-5" in res.required_filing

    def test_25_1_lf_triggers_acp7(self) -> None:
        res = evaluate_asbestos(
            AsbestosInput(
                will_disturb_acm=True, disturbed_linear_feet=25.1, disturbed_square_feet=0.0
            )
        )
        assert res.rule_id == "DEP-ASBESTOS-ACP7-REQUIRED"
        assert "ACP-7" in res.required_filing
        assert "7 calendar days" in res.summary

    def test_10_1_sf_triggers_acp7(self) -> None:
        res = evaluate_asbestos(
            AsbestosInput(
                will_disturb_acm=True, disturbed_linear_feet=0.0, disturbed_square_feet=10.1
            )
        )
        assert res.rule_id == "DEP-ASBESTOS-ACP7-REQUIRED"
        assert "ACP-7" in res.required_filing

    def test_no_disturbance_and_exempt_activity(self) -> None:
        no_dist = evaluate_asbestos(AsbestosInput(will_disturb_acm=False))
        assert no_dist.rule_id == "DEP-ASBESTOS-ACP5-NO-DISTURBANCE"
        assert "ACP-5" in no_dist.required_filing

        post_87 = evaluate_asbestos(
            AsbestosInput(building_built_before_1987=False, will_disturb_acm=False)
        )
        assert post_87.rule_id == "DEP-ASBESTOS-ACP5-POST1987"

        exempt = evaluate_asbestos(
            AsbestosInput(
                will_disturb_acm=True,
                disturbed_linear_feet=5.0,
                disturbed_square_feet=2.0,
                exempt_activity=True,
            )
        )
        assert exempt.rule_id == "DEP-ASBESTOS-ACP5-EXEMPT"


class TestUSWRBoundaries:
    def test_below_both_thresholds(self) -> None:
        res = evaluate_uswr(USWRInput(soil_disturbance_sqft=19999.0, new_impervious_sqft=4999.0))
        assert res.rule_id == "DEP-USWR-BELOW-THRESHOLD"
        assert "No USWR" in res.required_filing

    def test_exact_20000_soil_triggers_uswr(self) -> None:
        res = evaluate_uswr(USWRInput(soil_disturbance_sqft=20000.0, new_impervious_sqft=0.0))
        assert res.rule_id == "DEP-USWR-PERMIT-REQUIRED"
        assert "SWPPP" in res.required_filing

    def test_exact_5000_impervious_triggers_uswr(self) -> None:
        res = evaluate_uswr(USWRInput(soil_disturbance_sqft=0.0, new_impervious_sqft=5000.0))
        assert res.rule_id == "DEP-USWR-PERMIT-REQUIRED"
        assert "SWPPP" in res.required_filing


class TestTriage311:
    def test_residential_neighbor_noise_routes_to_nypd(self) -> None:
        res = triage_311(
            Triage311Input(issue_category="My upstairs neighbor is playing loud music at 2am")
        )
        assert res.rule_id == "DEP-311-ROUTING-NYPD-NOISE"
        assert "NYPD" in res.responsible_agency
        assert res.dep_bureau is None

    def test_construction_noise_routes_to_dep_bec(self) -> None:
        res = triage_311(
            Triage311Input(issue_category="After-hours construction jackhammer noise next door")
        )
        assert res.rule_id == "DEP-311-BEC-NOISE"
        assert res.dep_bureau == "Bureau of Environmental Compliance (BEC)"

    def test_commercial_idling_routes_to_citizens_air(self) -> None:
        res = triage_311(
            Triage311Input(issue_category="Delivery truck idling outside a school for 10 minutes")
        )
        assert res.rule_id == "DEP-311-CITIZENS-AIR-IDLING"
        assert "Citizens Air Complaint Program" in res.channel_name

    def test_water_main_break_emergency(self) -> None:
        res = triage_311(
            Triage311Input(
                issue_category="Water main break flooding the street",
                is_emergency_flood_or_main_break=True,
            )
        )
        assert res.rule_id == "DEP-311-EMERGENCY-BWSO"
        assert res.urgency == "EMERGENCY"

    def test_clogged_catch_basin_routes_to_bwso(self) -> None:
        res = triage_311(Triage311Input(issue_category="Clogged catch basin on corner"))
        assert res.rule_id == "DEP-311-BWSO-SERVICE"
        assert res.dep_bureau == "Bureau of Water and Sewer Operations (BWSO)"


class TestLSLGuidance:
    def test_non_zone_lead_not_automatically_free(self) -> None:
        lsl = LeadServiceLineStatus(
            status=LeadStatus.LEAD,
            raw_material="Lead",
            in_active_free_replacement_zone=False,
        )
        bldg = BuildingContext(year_built=1935, pre_1961_lead_era=True, units_residential=40)
        res = evaluate_lsl_guidance(lsl, bldg, Borough.MANHATTAN)
        assert res.rule_id == "DEP-LSL-2026-NON-ZONE"
        assert res.outcome == EligibilityOutcome.NOT_ELIGIBLE
        assert "private" in res.summary.lower()
        assert "2027" in res.summary

    def test_bronx_cb12_active_zone_requires_postcard(self) -> None:
        lsl = LeadServiceLineStatus(
            status=LeadStatus.POTENTIAL_LEAD,
            raw_material="Potential Lead",
            in_active_free_replacement_zone=True,
        )
        bldg = BuildingContext(year_built=1928, pre_1961_lead_era=True, units_residential=2)
        res = evaluate_lsl_guidance(lsl, bldg, Borough.BRONX)
        assert res.rule_id == "DEP-LSL-2026-ACTIVE-ZONE"
        assert res.outcome == EligibilityOutcome.NEEDS_VERIFICATION
        assert "postcard" in res.summary.lower()

    def test_non_lead_and_unknown_pre_1961(self) -> None:
        non_lead = evaluate_lsl_guidance(
            LeadServiceLineStatus(status=LeadStatus.NOT_LEAD, raw_material="Non-Lead"),
            BuildingContext(year_built=2006, pre_1961_lead_era=False),
            Borough.QUEENS,
        )
        assert non_lead.rule_id == "DEP-LSL-2026-NOT-LEAD"
        assert non_lead.outcome == EligibilityOutcome.NOT_ELIGIBLE

        unknown_old = evaluate_lsl_guidance(
            LeadServiceLineStatus(status=LeadStatus.UNKNOWN),
            BuildingContext(year_built=1940, pre_1961_lead_era=True),
            Borough.BROOKLYN,
        )
        assert unknown_old.rule_id == "DEP-LSL-2026-UNKNOWN-PRE1961"
        assert "1961" in unknown_old.summary
