# Methods, reasoning and interpretation

## Study purpose and scope

Project 1 investigates absolute and rural-relative surface temperature. Project 2 asks where eligible municipal land is repeatedly warmer than other land in Ranchi during April–May. The independent date criteria allow different samples from Project 1. The 2013–2016 extension was independently audited and processed for Project 2, not imported from Project 1.

The fixed 53-ward boundary covers 17,483 full 100 m cells (174.83 km², raster area). Fixed ESA WorldCover 2021 v200 screening retains cells with <10% combined permanent water, herbaceous wetland and snow/ice and ≥99% source coverage, leaving 17,256 cells (172.56 km²). Water is not eligible for terrestrial ranking. No rural reference or terrain screen is used. EPSG:32645 with 100 m cells. Area = cell count × 0.01 km².

## Data preparation

Daytime Landsat 8/9 Collection 2 Tier 1 L2SP products, April–May. QA_PIXEL bits 0–5 and bit 7 are rejected; QA_RADSAT zero, ST_B10 >0 and ST_CDIST ≥100 raw units (~1 km cloud distance). Temperature = DN × 0.00341802 + 149 − 273.15 (°C). Source-valid fraction ≥70% in the 100 m aggregation. Same-day products are averaged. Surface reflectance is DN × 0.0000275 − 0.2; NDVI and NDMI use NIR/red and NIR/SWIR1 respectively, only nonnegative reflectances with denominator >0.0001. The index observations must be jointly valid with LST and each other, and require ≥2 valid dates per cell.

A date passes with ≥60% valid eligible municipal land. A year needs ≥2 qualifying April–May dates and ≥70% of eligible land with at least two valid observations. Annual LST and anomaly are medians of qualified-date values for cells with ≥2 thermal observations; NDVI and NDMI are medians of jointly valid index observations. Unsupported 2021 has one qualifying date and no cell reaches the repeat threshold. Treat 2021 as missing, not as zero or interpolated.

| Year | Candidate dates | Qualified dates | Repeat support | Supported |
|---|---:|---:|---:|---|
| 2013 | 5 | 2 | 92.56% | Yes |
| 2014 | 8 | 3 | 100.00% | Yes |
| 2015 | 7 | 3 | 100.00% | Yes |
| 2016 | 6 | 4 | 99.92% | Yes |
| 2017 | 8 | 3 | 100.00% | Yes |
| 2018 | 7 | 3 | 100.00% | Yes |
| 2019 | 8 | 3 | 100.00% | Yes |
| 2020 | 8 | 2 | 100.00% | Yes |
| 2021 | 6 | 1 | 0.00% | No |
| 2022 | 16 | 6 | 100.00% | Yes |
| 2023 | 16 | 6 | 97.61% | Yes |
| 2024 | 13 | 4 | 99.37% | Yes |
| 2025 | 16 | 5 | 99.35% | Yes |

124 candidate dates, 45 qualify, and 44 belong to the 12 supported years. Eligible cells with valid annual thermal estimates in all 12 years form the strict comparison domain: 15,553 cells, 155.53 km², 90.13% of eligible land. All common cells also have joint spectral support in all 12 years. The earlier eight-year result had 167.71 km² of common land; adding years changes the comparison domain, not the city's actual area.

## RQ1 — Relative intra-urban hotspot mapping

For each date d and cell i:

A(i,d) = LST(i,d) − median(LST of all valid eligible municipal cells on d).

Annual anomaly = median of the same-date departures. Its reference remains all observed eligible municipal land per date, not only the strict common cells. The 80th percentile of annual anomaly is then estimated on the same common cells for each supported year; anomaly ≥ threshold defines annual hotspots. It is not urban-minus-rural SUHI, nor departure from a climatological normal. The threshold identifies a relative rank, not a statistical significance or health threshold.

All annual maps contain 3,111 hotspot cells (31.11 km²), by construction. Threshold range +0.99 to +1.84°C; 2024 +1.32°C. Relative rank can shift even if absolute temperatures change in the opposite direction.

## RQ2 — Persistence, recurrence and ward assessment

Each supported annual classification has equal weight. Count the number of qualifying hotspot years for every common cell. The original 75% persistence rule is retained: ≥9 of 12 years rather than ≥6 of 8. Rare = 0–2, occasional = 3–5, frequent = 6–8, persistent = 9–12. See [frequency distribution](../tables/hotspot_frequency_distribution.csv). Of 155.53 km², 16.59 km² (10.67%) is persistent; 6.00 km² is hot all 12 years. The lower value versus 19.54 km² in the eight-year draft does not establish a decline in heat; time window, common support and count threshold differ.

### Ward screening

For each ward, divide persistent hotspot cells by common supported eligible cells in that ward, report absolute area separately, and rank only wards with ≥80% eligible land common support. A ward with insufficient support does not have zero heat. Forty wards are rankable; 20, 21, 22, 23, 25, 26, 27, 28, 29, 34, 35, 39 and 47 are unranked. Ward 38 ranks first (41.39%, 2.33 km²); Ward 36 has larger persistent area (2.49 km², 36.14%). Shares and absolute areas answer different screening questions. Read the complete [ward screening table](../tables/ward_hotspot_screening.csv).

