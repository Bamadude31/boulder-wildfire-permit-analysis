# src/transform/geocode_permits.py
# src/geocode/geocode_permits.py

from pathlib import Path
from typing import Final, Optional

import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter
from geopy.exc import GeocoderTimedOut

GEOCODER_TIMEOUT: Final[float] = 10.0

def is_valid_boulder_county_coords(lat: float, lon: float) -> bool:
    """
    Check if coordinates fall within Boulder County bounds.
    Boulder County: ~39.5-40.5°N, -105.7 to -105.0°W
    """
    return (39.5 <= lat <= 40.5) and (-105.7 <= lon <= -105.0)


def geocode_permits() -> Optional[gpd.GeoDataFrame]:
    """Geocode cleaned permits using Nominatim and save as CSV + GeoJSON."""
    df = pd.read_csv("data/processed/permits_clean.csv", low_memory=False)
    print(f"Loaded {len(df)} cleaned permits")

    required = ["OriginalAddress", "OriginalCity", "OriginalState", "OriginalZip"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise KeyError(f"Missing required columns: {missing}")

    # Normalize components as strings and build full_address
    addr = df["OriginalAddress"].fillna("").astype(str).str.strip()
    city = df["OriginalCity"].fillna("").astype(str).str.strip()
    state = df["OriginalState"].fillna("CO").astype(str).str.strip()
    zip_ = (
        df["OriginalZip"]
        .fillna("")
        .astype(str)
        .str.split(".")
        .str[0]
        .str.strip()
    )

    # Build full address
    df["full_address"] = (
        addr + ", " + city + ", " + state + " " + zip_
    )

    print("Example full_address values:")
    print(df["full_address"].head())

    # Set up Nominatim geocoder (simple, no viewbox)
    geolocator = Nominatim(
        user_agent="boulder_wildfire_analysis",
        timeout=GEOCODER_TIMEOUT,
    )

    def safe_geocode(address: str):
        """
        Wrapper that geocodes and validates results are in Boulder County.
        """
        try:
            location = geolocator.geocode(address)
            
            # Validate coordinates are in Boulder County
            if location:
                if is_valid_boulder_county_coords(location.latitude, location.longitude):
                    return location
                else:
                    # Coordinates outside Boulder County
                    return None
            return None
            
        except GeocoderTimedOut:
            return None
        except Exception as e:
            print(f"⚠ Error geocoding '{address[:40]}': {str(e)[:40]}")
            return None

    geocode = RateLimiter(
        safe_geocode,
        min_delay_seconds=1.5,    # Nominatim user agent: be respectful
        max_retries=1,
        error_wait_seconds=3.0,
    )

    print("Geocoding addresses (this can take a few minutes)...")
    df["location"] = df["full_address"].apply(geocode)

    df["latitude"] = df["location"].apply(lambda loc: loc.latitude if loc else None)
    df["longitude"] = df["location"].apply(lambda loc: loc.longitude if loc else None)

    # Count results
    total = len(df)
    geocoded = df["latitude"].notna().sum()
    success_pct = (geocoded / total * 100) if total > 0 else 0
    print(f"\n✓ Geocoding results: {geocoded}/{total} ({success_pct:.1f}%)")

    # Keep only successfully geocoded rows
    df = df.dropna(subset=["latitude", "longitude"])
    
    if df.empty:
        print("✗ No permits were successfully geocoded; aborting save.")
        return None

    print(f"✓ Proceeding with {len(df)} successfully geocoded permits")

    # Create GeoDataFrame
    geometry = [Point(xy) for xy in zip(df["longitude"], df["latitude"])]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs="EPSG:4326")

    # Save outputs
    out_csv = Path("data/processed/permits_geocoded.csv")
    out_geojson = Path("data/processed/permits_geocoded.geojson")
    out_csv.parent.mkdir(parents=True, exist_ok=True)

    gdf.to_csv(out_csv, index=False)
    gdf.to_file(out_geojson, driver="GeoJSON")

    print(f"\n✓ Saved {len(gdf)} geocoded permits")
    print(f"  CSV: {out_csv}")
    print(f"  GeoJSON: {out_geojson}")
    
    # Summary statistics
    print(f"\n✓ Final coordinate bounds:")
    print(f"  Latitude: {gdf.geometry.y.min():.4f}° to {gdf.geometry.y.max():.4f}°")
    print(f"  Longitude: {gdf.geometry.x.min():.4f}° to {gdf.geometry.x.max():.4f}°")
    
    return gdf


if __name__ == "__main__":
    geocode_permits()
