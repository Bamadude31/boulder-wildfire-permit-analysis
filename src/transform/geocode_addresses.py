# src/transform/geocode_addresses.py

import pandas as pd
from pathlib import Path

# Placeholder geocode function – replace with a real service later
def fake_geocode(address: str):
    """Return dummy lon/lat for now. Replace with real geocoder."""
    return None, None


def geocode_permits():
    """Create full addresses and (optionally) geocode residential permits."""

    print("Loading cleaned permit data...")
    # Use the cleaned subset from clean_permit_data.py
    df = pd.read_csv("data/processed/permits_clean.csv", low_memory=False)
    print(f"Loaded {len(df)} cleaned residential permits")

    # Ensure required columns exist
    required_cols = ["OriginalAddress", "OriginalCity", "OriginalState", "OriginalZip"]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise KeyError(f"Missing required columns in permits_clean.csv: {missing}")

    # Build a full address string
    df["OriginalZip"] = df["OriginalZip"].fillna("").astype(str).str.split(".").str[0]
    df["full_address"] = (
        df["OriginalAddress"].fillna("").astype(str).str.strip()
        + ", "
        + df["OriginalCity"].fillna("").astype(str).str.strip()
        + ", "
        + df["OriginalState"].fillna("").astype(str).str.strip()
        + " "
        + df["OriginalZip"].fillna("").astype(str).str.strip()
    )

    print("Example full addresses:")
    print(df["full_address"].head())

    # OPTIONAL: geocode (stubbed for now to avoid long API calls)
    # lon_list = []
    # lat_list = []
    # for addr in df["full_address"]:
    #     lon, lat = real_geocode(addr)
    #     lon_list.append(lon)
    #     lat_list.append(lat)
    #
    # df["longitude"] = lon_list
    # df["latitude"] = lat_list

    # For now, just save the full_address column; you can geocode later
    output_path = Path("data/processed/permits_with_full_address.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    print(f"✓ Added full_address for {len(df)} permits")
    print(f"✓ Saved to {output_path}")

    return df


if __name__ == "__main__":
    geocode_permits()
