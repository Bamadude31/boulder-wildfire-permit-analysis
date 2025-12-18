import geopandas as gpd
from pathlib import Path
from pyproj import CRS
from typing import cast
import pandas as pd   # NEW

def join_permits_to_risk():
    permits = gpd.read_file("data/processed/permits_geocoded.geojson")
    risk = gpd.read_file("data/processed/wildfire_risk_clean.geojson")

    print(f"Permits rows: {len(permits)}")
    print(f"Risk polygons: {len(risk)}")

    # ---- NEW: derive PermitYear from permit date column ----
    # Replace "IssueDate" below with the actual date column name in your geocoded file
    permits["PermitYear"] = (
        pd.to_datetime(permits["IssuedDate"], errors="coerce").dt.year
    )

    # Ensure risk CRS
    if risk.crs is None:
        raise ValueError("Risk layer has no CRS; set it before joining.")

    risk_crs: CRS = cast(CRS, risk.crs)

    if permits.crs != risk_crs:
        if permits.crs is None:
            raise ValueError("Permits layer has no CRS; set it before reprojection.")
        permits = permits.to_crs(risk_crs)

    joined = gpd.sjoin(permits, risk, how="left", predicate="within")

    if "RISK_SCORE" in joined.columns:
        threshold = joined["RISK_SCORE"].median()
        joined["wildfire_risk_level"] = joined["RISK_SCORE"].apply(
            lambda v: "High" if v > threshold else "Low"
        )
    else:
        joined["wildfire_risk_level"] = "Unknown"

    out_geojson = Path("data/processed/permits_with_risk.geojson")
    out_csv = Path("data/processed/permits_with_risk.csv")
    out_geojson.parent.mkdir(parents=True, exist_ok=True)

    joined.to_file(out_geojson, driver="GeoJSON")
    joined.drop(columns=["geometry"]).to_csv(out_csv, index=False)

    print(f"✓ permits_with_risk rows: {len(joined)}")

if __name__ == "__main__":
    join_permits_to_risk()
