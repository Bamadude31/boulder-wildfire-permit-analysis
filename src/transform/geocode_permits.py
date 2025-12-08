import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from pathlib import Path


def fake_geocode(address: str):
    """Placeholder geocoder. Replace with real implementation."""
    return None, None  # lon, lat


def geocode_permits():
    """Geocode permit full_address → longitude/latitude → points."""

    input_path = Path("data/processed/permits_with_full_address.csv")
    output_geojson = Path("data/processed/permits_points.geojson")

    print(f"Loading {input_path}...")
    df = pd.read_csv(input_path, low_memory=False)
    print(f"Rows: {len(df)}")

    if "full_address" not in df.columns:
        raise KeyError("full_address column missing. Run build_full_addresses first.")

    # TODO: replace this loop with calls to a real geocoding API
    lon_list = []
    lat_list = []

    for addr in df["full_address"]:
        lon, lat = fake_geocode(addr)
        lon_list.append(lon)
        lat_list.append(lat)

    df["longitude"] = lon_list
    df["latitude"] = lat_list

    # Drop rows that failed geocoding
    df = df.dropna(subset=["longitude", "latitude"])
    print(f"Rows with valid coords: {len(df)}")

    geometry = [Point(xy) for xy in zip(df["longitude"], df["latitude"])]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs="EPSG:4326")

    output_geojson.parent.mkdir(parents=True, exist_ok=True)
    gdf.to_file(output_geojson, driver="GeoJSON")
    print(f"✓ Saved geocoded permits to {output_geojson}")

    return gdf


if __name__ == "__main__":
    geocode_permits()
