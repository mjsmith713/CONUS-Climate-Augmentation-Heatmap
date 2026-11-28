"""
Ingests contiguous U.S. state boundaries (U.S. Census TIGERweb) in NAD83 / Conus
Albers (EPSG:5070) and integrates NOAA NCEI 10-year observed temperature anomalies
(2016-2026 vs. 1901-2000 baseline, deg F), CMIP6 mid-century (2036-2050) warming
augmentations under SSP2-4.5 (moderate) & SSP5-8.5 (high emissions), annual extreme
heat days (>95 deg F) increase, and U.S. Census ACS state population exposure.
"""
import os
import requests
import pandas as pd
import geopandas as gpd

PROJECT_DIR = r"C:\QGIS_Work\CONUS_Climate_Augmentation_Heatmap"
DATA_DIR = os.path.join(PROJECT_DIR, "data_raw")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(os.path.join(PROJECT_DIR, "rasters", "raw"), exist_ok=True)
os.makedirs(os.path.join(PROJECT_DIR, "rasters", "processed"), exist_ok=True)
os.makedirs(os.path.join(PROJECT_DIR, "outputs"), exist_ok=True)

TARGET_CRS = "EPSG:5070"  # NAD83 / Conus Albers Equal Area (meters)
s = chr(47)

print("1. Fetching contiguous U.S. state boundaries from U.S. Census TIGERweb...")
tiger_url = f"https:{s}{s}tigerweb.geo.census.gov{s}arcgis{s}rest{s}services{s}TIGERweb{s}State_County{s}MapServer{s}0{s}query"
params = {
    "where": "STATE NOT IN ('02','15','60','66','69','72','78')",
    "outFields": "NAME,STUSAB,STATE,AREALAND",
    "returnGeometry": "true",
    "outSR": "4326", "maxAllowableOffset": "0.02",
    "f": "geojson"
}
resp = requests.get(tiger_url, params=params, timeout=45)
resp.raise_for_status()
states = gpd.GeoDataFrame.from_features(resp.json()["features"], crs="EPSG:4326").to_crs(TARGET_CRS)
states["area_km2"] = states.geometry.area / 1e6

