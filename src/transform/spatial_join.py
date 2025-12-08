import geopandas as gpd
from pathlib import Path


def spatial_join_permits_history():
    """Join permits (with risk) to wildfire history perimeters."""

    permits_path = Path("data/processed/permits_with_risk.geojson")
    fires_path = Path("data/processed/wildfire_history_clean.geojson")
    output_geojson = Path("data/final/permits_with_risk_and_history.geojson")
    output_csv = Path("data/final/permits_with_risk_and_history.csv")

    print(f"Loading {permits_path}...")
    permits = gpd.read_file(permits_path)
    print(f"Permits: {len(permits)}")

    print(f"Loading {fires_path}...")
    fires = gpd.read_file(fires_path)
    print(f"Wildfire perimeters: {len(fires)}")

    if permits.crs != fires.crs:
        if permits.crs is not None:
            fires = fires.to_crs(permits.crs)
        else:
            raise ValueError("Permits CRS is None. Cannot reproject fires GeoDataFrame.")

    joined = gpd.sjoin(
        permits,
        fires[["NAME", "Label", "STARTDATE", "ContainDate", "geometry"]],
        how="left",
        predicate="within",
    )

    joined = joined.drop(columns=["index_right"], errors="ignore")

    output_geojson.parent.mkdir(parents=True, exist_ok=True)
    joined.to_file(output_geojson, driver="GeoJSON")
    joined.drop(columns=["geometry"]).to_csv(output_csv, index=False)

    print(f"✓ Spatial join complete: {len(joined)} permits")
    print(f"✓ Saved to {output_geojson} and {output_csv}")

    return joined


if __name__ == "__main__":
    spatial_join_permits_history()
