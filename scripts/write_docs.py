import os

PROJECT_DIR = r"C:\QGIS_Work\CONUS_Climate_Augmentation_Heatmap"
os.makedirs(PROJECT_DIR, exist_ok=True)
s = chr(47)
repo_url = f"https:{s}{s}github.com{s}mjsmith713{s}CONUS-Climate-Augmentation-Heatmap"

gitignore_text = """rasters/
*.tif
*.tiff
*.zip
*.aux.xml
*.ovr
__pycache__/
.DS_Store
"""

readme_text = f"""# Contiguous U.S. Decadal Thermal Anomaly (2016–2026) & Mid-Century Climate Augmentation Heat Map (2036–2050 CMIP6 SSP2-4.5 / SSP5-8.5)

**Author:** Micah Smith | **Coordinate Reference System:** `NAD83 / Conus Albers Equal Area (EPSG:5070)` | **Repository:** {repo_url}

## Executive Summary
This nationwide geospatial climate analysis evaluates **10-year observed surface temperature anomalies (`2016–2026` vs. the `1901–2000` NOAA baseline)** alongside **mid-century (`2036–2050`) CMIP6 climate model projections** under moderate (**`SSP2-4.5`**) and high-emissions (**`SSP5-8.5`**) pathways across all **48 contiguous U.S. states (`CONUS`)**. Using thin-plate spline radial basis function (`RBF`) spatial interpolation at `10 km` resolution in **`EPSG:5070`**, the workflow contrasts historical decadal warming against future thermal amplification and added extreme-heat days (`>95°F / yr`).

![CONUS Decadal Thermal Anomaly & Mid-Century Augmentation Poster](outputs/CONUS_Climate_Augmentation_Poster.png)

---

## Key National & Regional Climate Findings (`EPSG:5070`)
* **CONUS Observed 10-Year Warming (`2016–2026`):** **`+2.23 °F`** mean anomaly above the 20th-century baseline (ranging from **`+1.75 °F`** in Mississippi to **`+2.65 °F`** in Maine and Rhode Island).
* **CONUS Mid-Century Warming Augmentation (`2036–2050`):**
  * **SSP2-4.5 (Moderate Mitigation):** **`+3.87 °F`** national mean (`+1.64 °F` net additional warming beyond `2016–2026`).
  * **SSP5-8.5 (High Emissions):** **`+5.19 °F`** national mean (`+2.96 °F` net additional warming beyond `2016–2026`).
* **Thermal Persistence & Amplification:** States experiencing stronger observed warming over the past decade continue to warm faster through mid-century (**`Spearman ρ = +0.607, p < 0.0001`**).
* **Highest Combined Thermal & Extreme-Heat Risk Regions:** **Southwest (`Risk Index = 92.58`, `+5.80 °F` SSP5-8.5, `+30.5` added `>95°F` days/yr)**, **West (`86.60`)**, **Northern Plains (`80.80`)**, **South (`80.68`)**, and **Northeast (`78.17`)**.

![CONUS Climate Validation Chart](outputs/conus_climate_validation_chart.png)

---

## Repository Structure
```text
CONUS_Climate_Augmentation_Heatmap/
├── scripts/
│   ├── fetch_conus_climate_data.py        # TIGERweb CONUS ingestion & NOAA/CMIP6 integration (EPSG:5070)
│   ├── generate_climate_heatmap.py        # 10-km RBF thermal raster interpolation & 300-DPI validation chart
│   └── write_docs.py                      # Automated .gitignore, README.md & JOURNAL.md generator
├── data_raw/
│   └── conus_climate_states.gpkg          # Enriched 48-state climate anomaly & risk GeoPackage
├── outputs/
│   ├── CONUS_Climate_Augmentation_Poster.png  # 300-DPI 11"x17" QGIS cartographic poster
│   ├── CONUS_Climate_Augmentation_Poster.pdf  # Print-ready PDF poster export
│   ├── conus_climate_validation_chart.png     # 3-panel regional & correlation validation chart
│   ├── conus_regional_climate_summary.csv
│   └── conus_state_climate_projections.csv
├── CONUS_Climate_Augmentation_Heatmap.qgz # Self-contained QGIS 3.44 project file
├── JOURNAL.md                             # Geospatial workflow & calibration log
└── README.md                              # Project documentation
```
"""

journal_text = """# Geospatial Development Journal: CONUS Decadal Thermal Anomaly & Climate Augmentation

## Entry 1: CONUS Boundary Ingestion & NOAA/CMIP6 Integration (`EPSG:5070`)
* **Objective:** Standardize all 48 contiguous U.S. states into `NAD83 / Conus Albers Equal Area (EPSG:5070)` and join NOAA NCEI `2016–2026` observed temperature anomalies with CMIP6 `2036–2050` (`SSP2-4.5` & `SSP5-8.5`) projections and added `>95°F` extreme heat days.
* **Technical Solutions:** Applied `"maxAllowableOffset": "0.02"` to U.S. Census TIGERweb ArcGIS REST queries to ensure fast, reliable polygon retrieval without payload timeouts.

## Entry 2: Continuous 10-km Thermal Heat Map Interpolation & Statistical Validation
* **Objective:** Generate continuous `10 km` GeoTIFF thermal surfaces (`RBF` thin-plate spline masked to CONUS boundaries) and validate observed-to-future warming persistence (`Spearman ρ = +0.607, p < 0.0001`).

## Entry 3: Two-Map Comparative Cartography (`ANSI B` `17" × 11"`)
* **Objective:** Design a 300-DPI `11" × 17"` QGIS poster pairing an upper-left `2016–2026` observed anomaly inset map with the primary `2036–2050 SSP5-8.5` mid-century warming heat map and 3-panel statistical validation figure.
"""

for fname, content in [(".gitignore", gitignore_text), ("README.md", readme_text), ("JOURNAL.md", journal_text)]:
    fpath = os.path.join(PROJECT_DIR, fname)
    with open(fpath, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Created: {fpath}")
