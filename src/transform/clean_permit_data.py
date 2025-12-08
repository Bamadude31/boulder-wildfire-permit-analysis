import pandas as pd
import geopandas as gpd
from pathlib import Path
from shapely.geometry import Point


def clean_permit_data():
    """Clean Boulder permit data and subset to residential, 2020–2026.

    Note: This version does NOT geocode yet; it just cleans attributes.
    """

    print("Loading raw permit data...")
    df = pd.read_csv(
        "data/raw/permits/boulder_permits_2020_2026.csv",
        low_memory=False,
    )

    print(f"Loaded {len(df)} raw rows")

    # 1. Filter to residential permits using PermitType
    if "PermitType" in df.columns:
        residential_mask = df["PermitType"].str.contains(
            "Residential", case=False, na=False
        )
        df = df[residential_mask].copy()
        print(f"After residential filter: {len(df)} rows")
    else:
        print("Warning: 'PermitType' column not found; skipping residential filter.")

    # 2. Use IssuedDate as the main date field
    if "IssuedDate" in df.columns:
        df["IssuedDate"] = pd.to_datetime(df["IssuedDate"], errors="coerce")
        df = df.dropna(subset=["IssuedDate"])
        df["year"] = df["IssuedDate"].dt.year
        df["month"] = df["IssuedDate"].dt.month
    else:
        raise KeyError("Expected 'IssuedDate' column in permits CSV")

    # 3. Filter to 2020–2026
    df = df[(df["year"] >= 2020) & (df["year"] <= 2026)]
    print(f"After year filter (2020–2026): {len(df)} rows")

    # 4. (Optional placeholder) Geometry handling
    # For now, keep it as a plain DataFrame; you will attach geometry later
    gdf = gpd.GeoDataFrame(df, geometry=None)

    # Remove duplicates by PermitID if available
    if "PermitID" in gdf.columns:
        before = len(gdf)
        gdf = gdf.drop_duplicates(subset=["PermitID"])
        print(f"Removed {before - len(gdf)} duplicate PermitID rows")

    # 5. Save cleaned attribute data
    output_csv = Path("data/processed/permits_clean.csv")
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    gdf.to_csv(output_csv, index=False)

    print(f"✓ Cleaned {len(gdf)} residential permits (2020–2026)")
    print(f"✓ Date range: {gdf['year'].min()} to {gdf['year'].max()}")
    print(f"✓ Saved to {output_csv}")

    return gdf


if __name__ == "__main__":
    clean_permit_data()