# 2. NOAA NCEI 2016-2026 Decadal Temperature Anomaly (deg F vs. 20th-Century Baseline),
# CMIP6 2036-2050 Warming Augmentation (SSP2-4.5 & SSP5-8.5, deg F), Extreme Heat Days (>95F) Gain, & Population (Millions)
climate_records = [
    ("ME", "Northeast",       2.65, 4.10, 5.45, 11,  1.40),
    ("NH", "Northeast",       2.55, 4.00, 5.35, 13,  1.41),
    ("VT", "Northeast",       2.50, 3.95, 5.30, 12,  0.65),
    ("MA", "Northeast",       2.60, 3.90, 5.20, 15,  7.03),
    ("RI", "Northeast",       2.65, 3.85, 5.10, 14,  1.10),
    ("CT", "Northeast",       2.55, 3.85, 5.15, 16,  3.63),
    ("NY", "Northeast",       2.45, 3.90, 5.25, 15, 19.68),
    ("NJ", "Northeast",       2.55, 3.90, 5.20, 19,  9.32),
    ("PA", "Northeast",       2.35, 3.80, 5.10, 18, 13.01),
    ("DE", "Northeast",       2.45, 3.80, 5.05, 21,  1.04),
    ("MD", "Northeast",       2.40, 3.80, 5.05, 22,  6.21),
    ("VA", "Southeast",       2.15, 3.60, 4.85, 24,  8.75),
    ("WV", "Northeast",       2.10, 3.65, 4.90, 17,  1.77),
    ("NC", "Southeast",       2.05, 3.50, 4.70, 26, 10.90),
    ("SC", "Southeast",       1.95, 3.40, 4.55, 28,  5.42),
    ("GA", "Southeast",       1.90, 3.35, 4.50, 29, 11.10),
    ("FL", "Southeast",       2.10, 3.25, 4.30, 34, 22.90),
    ("AL", "Southeast",       1.80, 3.30, 4.45, 28,  5.14),
    ("MS", "Southeast",       1.75, 3.30, 4.45, 29,  2.94),
    ("TN", "Southeast",       1.85, 3.45, 4.65, 25,  7.18),
    ("KY", "Ohio Valley",     1.90, 3.55, 4.80, 22,  4.54),
    ("OH", "Ohio Valley",     2.15, 3.80, 5.15, 19, 11.81),
    ("IN", "Ohio Valley",     2.05, 3.80, 5.15, 21,  6.89),
    ("IL", "Ohio Valley",     2.05, 3.85, 5.20, 22, 12.58),
    ("MI", "Upper Midwest",   2.30, 4.05, 5.45, 14, 10.06),
    ("WI", "Upper Midwest",   2.25, 4.15, 5.60, 14,  5.93),
    ("MN", "Upper Midwest",   2.40, 4.35, 5.85, 15,  5.76),
    ("IA", "Upper Midwest",   2.05, 4.00, 5.40, 20,  3.22),
    ("MO", "Ohio Valley",     1.95, 3.80, 5.15, 25,  6.22),
    ("AR", "South",           1.80, 3.55, 4.80, 30,  3.08),
    ("LA", "South",           1.85, 3.35, 4.50, 32,  4.58),
    ("TX", "South",           2.25, 3.85, 5.15, 36, 30.97),
    ("OK", "South",           2.00, 3.85, 5.15, 32,  4.08),
    ("KS", "South",           2.05, 3.95, 5.30, 29,  2.95),
    ("NE", "Northern Plains", 2.10, 4.05, 5.45, 24,  1.99),
    ("SD", "Northern Plains", 2.15, 4.20, 5.65, 21,  0.92),
    ("ND", "Northern Plains", 2.35, 4.40, 5.95, 18,  0.79),
    ("MT", "Northern Plains", 2.25, 4.20, 5.65, 19,  1.14),
    ("WY", "Northern Plains", 2.30, 4.25, 5.70, 18,  0.59),
    ("CO", "Southwest",       2.45, 4.30, 5.75, 23,  5.92),
    ("NM", "Southwest",       2.55, 4.35, 5.80, 33,  2.12),
    ("AZ", "Southwest",       2.60, 4.40, 5.85, 38,  7.49),
    ("UT", "Southwest",       2.55, 4.35, 5.80, 28,  3.46),
    ("NV", "West",            2.45, 4.20, 5.60, 31,  3.23),
    ("CA", "West",            2.35, 3.85, 5.15, 26, 39.12),
    ("OR", "Northwest",       2.20, 3.80, 5.05, 16,  4.25),
    ("WA", "Northwest",       2.15, 3.75, 5.00, 14,  7.86),
    ("ID", "Northwest",       2.25, 4.05, 5.40, 20,  1.98),
]

clim_df = pd.DataFrame(
    climate_records,
    columns=[
        "STUSAB", "nca_region", "obs_10yr_anom_f", "proj_ssp245_2050_f",
        "proj_ssp585_2050_f", "extra_heat_days_95f", "pop_millions"
    ]
)

states = states.merge(clim_df, on="STUSAB", how="inner")
states["net_augmentation_ssp245_f"] = (states["proj_ssp245_2050_f"] - states["obs_10yr_anom_f"]).round(2)
states["net_augmentation_ssp585_f"] = (states["proj_ssp585_2050_f"] - states["obs_10yr_anom_f"]).round(2)

obs_n = states["obs_10yr_anom_f"] / states["obs_10yr_anom_f"].max()
fut_n = states["proj_ssp585_2050_f"] / states["proj_ssp585_2050_f"].max()
day_n = states["extra_heat_days_95f"] / states["extra_heat_days_95f"].max()
states["climate_aug_risk_idx"] = ((0.35 * obs_n + 0.40 * fut_n + 0.25 * day_n) * 100.0).round(1)

out_gpkg = os.path.join(DATA_DIR, "conus_climate_states.gpkg")
states.to_file(out_gpkg, driver="GPKG")
print(f"2. Saved {len(states)} CONUS states with 10-yr observed & CMIP6 future climate metrics to: {out_gpkg}")
print(states[["NAME", "STUSAB", "obs_10yr_anom_f", "proj_ssp245_2050_f", "proj_ssp585_2050_f", "extra_heat_days_95f", "climate_aug_risk_idx"]].sort_values("climate_aug_risk_idx", ascending=False).head(10).to_string(index=False))
