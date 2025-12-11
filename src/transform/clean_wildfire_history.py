# src/transform/clean_wildfire_history.py

import geopandas as gpd
from pathlib import Path


def clean_wildfire_history():
    """Clean and standardize wildfire history polygons for Boulder County."""

    print("Loading wildfire history data...")
    gdf = gpd.read_file("data/raw/wildfire/Wildfire_History.geojson")

    # Ensure CRS is WGS84 (EPSG:4326)
    if gdf.crs is not None and gdf.crs.to_string() != "EPSG:4326":
        print(f"Reprojecting from {gdf.crs} to EPSG:4326...")
        gdf = gdf.to_crs("EPSG:4326")

    # Select relevant columns
    columns_to_keep = [
        "NAME",
        "Label",
        "STARTDATE",
        "ContainDate",
        "FireCause",
        "Acres",
        "StructuresDestroyed",
        "DamageCost",
        "FirefightCost",
        "Fatalities",
        "geometry",
    ]
    available_cols = [c for c in columns_to_keep if c in gdf.columns]
    gdf_clean = gdf[available_cols].copy()

    # Remove invalid geometries
    gdf_clean = gdf_clean[gdf_clean.geometry.notnull()]
    gdf_clean = gdf_clean[gdf_clean.geometry.is_valid]

    # Save cleaned wildfire *history* layer
    output_path = Path("data/processed/wildfire_history_clean.geojson")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    gdf_clean.to_file(output_path, driver="GeoJSON")

    print(f"✓ Cleaned wildfire history saved to {output_path}")
    print(f"✓ {len(gdf_clean)} valid geometries")
    print(f"✓ Columns: {list(gdf_clean.columns)}")

    return gdf_clean


if __name__ == "__main__":
    clean_wildfire_history()
