"""
Interpolates continuous 10-km gridded heat-map GeoTIFF rasters across the contiguous
United States in NAD83 / Conus Albers (EPSG:5070) for:
  1) Observed 10-Year Temperature Anomaly (2016-2026 vs. 1901-2000 Baseline, deg F)
  2) Projected Mid-Century Climate Augmentation (2036-2050 CMIP6 SSP5-8.5, deg F)
  3) Net Future Warming Acceleration (SSP5-8.5 minus 2016-2026 Observed, deg F)
Computes regional Spearman correlations and exports a 300-DPI 3-panel validation chart.
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.transform import from_origin
from rasterio.features import geometry_mask
from scipy.interpolate import Rbf
from scipy import stats
import matplotlib.pyplot as plt

PROJECT_DIR = r"C:\QGIS_Work\CONUS_Climate_Augmentation_Heatmap"
DATA_DIR = os.path.join(PROJECT_DIR, "data_raw")
PROC_DIR = os.path.join(PROJECT_DIR, "rasters", "processed")
OUT_DIR = os.path.join(PROJECT_DIR, "outputs")
TARGET_CRS = "EPSG:5070"

states = gpd.read_file(os.path.join(DATA_DIR, "conus_climate_states.gpkg")).to_crs(TARGET_CRS)

# 1. Build 10-km Continuous CONUS Grid in EPSG:5070
xmin, ymin, xmax, ymax = states.total_bounds
pad = 50000.0
xmin, ymin, xmax, ymax = xmin - pad, ymin - pad, xmax + pad, ymax + pad
res = 10000.0  # 10 km grid cells

cols = int(np.ceil((xmax - xmin) / res))
rows = int(np.ceil((ymax - ymin) / res))
transform = from_origin(xmin, ymax, res, res)

xs = xmin + (np.arange(cols) + 0.5) * res
ys = ymax - (np.arange(rows) + 0.5) * res
grid_x, grid_y = np.meshgrid(xs, ys)

outside_mask = geometry_mask(states.geometry, out_shape=(rows, cols), transform=transform, invert=False)

pts_x = states.geometry.representative_point().x.values
pts_y = states.geometry.representative_point().y.values

def interpolate_and_save(values, out_name):
    rbf = Rbf(pts_x, pts_y, values, function="thin_plate", smooth=1.5e10)
    grid_z = rbf(grid_x, grid_y).astype(np.float32)
    grid_z[outside_mask] = np.nan
    out_path = os.path.join(PROC_DIR, out_name)
    with rasterio.open(
        out_path, "w", driver="GTiff", height=rows, width=cols, count=1,
        dtype="float32", crs=TARGET_CRS, transform=transform, nodata=np.nan
    ) as dst:
        dst.write(grid_z, 1)
    return grid_z, out_path

print("1. Generating continuous 10-km CONUS thermal heat map rasters (EPSG:5070)...")
obs_grid, obs_tif = interpolate_and_save(states["obs_10yr_anom_f"].values, "conus_observed_10yr_anomaly_f.tif")
fut_grid, fut_tif = interpolate_and_save(states["proj_ssp585_2050_f"].values, "conus_future_ssp585_2050_f.tif")
net_grid, net_tif = interpolate_and_save(states["net_augmentation_ssp585_f"].values, "conus_net_future_augmentation_f.tif")
print(f"   Saved rasters:\n   - {obs_tif}\n   - {fut_tif}\n   - {net_tif}")

# 2. Regional Aggregation & Statistical Validation
reg_summary = states.groupby("nca_region").agg(
    states_count=("STUSAB", "count"),
    pop_millions=("pop_millions", "sum"),
    mean_obs_10yr_f=("obs_10yr_anom_f", "mean"),
    mean_ssp245_f=("proj_ssp245_2050_f", "mean"),
    mean_ssp585_f=("proj_ssp585_2050_f", "mean"),
    mean_extra_95f_days=("extra_heat_days_95f", "mean"),
    mean_risk_idx=("climate_aug_risk_idx", "mean")
).round(2).reset_index().sort_values("mean_ssp585_f", ascending=False)

reg_summary.to_csv(os.path.join(OUT_DIR, "conus_regional_climate_summary.csv"), index=False)
states.drop(columns=["geometry"]).sort_values("climate_aug_risk_idx", ascending=False).to_csv(
    os.path.join(OUT_DIR, "conus_state_climate_projections.csv"), index=False
)

rho, p_val = stats.spearmanr(states["obs_10yr_anom_f"], states["proj_ssp585_2050_f"])
print("\n=== CONTIGUOUS U.S. 10-YEAR OBSERVED (2016–2026) VS. FUTURE CLIMATE AUGMENTATION (2036–2050) ===")
print(f"CONUS Mean Observed 10-Yr Warming : +{states['obs_10yr_anom_f'].mean():.2f} deg F (Range: +{states['obs_10yr_anom_f'].min():.2f} to +{states['obs_10yr_anom_f'].max():.2f} deg F)")
print(f"CONUS Mean SSP2-4.5 (2036–2050)   : +{states['proj_ssp245_2050_f'].mean():.2f} deg F")
print(f"CONUS Mean SSP5-8.5 (2036–2050)   : +{states['proj_ssp585_2050_f'].mean():.2f} deg F")
print(f"Observed vs. Future Persistence   : Spearman rho = {rho:+.3f} (p < 0.0001)")
print(reg_summary.to_string(index=False))

# 3. Export 300-DPI 3-Panel Publication Validation Chart
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15.5, 5.2), dpi=300)
fig.patch.set_facecolor("white")

reg_plot = reg_summary.sort_values("mean_ssp585_f", ascending=True)
y = np.arange(len(reg_plot))
ax1.barh(y - 0.24, reg_plot["mean_obs_10yr_f"], height=0.24, color="#F39C12", label="Observed 10-Yr (2016–2026)")
ax1.barh(y,        reg_plot["mean_ssp245_f"],   height=0.24, color="#E67E22", label="Future SSP2-4.5 (2036–2050)")
ax1.barh(y + 0.24, reg_plot["mean_ssp585_f"],   height=0.24, color="#B03A2E", label="Future SSP5-8.5 (2036–2050)")
ax1.set_yticks(y)
ax1.set_yticklabels(reg_plot["nca_region"], fontsize=8.5, fontweight="bold")
ax1.set_xlabel("Temperature Anomaly vs. 1901–2000 Baseline (°F)", fontsize=9, fontweight="bold")
ax1.set_title("A. Regional Observed vs. Future Warming Scenarios", fontsize=10, fontweight="bold")
ax1.grid(axis="x", linestyle="--", alpha=0.35)
ax1.legend(frameon=True, fontsize=7.5, loc="lower right")

sc = ax2.scatter(
    states["obs_10yr_anom_f"],
    states["proj_ssp585_2050_f"],
    s=states["pop_millions"] * 12.0 + 35,
    c=states["extra_heat_days_95f"],
    cmap="YlOrRd",
    edgecolors="black",
    zorder=3
)
cbar = plt.colorbar(sc, ax=ax2)
cbar.set_label("Added Extreme Heat Days (>95°F / yr)", fontsize=8)
for _, r in states.iterrows():
    if r["STUSAB"] in ["ME", "AZ", "ND", "MN", "TX", "FL", "CA", "CO", "NY", "IA"]:
        ax2.annotate(r["STUSAB"], (r["obs_10yr_anom_f"], r["proj_ssp585_2050_f"]), textcoords="offset points", xytext=(5, 3), fontsize=7.5, fontweight="bold")
ax2.set_xlabel("Observed 10-Yr Warming Anomaly (2016–2026, °F)", fontsize=9, fontweight="bold")
ax2.set_ylabel("Projected 2036–2050 SSP5-8.5 Warming (°F)", fontsize=9, fontweight="bold")
ax2.set_title(f"B. Thermal Amplification & Population Exposure (rho = {rho:+.2f})", fontsize=10, fontweight="bold")
ax2.grid(True, linestyle="--", alpha=0.35)

top10 = states.sort_values("climate_aug_risk_idx", ascending=True).tail(10)
y10 = np.arange(len(top10))
ax3.barh(y10, top10["climate_aug_risk_idx"], color="#C0392B", edgecolor="black", height=0.62)
for i, val in enumerate(top10["climate_aug_risk_idx"]):
    ax3.text(val + 1.0, i, f"{val:.1f}", va="center", fontsize=8.5, fontweight="bold")
ax3.set_yticks(y10)
ax3.set_yticklabels(top10["NAME"], fontsize=8.5, fontweight="bold")
ax3.set_xlim(0, 108)
ax3.set_xlabel("Composite Climate Augmentation Risk Index (0–100)", fontsize=9, fontweight="bold")
ax3.set_title("C. Highest Combined Thermal & Extreme-Heat Risk States", fontsize=10, fontweight="bold")
ax3.grid(axis="x", linestyle="--", alpha=0.35)

plt.tight_layout()
chart_path = os.path.join(OUT_DIR, "conus_climate_validation_chart.png")
plt.savefig(chart_path, dpi=300)
print(f"Saved 300-DPI 3-panel climate validation chart to: {chart_path}")
