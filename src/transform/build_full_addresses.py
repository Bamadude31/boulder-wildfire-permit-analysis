import pandas as pd
from pathlib import Path


def build_full_addresses():
    """Create standardized full_address field for permits."""

    input_path = Path("data/processed/permits_clean.csv")
    output_path = Path("data/processed/permits_with_full_address.csv")

    print(f"Loading {input_path}...")
    df = pd.read_csv(input_path, low_memory=False)
    print(f"Rows: {len(df)}")

    required = ["OriginalAddress", "OriginalCity", "OriginalState", "OriginalZip"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise KeyError(f"Missing columns: {missing}")

    # Normalize ZIP to string without .0
    df["OriginalZip"] = (
        df["OriginalZip"]
        .fillna("")
        .astype(str)
        .str.split(".")
        .str[0]
        .str.strip()
    )

    df["full_address"] = (
        df["OriginalAddress"].fillna("").astype(str).str.strip()
        + ", "
        + df["OriginalCity"].fillna("").astype(str).str.strip()
        + ", "
        + df["OriginalState"].fillna("").astype(str).str.strip()
        + " "
        + df["OriginalZip"]
    )

    print("Example addresses:")
    print(df["full_address"].head())

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"✓ Saved to {output_path}")

    return df


if __name__ == "__main__":
    build_full_addresses()
