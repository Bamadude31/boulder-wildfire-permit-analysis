"""
Sample CO-WRA Forest Assets Risk raster at permit point locations.

Requirements:
    pip install rasterio geopandas pandas shapely

Inputs:
    - data/raw/wildfire/boulder_forest_assets_risk.tif
    - data/raw/permits/boulder_permits_2020_2024.csv
      (must have longitude/latitude columns, or pre-existing geometry)

Outputs:
    - data/processed/permits/boulder_permits_with_risk.csv
"""

from pathlib import Path

import geopandas as gpd
import pandas as pd
import rasterio
from rasterio.sample import sample_gen
from shapely.geometry import Point

# ---- CONFIG ----

PROJECT_ROOT = Path(
    "/Users/williamaldridge/Documents/College/03_WGU_MSDA_DE/"
    "WGU_D610/boulder-wildfire-permit-analysis"
)

RASTER_PATH = PROJECT_ROOT / "data/raw/wildfire/WHP_CO.tif"
PERMITS_CSV = PROJECT_ROOT / "data/raw/permits/boulder_permits_2020_2024.csv"
OUT_CSV = PROJECT_ROOT / "data/processed/permits/boulder_permits_with_risk.csv"

# Column names for coordinates in the permits CSV
LON_COL = "longitude"
LAT_COL = "latitude"


def main():
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)

    # 1. Load permits as GeoDataFrame
    df = pd.read_csv(PERMITS_CSV)
    if LON_COL not in df.columns or LAT_COL not in df.columns:
        raise ValueError(f"Expected {LON_COL} and {LAT_COL} columns in {PERMITS_CSV}")

    gdf = gpd.GeoDataFrame(
        df,
        geometry=[Point(xy) for xy in zip(df[LON_COL], df[LAT_COL])],
        crs="EPSG:4326",
    )

    # 2. Open raster and reproject permits to raster CRS
    if not RASTER_PATH.exists():
        raise FileNotFoundError(f"Raster not found: {RASTER_PATH}")

    with rasterio.open(RASTER_PATH) as src:
        raster_crs = src.crs
        print(f"Raster CRS: {raster_crs}")
        permits_in_raster_crs = gdf.to_crs(raster_crs)

        # 3. Sample raster at each permit location
        coords = [(geom.x, geom.y) for geom in permits_in_raster_crs.geometry]
        print(f"Sampling raster at {len(coords)} permit locations...")

        values = list(src.sample(coords))
        # values is list of 1D arrays (one band), take band 1
        risk_values = [v[0] if v is not None else None for v in values]

    # 4. Attach risk_value to original DataFrame and save
    df["risk_value"] = risk_values
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_CSV, index=False)
    print(f"✓ Wrote {len(df)} rows with risk_value to {OUT_CSV}")


if __name__ == "__main__":
    main()