Supplemental available-year analysis: retain identical primary yearly percentile thresholds; use eligible land with ≥9 valid years and count a cell persistent if hot in ≥75% of that cell's available years. This covers 172.53 km², of which 16.95 km² (9.82%) is persistent. All 53 wards attain ≥80% coverage in this secondary domain. It preserves the primary classification on common cells but permits varying temporal support; use only as a sensitivity check. Ward 35 is not eligible for the primary ranking (74.28% common coverage); it leads the secondary available-year ranking at 42.81% (2.68 km²), ahead of Ward 38 (39.03%). Five leading primary wards (38, 36, 37, 33, 50) keep their relative order in this secondary ranking, but Ward 35 enters ahead of them. The perfect Jaccard overlap for the available-year scenario on the strict common grid is expected by construction, not independent evidence of robustness.

### Decadal recurrence

Compare 2013–2015 and 2023–2025 (ten years between period midpoints). Each period has three supported years; classify recurrent if hot in ≥2. Both periods use the same strict common domain. Neither recurrent: 115.12 km²; early only: 11.26 km²; recent only: 11.48 km²; both: 17.67 km². Secondary 2017–2019 vs 2023–2025 comparison: 116.05, 10.33, 9.40 and 19.75 km² respectively, computed on the same twelve-year common grid. The primary recurrent footprints cover 28.93 km² early and 29.15 km² recent; Jaccard agreement = 17.67 / (17.67 + 11.26 + 11.48) ≈ 0.437. A small net area difference coexists with substantial spatial redistribution. The map is a descriptive relative recurrence contrast, not an absolute temperature trend or a formal change-detection significance test.

### Threshold sensitivity

| Annual rule | Persistent area (km²) | Jaccard vs Q80 |
|---|---:|---:|
| Q75 | 22.74 | 0.730 |
| Q80 primary | 16.59 | 1.000 |
| Q90 | 6.51 | 0.392 |
| Fixed ≥+1.0°C | 28.05 | 0.591 |
| Fixed ≥+1.5°C | 16.75 | 0.876 |
| Fixed ≥+2.0°C | 9.39 | 0.566 |

All rows use the same common grid and ≥9 hot years. Jaccard = intersection / union of persistent binary masks. Extent is threshold-sensitive; high overlap with the +1.5°C definition supports consistency under that specific alternative only. Neither the percentile nor the persistence cutoff is an empirically optimized heat-health threshold.

**Additional persistence-count diagnostic (fixed primary annual Q80 classification):**

| Minimum hotspot years | Area (km²) | Share of common land |
|---|---:|---:|
| 8 of 12 | 20.26 | 13.03% |
| 9 of 12 (primary) | 16.59 | 10.67% |
| 10 of 12 | 13.03 | 8.38% |
| 12 of 12 | 6.00 | 3.86% |

These are nested thresholds on the already verified hotspot-count raster, not new model runs or changed outputs. To reproduce after running the analysis:

```python
import rasterio
import numpy as np

with rasterio.open("../reproduced-results/rasters/Ranchi_Hotspot_Persistence_2013_2025.tif") as src:
    support = src.read(src.descriptions.index("common_support") + 1) == 1
    count = src.read(src.descriptions.index("hotspot_year_count") + 1)
    for k in (8, 9, 10, 12):
        n = np.count_nonzero(support & (count >= k))
        print(k, n, n * 0.01, 100 * n / support.sum())
```

This tests the persistence-count cutoff separately from varying the annual hotspot rule. The primary criterion remains nine years.

## RQ3 — Surface characteristics

Across supported years, compute per-cell medians of annual NDVI and NDMI on full joint common support, then compare group medians and interquartile ranges between persistent and all other common cells. Compare fixed 2021 WorldCover built-up, tree and cropland fractions and SRTM elevation and slope, also distance to cells with ≥10% WorldCover permanent water. The distance is Euclidean grid distance; it is not access to water. Land-cover fractions are not measured impervious fractions or historical trajectories.

The persistent group has NDVI 0.277 vs 0.331, NDMI −0.094 vs −0.019, built-up fraction 6.5% vs 27.3%, tree fraction 0.0% vs 10.2%, cropland fraction 10.9% vs 1.4%, and elevation 668.4 vs 641.7 m. This suggests warmer surfaces are not necessarily densely built-up. Dry exposed or agricultural surfaces are plausible features, but neither their seasonal land-cover dynamics nor causal effects are established by these data.

For each supported year and spectral index, calculate the annual index quartiles on joint common support. Compare median annual thermal anomalies for the upper vs lower quartile (high minus low). NDVI differences range −3.75 to −2.32°C; NDMI −4.36 to −2.54°C; all are negative in the 12 supported years. These compare annual composites built from screened observations; the per-cell annual index and anomaly may summarize different subsets of dates. Spatial dependence, land-cover differences, terrain and seasonal sampling affect the contrasts; no independent pixel-level significance or causal cooling magnitude is asserted.

## Derived raster (private output)

The output GeoTIFF generated by the module and included in the private bundle has the full and eligible masks, count of valid years, common support, hotspot year count, primary persistence flag, alternative available-year persistence, both recurrence comparison codes (0 neither, 1 early only, 2 recent only, 3 both) and one binary hotspot band per supported year. NoData outside each band's analysis domain. A zero inside support represents absence of the classified event. The ward geometry and derived raster remain private pending appropriate clearance.

## Interpretation limits and use

Clear-sky daytime LST is not 2 m air temperature, nocturnal UHI, indoor heat, physiological heat stress or population exposure. The analyses provide spatial screening for follow-up studies, not direct mitigation prescriptions. Relative hotspot definitions do not measure absolute thermal burden or secular warming. The fixed 2021 cover mask and ward geography do not represent land-use/boundary history. Temporal changes in overpass conditions and missing observations can affect patterns. This is a descriptive research portfolio, not a published manuscript or claim of unprecedented novelty.
