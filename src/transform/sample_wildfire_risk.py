import geopandas as gpd
import pandas as pd
import importlib
from pathlib import Path


def sample_wildfire_risk():
    """Sample WHP_CO.tif at permit point locations."""

    permits_path = Path("data/processed/permits_points.geojson")
    raster_path = Path("data/raw/wildfire/WHP_CO.tif")
    output_csv = Path("data/processed/permits_with_risk.csv")
    output_geojson = Path("data/processed/permits_with_risk.geojson")

    print(f"Loading permits from {permits_path}...")
    permits = gpd.read_file(permits_path)
    print(f"Permits with geometry: {len(permits)}")

    if permits.crs is None:
        raise ValueError("Permits GeoDataFrame has no CRS")

    # import rasterio at runtime to avoid requiring a top-level import that some linters/IDEs
    # may flag if the package is not installed in the analysis environment
    try:
        rasterio = importlib.import_module("rasterio")
    except Exception as e:
        raise ImportError(
            "The 'rasterio' package is required but could not be imported. "
            "Install it with 'pip install rasterio' or 'conda install -c conda-forge rasterio'. "
            f"Original error: {e}"
        )

    print(f"Opening raster {raster_path}...")
    with rasterio.open(raster_path) as src:
        raster_crs = src.crs
        print("Raster CRS:", raster_crs)

        permits_r = permits.to_crs(raster_crs)
        coords = [geom.coords[0] for geom in permits_r.geometry]

        # Sample raster values at point coordinates; src.sample returns an iterator of band arrays
        samples = list(src.sample(coords))

        # Extract first-band values and handle masked arrays / NaNs
        values = []
        for s in samples:
            try:
                # s may be a 1-D array of band values for the location
                first = s[0]
            except Exception:
                first = s
            # handle numpy masked arrays or other types
            try:
                v = float(first)
            except Exception:
                try:
                    v = float(getattr(first, "filled", lambda x: x)(float("nan")))
                except Exception:
                    v = float("nan")
            values.append(v)

    permits["risk_value"] = values

    # Simple binning into categories (adjust thresholds as you learn the distribution)
    q = permits["risk_value"].quantile([0.33, 0.66])
    low_thr, high_thr = q.iloc[0], q.iloc[1]

    def classify(v):
        if pd.isna(v):
            return "unknown"
        if v <= low_thr:
            return "low"
        elif v <= high_thr:
            return "medium"
        else:
            return "high"

    permits["risk_category"] = permits["risk_value"].apply(classify)

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    permits.to_file(output_geojson, driver="GeoJSON")
    permits.drop(columns=["geometry"]).to_csv(output_csv, index=False)

    print(f"✓ Saved {len(permits)} permits with risk to {output_csv}")
    print("Category counts:")
    print(permits["risk_category"].value_counts(dropna=False))

    return permits


if __name__ == "__main__":
    sample_wildfire_risk()
