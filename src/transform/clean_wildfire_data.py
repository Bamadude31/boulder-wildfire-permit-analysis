import geopandas as gpd
import pandas as pd
from pathlib import Path

def clean_wildfire_data():
    """Clean and standardize wildfire risk data for Boulder County."""
    
    print("Loading raw wildfire data...")
    gdf = gpd.read_file('data/raw/wildfire/boulder_wildfire_risk.geojson')
    
    # Ensure CRS is WGS84 (EPSG:4326)
    if gdf.crs != 'EPSG:4326':
        print(f"Reprojecting from {gdf.crs} to EPSG:4326...")
        gdf = gdf.to_crs('EPSG:4326')
    
    # Select relevant columns (adjust based on actual column names)
    columns_to_keep = [
        'geometry',
        'BURN_PROB',      # Burn probability
        'FLAME_LEN',      # Flame length
        'RISK_SCORE',     # Overall risk score
        'EXPOSURE_TYPE'   # Direct/Indirect/Minimal
    ]
    
    # Filter columns that exist
    available_cols = [col for col in columns_to_keep if col in gdf.columns]
    gdf_clean = gdf[available_cols].copy()
    
    # Create binary risk flag (customize threshold as needed)
    # Example: High risk if burn_prob > median or risk_score > 50
    if 'RISK_SCORE' in gdf_clean.columns:
        threshold = gdf_clean['RISK_SCORE'].median()
        gdf_clean['high_risk'] = (gdf_clean['RISK_SCORE'] > threshold).astype(int)
        print(f"Risk threshold set at: {threshold}")
    
    # Remove any invalid geometries
    gdf_clean = gdf_clean[gdf_clean.geometry.is_valid]
    
    # Save cleaned data
    output_path = Path('data/processed/wildfire_risk_clean.geojson')
    output_path.parent.mkdir(parents=True, exist_ok=True)
    gdf_clean.to_file(output_path, driver='GeoJSON')
    
    print(f"✓ Cleaned wildfire data saved to {output_path}")
    print(f"✓ {len(gdf_clean)} valid geometries")
    print(f"✓ Columns: {list(gdf_clean.columns)}")
    
    return gdf_clean

if __name__ == "__main__":
    clean_wildfire_data()
