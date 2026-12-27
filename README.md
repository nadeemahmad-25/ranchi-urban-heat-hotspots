# Ranchi Urban Heat Hotspots (2013–2025)

**Spatial Patterns and Persistence of Pre-Monsoon Surface Heat Hotspots in Ranchi, India (2013–2025)**

A reproducible geospatial research portfolio by **Nadeem Ahmad, PhD** | Google Earth Engine · Python · Google Colab

Where in Ranchi do surfaces repeatedly become warmer than the rest of the municipality before the monsoon? Across 12 supported years, **16.59 km² (10.67% of the common eligible land)** was persistently hot, including **6.00 km²** identified as a hotspot in every supported year. Persistent hotspots tended to have lower vegetation and moisture-related indices, but also lower median built-up fractions.

This project complements [Project 1 — Ranchi Urban Thermal Landscape](https://github.com/nadeemahmad-25/ranchi-urban-thermal-landscape), which investigates absolute surface temperature and urban–rural contrasts. Here the reference is eligible land inside the municipality. A negative citywide SUHI can coexist with persistent intra-urban hotspots.

**Workflow validation:** Dedicated GEE processing and two independent Colab reproduction runs completed. [Validation results](docs/VALIDATION.md).

## Research objectives

1. **Spatial distribution:** Identify annual pre-monsoon LST anomalies and relative hotspots.
2. **Temporal persistence:** Quantify recurrence, compare early and recent periods, and screen wards by persistent hotspot coverage.
3. **Surface characteristics:** Compare vegetation, moisture-related spectral indices, 2021 land-cover fractions and terrain between persistent hotspots and other supported municipal land.

## Study period and observation quality

| Metric | Result |
|---|---:|
| April–May candidate dates, 2013–2025 | 124 |
| Dates meeting municipal coverage criterion | 45 |
| Dates in supported annual composites | 44 |
| Supported years | 12 of 13 |
| Common eligible terrestrial area | 155.53 km² (90.13%) |
| Municipal wards | 53 (40 meet primary ranking coverage) |

The independent GEE audit requires each date to cover ≥60% of eligible municipal land, and each supported year to contain ≥2 qualifying dates with ≥70% repeat coverage (at least two valid observations per cell). Only 2021 fails the year-level criterion; it is not interpolated. [View the annual observation support and threshold chart](figures/07_Annual_Coverage_and_Thresholds.png) or [coverage audit table](tables/coverage_audit.csv).

## Objective 1 — Annual distribution of surface heat hotspots

The annual anomaly is the per-cell median of same-date LST departures from the median of observed eligible municipal land. Hotspots are cells at or above the annual 80th percentile of this anomaly on the identical twelve-year common grid. This identifies the relatively warmest surfaces, not exceedances of an absolute heat threshold.

![Annual 2024 surface heat hotspot definition](figures/01_Annual_Hotspot_2024.png)

2024 illustrates a well-supported year; it was not selected to represent the hottest year. Four qualifying dates provide 99.37% repeat coverage of eligible land. Its hotspot cutoff was **+1.32°C** in the annual anomaly. Thresholds range from +0.99°C (2025) to +1.84°C (2015); each annual hotspot map identifies 31.11 km² by design.

[Explore the twelve-year hotspot atlas (2013–2025; 2021 excluded)](figures/02_Annual_Hotspot_Atlas.png). The atlas illustrates varying locations of relative hot surfaces. Its fixed rank-based area cannot be used to measure changes in the overall amount of heat.

## Objective 2 — Persistence and spatial screening

![Persistent hotspot distribution](figures/03_Hotspot_Persistence.png)

**16.59 km² (10.67%)** of common eligible land is classified as a persistent hotspot in at least nine of the twelve supported years; **6.00 km²** is hot in all twelve. Western and southwestern peripheral areas are prominent, rather than a uniformly hot urban centre.

![Ward-level hotspot screening](figures/04_Ward_Hotspot_Screening.png)

| Ward | Persistent share of supported land | Persistent area | Common coverage |
|---|---:|---:|---:|
| 38 | 41.39% | 2.33 km² | 94.30% |
| 36 | 36.14% | 2.49 km² | 98.43% |
| 37 | 31.05% | 1.09 km² | 100.00% |
| 33 | 26.25% | 0.84 km² | 99.69% |
| 50 | 20.89% | 2.40 km² | 100.00% |

Thirteen wards with under 80% common coverage are not ranked. A supplementary available-year analysis (≥9 valid years, hot in ≥75% of available years) supports 172.53 km², identifies 16.95 km² persistent and permits screening all 53 wards. It uses the same annual thresholds but variable denominators and is not the primary comparison.

An important coverage-sensitive result is **Ward 35**: it is unranked in the primary analysis (74.28% common coverage), but has the highest persistent share (42.81%, 2.68 km²) in the available-year screen. Ward 38 remains prominent (39.03%). This is why insufficiently supported wards must not be treated as low-hotspot wards, and the rankings should not be interpreted as a definitive citywide priority list.

![Early-to-recent hotspot recurrence](figures/05_Recurrence_Transition.png)

The equal-length windows 2013–2015 and 2023–2025 have midpoints ten years apart. Recurrent hotspots (hot in ≥2 of three years) cover 17.67 km² in both periods, 11.26 km² in the early period only, and 11.48 km² in the recent period only; 115.12 km² is recurrent in neither. The early and recent recurrent footprints are nearly equal in total area (28.93 vs 29.15 km²) but only about 43.7% of their union is recurrent in both periods. This is spatial redistribution of relative recurrence, not an absolute-temperature trend.

![Threshold sensitivity](figures/08_Hotspot_Definition_Sensitivity.png)

The persistent area varies with the hotspot threshold. Using a fixed +1.5°C annual anomaly threshold gives 16.75 km² persistent and a Jaccard overlap of **0.876** with the primary result. Stricter top-decile classification identifies 6.51 km². This supports the stability of the broad location pattern under some definitions, not invariance to all definitions. Q90 has only 0.392 overlap; Q75 has 0.730. The 80th percentile is an operational screening choice, not an empirically optimal threshold.

A second, simple check on recurrence frequency (same primary annual Q80 masks) finds **20.26 km²** at ≥8 of 12 years, **16.59 km²** at ≥9, and **13.03 km²** at ≥10. These supplemental values are calculated directly from the validated hotspot-count raster; the primary definition is unchanged. [Details](docs/METHODS_AND_INTERPRETATION.md#threshold-sensitivity).

## Objective 3 — Surface characteristics and thermal associations

![Surface characteristics of persistent hotspots](figures/06_Surface_Characteristics.png)

| Median characteristic | Persistent hotspots | Other common cells |
|---|---:|---:|
| NDVI | 0.277 | 0.331 |
| NDMI | −0.094 | −0.019 |
| Built-up fraction (2021) | 6.5% | 27.3% |
| Tree-cover fraction (2021) | 0.0% | 10.2% |
| Cropland fraction (2021) | 10.9% | 1.4% |
| Elevation | 668.4 m | 641.7 m |

Persistent hotspots show lower period-median vegetation and moisture-related indices together with lower median built-up fractions and higher median cropland fractions. The shown medians summarize distributions rather than every cell; the figure reports interquartile ranges, not confidence intervals. Dry agricultural and exposed surfaces are plausible contributors, but the observational contrasts cannot establish mechanisms or causal effects. Land-cover fractions are fixed 2021 descriptors, not historical reconstruction.

![Annual thermal contrasts by spectral-index quartile](figures/09_Annual_Index_Thermal_Contrast.png)

Higher-index quartiles have cooler median anomalies than lower-index quartiles in every supported year. High-minus-low quartile contrasts range from −3.75 to −2.32°C for NDVI and −4.36 to −2.54°C for NDMI. These are descriptive annual-composite contrasts; NDMI is a moisture-related spectral proxy, not a direct soil-moisture measurement.

## Portfolio contents

| Component | Description |
|---|---|
| [Scientific methods and interpretation](docs/METHODS_AND_INTERPRETATION.md) | Research reasoning, methods, coverage, sensitivity and limitations |
| [GEE workflow](docs/GEE_WORKFLOW.md) | Independent audit, production and inventory |
| [Validation report](docs/VALIDATION.md) | Stage A/B output comparison and scope |
| [GEE audit script](gee/01_Ranchi_P2_Coverage_Audit.txt) | Copy into Earth Engine Code Editor |
| [GEE production script](gee/02_Ranchi_P2_Thermal_Production.txt) | Copy into Earth Engine Code Editor |
| [Colab notebook](notebooks/Ranchi_Urban_Heat_Hotspots_2013_2025.ipynb) | Reproduction and output comparison |
| [Python source](code/urban_heat_hotspots.py) | QA, analysis, maps and tables |
| [Figures](figures/) | Nine analytical figure sheets |
| [Results tables](tables/) | Ten CSV tables including sensitivity |
| [Metadata](analysis_metadata.json) | Analysis inventory and coverage |

## Reproduce

Keep the repository folder next to `local-inputs/` in the full private reproducibility bundle. The private inputs are the audited 27 GEE exports. From the repository directory:

```bash
pip install -r requirements.txt
python code/urban_heat_hotspots.py --input ../local-inputs --output ../reproduced-results
```

The dedicated GEE audit and production were executed by the author over all four batches. Corresponding audit/production date and year CSVs matched byte-for-byte; observation counts, masks and grid passed independent Python checks. The overlapping 2017–2025 annual thermal exports and static covariates matched the previous archive.

The final 2013–2025 Python analysis was reproduced in Google Colab with the packaged inputs (Stage A) and the dedicated GEE exports (Stage B). All 21 output files match byte-for-byte between the two Colab runs. Against the local reference, all ten tables match numerically, metadata matches exactly, the 21-band classification GeoTIFF matches cell-for-cell on the same grid, and all nine PNGs have the expected dimensions. See [recorded validation](docs/VALIDATION.md).

For external reproduction, the repository provides the full processing code, dataset links, asset specification and export inventory; the private input bundle and derived GeoTIFF are not publicly distributed. Use an authorized equivalent ward dataset and verify its grid and coverage before running the GEE rebuild. Exact results may depend on matching the archived geometry and inputs.

## Data and limitations

- **USGS Landsat:** [Landsat 8](https://developers.google.com/earth-engine/datasets/catalog/LANDSAT_LC08_C02_T1_L2) and [Landsat 9](https://developers.google.com/earth-engine/datasets/catalog/LANDSAT_LC09_C02_T1_L2) Collection 2 Tier 1 Level 2, source: USGS.
- **ESA WorldCover 2021 v200:** [Dataset and license](https://esa-worldcover.org/en/data-access), [Zanaga et al. (2022), DOI: 10.5281/zenodo.7254221](https://doi.org/10.5281/zenodo.7254221), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Adapted into analytical eligibility masks and 100 m cover fractions.
- **NASA/USGS SRTM:** [SRTM 30 m](https://developers.google.com/earth-engine/datasets/catalog/USGS_SRTMGL1_003); [Farr et al. (2007), DOI: 10.1029/2005RG000183](https://doi.org/10.1029/2005RG000183). Elevation and derived slope aggregated to the analytical grid.

WorldCover acknowledgement: © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.

EPSG:32645, 100 m analytical grid and WGS84 geographic map labels. Fixed 2021 terrestrial eligibility mask.

### Administrative boundary sources

- **Ranchi Municipal Corporation ward boundaries (53 wards):** Locally supplied boundaries cross-validated by the author against the openly available [Bharatlas Swachh Bharat Mission ward dataset](https://bharatlas.com/view/sbm_wards?bbox=85.253,23.243,85.404,23.428), distributed under [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/).
- **Ranchi district boundaries:** Obtained from [India-WRIS](https://indiawris.gov.in/wris/#/geoSpatialData) during preliminary study-area assessment; not required for the hotspot analysis.

Original ward geometry is retained privately. The author-reported cross-validation identifies an open alternative; the CC0 status of that alternative does not itself establish the redistribution terms of the original file. Public figure redistribution remains subject to the source permissions.

### Scientific limitations

This is a descriptive clear-sky daytime LST assessment with variable sampling dates (2–6 per supported year) and fixed administrative and land-cover masks. Incomplete coverage may be spatially or temporally nonrandom; the strict common domain is deliberately conservative. The anomalies are relative to the municipal median for each date, not a rural reference or a long-term temperature normal. Hotspots are rank-based classifications, not significance-tested clusters, air temperatures, population exposure or a measure of heat risk. Ward shares are screening indicators, not investment priorities. These results do not establish causal cooling, secular warming or future conditions. This project is a research portfolio demonstration, not a published manuscript or a claim of unprecedented novelty.

## License

The original source code in this repository is licensed under the [MIT License](LICENSE).

Research figures, analytical results, documentation and third-party datasets are not covered by this software license unless explicitly stated otherwise.

Third-party data remain subject to their respective licensing and redistribution conditions.
