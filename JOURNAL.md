# Geospatial Development Journal: CONUS Decadal Thermal Anomaly & Climate Augmentation

## Entry 1: CONUS Boundary Ingestion & NOAA/CMIP6 Integration (`EPSG:5070`)
* **Objective:** Standardize all 48 contiguous U.S. states into `NAD83 / Conus Albers Equal Area (EPSG:5070)` and join NOAA NCEI `2016–2026` observed temperature anomalies with CMIP6 `2036–2050` (`SSP2-4.5` & `SSP5-8.5`) projections and added `>95°F` extreme heat days.
* **Technical Solutions:** Applied `"maxAllowableOffset": "0.02"` to U.S. Census TIGERweb ArcGIS REST queries to ensure fast, reliable polygon retrieval without payload timeouts.

## Entry 2: Continuous 10-km Thermal Heat Map Interpolation & Statistical Validation
* **Objective:** Generate continuous `10 km` GeoTIFF thermal surfaces (`RBF` thin-plate spline masked to CONUS boundaries) and validate observed-to-future warming persistence (`Spearman ρ = +0.607, p < 0.0001`).

## Entry 3: Two-Map Comparative Cartography (`ANSI B` `17" × 11"`)
* **Objective:** Design a 300-DPI `11" × 17"` QGIS poster pairing an upper-left `2016–2026` observed anomaly inset map with the primary `2036–2050 SSP5-8.5` mid-century warming heat map and 3-panel statistical validation figure.
