import requests
import pandas as pd
from pathlib import Path


def download_census_permits():
    """Download building permit data from U.S. Census Bureau API."""

    BASE_URL = "https://api.census.gov/data/timeseries/eits/bps"

    params = {
        "get": "cell_value,data_type_code,time_slot_id",
        "for": "county:013",
        "in": "state:08",  # Colorado
        "time": "2020,2021,2022,2023,2024",
    }

    print("Downloading Census building permit data...")
    response = requests.get(BASE_URL, params=params)

    if response.status_code == 200:
        data = response.json()
        df = pd.DataFrame(data[1:], columns=data[0])

        output_path = Path("data/raw/permits/census_permits_boulder.csv")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)

        print(f"✓ Downloaded {len(df)} records to {output_path}")
    else:
        print(f"✗ Error: {response.status_code}")
        print(f"URL was: {response.url}")


if __name__ == "__main__":
    download_census_permits()
