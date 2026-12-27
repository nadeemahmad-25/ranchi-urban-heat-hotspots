# Dedicated Google Earth Engine workflow

Project 2 uses independent April–May terrestrial municipal coverage, not the rural-reference rules of Project 1. The author executed separate GEE audit and production scripts for 2013–2025. The supplied 27 exported files were inspected locally. No further GEE rerun is required to reproduce the packaged results.

## Rebuilding the inputs (only if needed)

1. Open your authorized GEE project. Import an authorized 53-ward geometry (e.g. an independently verified CC0 equivalent), normalize its name field to WARD 1 … WARD 53, and replace the WARD_ASSET placeholder in each text script. Do not publish private asset paths or credentials.
2. Open [01_Ranchi_P2_Coverage_Audit.txt](../gee/01_Ranchi_P2_Coverage_Audit.txt) and [02_Ranchi_P2_Thermal_Production.txt](../gee/02_Ranchi_P2_Thermal_Production.txt) in separate Code Editor scripts.
3. Run audit then production for each of the four batches below. Set START_YEAR and END_YEAR accordingly. Set EXPORT_STATIC=true for production in the first batch only; false for all later batches. Run the generated Drive export tasks and wait for completion.
4. Retain the exported files together in Ranchi_UHH_Validation_2013_2025 or another explicitly configured private input folder. Repeated exports with duplicate names should be resolved first. Check the expected city/eligible counts, names and grid; do not overwrite verified original inputs with incompatible new exports.
5. Run the Python module or notebook. It independently validates audit vs production date and annual records, observation counts, valid masks, grid and ward inventory, before running the spatial analysis.

| Batch | START_YEAR | END_YEAR | EXPORT_STATIC (production) |
|---|---:|---:|---|
| 2013–2016 | 2013 | 2016 | true |
| 2017–2019 | 2017 | 2019 | false |
| 2020–2022 | 2020 | 2022 | false |
| 2023–2025 | 2023 | 2025 | false |

## Expected inventory (27 files)

Every batch generates:
- `Ranchi_P2_Audit_Dates_YYYY_YYYY.csv`: candidate-date coverage and qualification.
- `Ranchi_P2_Audit_Years_YYYY_YYYY.csv`: annual coverage and pass flags.
- `Ranchi_P2_Observation_Support_v2_YYYY_YYYY.tif`: municipal mask, observation counts and valid-year masks.
- `Ranchi_P2_Production_Dates_YYYY_YYYY.csv`: independent production date statistics and product IDs.
- `Ranchi_P2_Production_Years_YYYY_YYYY.csv`: independent production annual summaries.
- `Ranchi_P2_Annual_Thermal_YYYY_YYYY.tif`: municipal mask plus annual LST, anomaly, NDVI, NDMI, observation counts, joint index counts and valid flags.

One-time context files:
- `Ranchi_P2_Static_Covariates.tif` (eligible mask, ward IDs, built/crop/tree/water fractions, elevation, slope, water distance).
- `Ranchi_P2_Map_Context.tif` (full municipal mask).
- `Ranchi_P2_Map_Boundaries.geojson` (53 wards).

Expected 100 m analysis grid: EPSG:32645, 155 columns × 204 rows, affine origin 321400 m E, 2591800 m N. Full city count 17,483; eligible terrestrial count 17,256. Retain 2021 in audit files but not annual hotspot maps.

## Recorded validation

All four corresponding pairs of date CSVs and four corresponding pairs of annual CSVs are byte-identical. All observation-support bands agree with production, including 2021's empty valid annual mask. All 2017–2025 production thermal and original observation-support rasters and static covariate raster match the previous 2017–2025 archive byte-for-byte. The dedicated full-municipal context matches the aligned original Project 1 mask. The 2013–2016 thermal/spectral exports pass support and grid checks. The full final analysis was executed locally and reproduced by the author in Colab with packaged inputs (Stage A) and dedicated GEE exports (Stage B). The uploaded output folders were independently compared; see [validation results](VALIDATION.md). Re-export using an equivalent authorized geometry may differ; verify actual outputs instead of assuming equivalence.
