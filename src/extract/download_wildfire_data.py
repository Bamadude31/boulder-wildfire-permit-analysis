import requests
import geopandas as gpd
from pathlib import Path

# ArcGIS REST API endpoint (example - verify actual URL)
WILDFIRE_API_URL = "https://services.arcgis.com/[service-id]/arcgis/rest/services/CO_WRA/FeatureServer/0/query"

def download_boulder_wildfire_risk():
    """Download Boulder County wildfire risk data from CO-WRA."""
    
    params = {
        'where': "COUNTY='BOULDER'",  # Filter for Boulder County
        'outFields': '*',
        'f': 'geojson'
    }
    
    print("Downloading Boulder County wildfire risk data...")
    response = requests.get(WILDFIRE_API_URL, params=params)
    
    if response.status_code == 200:
        output_path = Path('data/raw/wildfire/boulder_wildfire_risk.geojson')
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            f.write(response.text)
        
        print(f"✓ Downloaded to {output_path}")
        
        # Verify the data
        gdf = gpd.read_file(output_path)
        print(f"✓ Loaded {len(gdf)} features")
        print(f"✓ Columns: {list(gdf.columns)}")
        
    else:
        print(f"✗ Error: {response.status_code}")

if __name__ == "__main__":
    download_boulder_wildfire_risk()
