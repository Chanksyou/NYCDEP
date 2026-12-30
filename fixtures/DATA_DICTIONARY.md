# Verified NYC GeoSearch & NYC Open Data Schema Cheat Sheet

*Last live-verified against production endpoints: **2026-12-30**.*
*Purpose: Agents read this compact dictionary instead of dumping raw multi-MB Socrata JSON into context.*

| Source | Endpoint / Dataset ID | Verified Key Columns | Query Notes & Gotchas |
| :--- | :--- | :--- | :--- |
| **NYC Planning GeoSearch v2** | `https://geosearch.planninglabs.nyc/v2/search?text=<q>&size=5` | `features[0].geometry.coordinates` (`[lon, lat]`), `properties.label`, `properties.borough`, `properties.pad_bbl`, `properties.pad_bin`, `properties.postalcode` | Authoritative NYC geocoder. Always normalize `pad_bbl` to 10-digit string. |
| **DEP Lead Service Line Coordinates** | `jqfp-uff7` | `tbbl`, `address`, `material`, `record_ty`, `city_owned`, `the_geom` | **Gotchas:** BBL column is **`tbbl`** (not `bbl`). Non-lead records use exact string **`"Non-Lead"`** (check `"non-lead"` BEFORE substring `"lead"`!). |
| **DEP Distribution Water Quality** | `bkwf-xfky` (10.7M+ rows) | `sampledatetime`, `sitestation`, `site`, `sample_type`, `analyte`, `final`, `units`, `resultstatus`, `system`, `borough` | **Gotcha:** Long/tidy table (`analyte` + `final` + `units`), NOT wide columns! Always filter by `borough` + `$order=sampledatetime DESC&$limit=40`. |
| **NYCDEP Citywide Catch Basins** | `2w2g-fk3i` | `unitid`, `latitude`, `longitude`, `the_geom` | Use `within_circle(the_geom, lat, lon, 250)`. |
| **DEP Green Infrastructure (Point Layer)** | `df32-vzax` | `asset_id`, `gi_id`, `project_na`, `asset_type`, `status`, `borough`, `sewer_type`, `outfall`, `nyc_waters`, `the_geom` | Includes `sewer_type` (Combined vs Separate) & `outfall`! Use `within_circle(the_geom, lat, lon, 400)`. |
| **DEP Water & Sewer Permits** | `hphy-6g7m` | `propertyborough`, `propertyblock`, `propertylot`, `propertyzip`, `permitnumber`, `issuancedate`, `applicationtype`, `requeststatus` | Uses separate `propertyborough` / `propertyblock` / `propertylot` columns (not single BBL). |
| **DEP Citywide Outfalls** | `8rjn-kpsh` | `unitid`, `outfall_ty`, `receiving_`, `treatment_`, `ownership`, `location`, `latitude`, `longitude`, `the_geom` | Use `within_circle(the_geom, lat, lon, 2000)`. |
| **FloodNet Sensor Metadata** | `kb2e-tjy3` | `sensor_id`, `sensor_name`, `latitude`, `longitude`, `lowest_point_height_delta_inches`, `tidally_influenced`, `borough` | **Gotcha:** Key column is **`sensor_id`** (NOT `deployment_id`). Includes exact elevation offset to street low point! |
| **FloodNet Street Flooding Events** | `aq7i-eu5q` | `sensor_id`, `sensor_name`, `flood_start_time`, `flood_end_time`, `max_depth_inches`, `duration_mins` | Join to `kb2e-tjy3` via `sensor_id` using `$where=sensor_id in (...)`. Updated biweekly. |
| **NYC 311 Service Requests** | `erm2-nwe9` | `unique_key`, `created_date`, `agency`, `complaint_type`, `descriptor`, `incident_zip`, `latitude`, `longitude`, `location` | Always filter `agency='DEP'` + recent date window + `within_circle(location, lat, lon, 400)`. |
| **NYC PLUTO** | `64uk-42ks` | `borough`, `block`, `lot`, `bbl`, `yearbuilt`, `bldgclass`, `unitsres`, `cd`, `zipcode`, `address` | Authoritative `yearbuilt` for flagging pre-1961 lead service line era. |
| **Harbor Water Quality** | `5uug-f49n` | `sampling_location`, `sample_date`, `weather_condition_dry_or_wet`, `top_sample_temperature_c`, `ctd_..._dissolved_oxygen_mg_l` | Useful optional enrichment for nearby receiving waterways. |
| **Impervious Area GIS Study** | `uex9-rfq8` | *(HTTP 403 on SODA JSON — file-download GIS asset only)* | **Do NOT query via SODA JSON API!** Use `df32-vzax` `sewer_type` + `64uk-42ks` lot attributes instead. |
