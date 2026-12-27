# Computational validation

The final study uses dedicated Earth Engine processing for April–May 2013–2025 and independent Python processing of the audited exports. This record refers to the final 12-supported-year results, not the superseded eight-year draft.

## GEE validation

- Independently run audit and production across four batches: 2013–2016, 2017–2019, 2020–2022 and 2023–2025.
- All 27 expected files present; four date-audit/production pairs and four year-audit/production pairs match exactly.
- Eligible land (17,256 cells), full municipality (17,483 cells), 53 ward IDs, 100 m grid alignment, thermal and spectral support and count/validity bands passed checks.
- Earlier 2017–2025 annual thermal and observation support rasters, and static covariates, match their archived counterparts byte-for-byte; 2013–2016 exports were independently processed and checked.
- See [GEE workflow](GEE_WORKFLOW.md) for export configuration and inventory.

## Independent Colab reproduction

Two completed Colab output archives supplied by the author were compared with each other and with the local reference:

- Stage A: packaged, audited private inputs.
- Stage B: dedicated GEE validation exports in Google Drive.

| Check | Stage A vs local reference | Stage B vs local reference |
|---|---|---|
| Inventory: 21 files (10 tables, 1 JSON, 1 GeoTIFF, 9 figures) | Pass | Pass |
| Ten CSV schemas, row counts and every parsed value | Exact numerical agreement | Exact numerical agreement |
| Analysis metadata JSON | Exact agreement | Exact agreement |
| GeoTIFF CRS, affine grid, 21 band names and NoData | Exact agreement | Exact agreement |
| All classified raster cell values | Exact agreement | Exact agreement |
| All nine PNGs readable and dimensions correct | Pass | Pass |

All 21 files were byte-for-byte identical between Colab Stages A and B, including figures and raster. The locally generated reference figures were checked for readability and expected dimensions; their file encoding/pixels are not required to be byte-identical across plotting environments. The Colab figures were also visually inspected at overview scale.

The original analysis module, GEE scripts, reference figures, reference tables and executable notebook cells were preserved in the final repository. Documentation was improved following validation, including supplementary diagnostics calculated from the verified hotspot counts and ward table.

The archived output folders, private input exports, private boundary geometry and derived raster are not distributed in the public repository. The private archive retains the input SHA-256 manifest. This validation confirms reproducibility of the computation with these inputs; it does not establish the accuracy of each upstream remote-sensing estimate, representativeness of missing observations, causal cooling, heat-health risk or redistribution rights.

## Reproduce or rebuild

Use the [Colab notebook](../notebooks/Ranchi_Urban_Heat_Hotspots_2013_2025.ipynb) with the private reproducibility bundle, or follow the [GEE workflow](GEE_WORKFLOW.md) with an authorized equivalent ward geometry. Compare the recorded checks rather than assuming that a newly downloaded geometry or a later product inventory is identical.
