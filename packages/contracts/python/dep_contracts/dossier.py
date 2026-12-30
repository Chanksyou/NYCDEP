"""Address-level NYC DEP dossier contracts produced by services/geodata."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field

from dep_contracts.common import Borough, Coordinates, SourceFreshness


class LeadStatus(StrEnum):
    LEAD = "lead"
    POTENTIAL_LEAD = "potential_lead"
    GALVANIZED_REQUIRING_REPLACEMENT = "galvanized_requiring_replacement"
    UNKNOWN = "unknown"
    NOT_LEAD = "not_lead"


class AddressResolution(BaseModel):
    query: str
    normalized_label: str
    borough: Borough
    bbl: str = Field(..., pattern=r"^\d{10}$", description="10-digit NYC Borough-Block-Lot")
    bin: str | None = Field(default=None, description="7-digit NYC Building Identification Number")
    zip_code: str | None = None
    community_district: str | None = None
    coordinates: Coordinates


class LeadServiceLineStatus(BaseModel):
    status: LeadStatus
    raw_material: str | None = None
    record_type: str | None = None
    city_owned: bool | None = None
    in_active_free_replacement_zone: bool = False
    replacement_zone_note: str | None = None
    free_test_kit_url: str = "https://www.nyc.gov/site/dep/water/lead-in-household-plumbing.page"


class WaterQualityReading(BaseModel):
    analyte: str
    value: str
    units: str | None = None
    sample_datetime: str
    site_station: str
    system: str | None = None


class WaterQualitySummary(BaseModel):
    nearest_station: str | None = None
    supply_system: str | None = None
    latest_readings: list[WaterQualityReading] = Field(default_factory=list)


class FloodNetSensorSummary(BaseModel):
    deployment_id: str
    sensor_name: str
    distance_meters: float = Field(..., ge=0)
    recent_event_count: int = Field(default=0, ge=0)
    max_depth_inches: float | None = Field(default=None, ge=0)
    last_event_date: str | None = None
    elevation_offset_note: str | None = None
    coordinates: Coordinates | None = None


class GreenInfraAsset(BaseModel):
    asset_id: str
    asset_type: str
    status: str
    sewer_type: str | None = None
    project_name: str | None = None
    distance_meters: float = Field(..., ge=0)
    coordinates: Coordinates


class CatchBasinPoint(BaseModel):
    unit_id: str
    distance_meters: float = Field(..., ge=0)
    coordinates: Coordinates


class CatchBasinSummary(BaseModel):
    nearby_count_250m: int = Field(default=0, ge=0)
    nearest_unit_id: str | None = None
    nearest_distance_meters: float | None = Field(default=None, ge=0)
    nearby_points: list[CatchBasinPoint] = Field(default_factory=list)


class OutfallSummary(BaseModel):
    unit_id: str
    outfall_type: str | None = None
    receiving_water: str | None = None
    treatment_plant: str | None = None
    distance_meters: float = Field(..., ge=0)
    coordinates: Coordinates | None = None


class PermitRecord(BaseModel):
    permit_number: str
    application_type: str
    request_status: str
    issuance_date: str | None = None


class Complaint311Summary(BaseModel):
    total_90d_within_400m: int = Field(default=0, ge=0)
    top_complaint_types: dict[str, int] = Field(default_factory=dict)


class BuildingContext(BaseModel):
    year_built: int | None = None
    pre_1961_lead_era: bool | None = None
    building_class: str | None = None
    units_residential: int | None = None
    ejnyc_priority_area: bool | None = None


class AddressDossier(BaseModel):
    """Complete deterministic NYC DEP environmental profile for a single NYC address."""

    address: AddressResolution
    building: BuildingContext
    lead_service_line: LeadServiceLineStatus
    water_quality: WaterQualitySummary
    flood_sensors: list[FloodNetSensorSummary] = Field(default_factory=list)
    catch_basins: CatchBasinSummary
    green_infrastructure: list[GreenInfraAsset] = Field(default_factory=list)
    nearest_outfall: OutfallSummary | None = None
    recent_permits: list[PermitRecord] = Field(default_factory=list)
    complaints_311: Complaint311Summary
    sources: list[SourceFreshness] = Field(default_factory=list)
