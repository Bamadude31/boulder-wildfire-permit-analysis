"""Utilities for cleaning Boulder permit data for wildfire analysis."""
from pathlib import Path
from typing import Optional

import pandas as pd


RAW_PATH = Path("data/raw/permits/boulder_permits_2020_2026.csv")
OUTPUT_PATH = Path("data/processed/permits_clean.csv")


def _coerce_issued_date(df: pd.DataFrame, column: str = "IssuedDate") -> pd.DataFrame:
    """Ensure the IssuedDate column is datetime-like before using .dt accessors.

    This avoids .dt attribute errors by coercing values to datetime and
    dropping rows that cannot be parsed. If the dtype still isn't datetime64
    after coercion, a ValueError is raised with context about bad values.
    """
    if column not in df.columns:
        raise KeyError(f"Expected '{column}' column in permits CSV")

    parsed = pd.to_datetime(df[column], errors="coerce")
    failed = parsed.isna()

    if failed.any():
        bad_examples = (
            df.loc[failed, column]
            .dropna()
            .astype(str)
            .value_counts()
            .head(3)
            .to_dict()
        )
        print(
            "Warning: Dropping rows with unparseable dates in 'IssuedDate':",
            bad_examples,
        )

    parsed_df = df.loc[~failed].copy()
    parsed_df[column] = parsed

    if not pd.api.types.is_datetime64_any_dtype(parsed_df[column]):
        raise ValueError(
            "IssuedDate is not datetime-like even after coercion; "
            "check the source data for unexpected formats."
        )

    return parsed_df


def clean_permit_data(
    input_path: Optional[Path] = None, output_path: Optional[Path] = None
) -> pd.DataFrame:
    """Load, clean, and save Boulder residential permits for 2020–2026.

    The function:
    * Loads the raw permits CSV.
    * Filters to residential permits using PermitType when available.
    * Coerces IssuedDate to datetime and derives year/month.
    * Restricts the data to 2020–2026 and drops duplicate PermitID rows.
    * Saves the cleaned CSV to data/processed/permits_clean.csv by default.
    """
    input_path = input_path or RAW_PATH
    output_path = output_path or OUTPUT_PATH

    print(f"Loading raw permit data from {input_path}...")
    df = pd.read_csv(input_path, low_memory=False)
    print(f"Loaded {len(df)} raw rows")

    # Filter to residential permits when possible
    if "PermitType" in df.columns:
        residential_mask = df["PermitType"].astype(str).str.contains(
            "Residential", case=False, na=False
        )
        df = df.loc[residential_mask].copy()
        print(f"After residential filter: {len(df)} rows")
    else:
        print("Warning: 'PermitType' column not found; skipping residential filter.")

    # Ensure IssuedDate is datetime-like
    df = _coerce_issued_date(df, column="IssuedDate")

    # Safe .dt access: _coerce_issued_date guarantees datetime64 dtype
    df["year"] = df["IssuedDate"].dt.year
    df["month"] = df["IssuedDate"].dt.month

    # Restrict to analysis window
    df = df[(df["year"] >= 2020) & (df["year"] <= 2026)]
    print(f"After year filter (2020–2026): {len(df)} rows")

    # Drop duplicate permits if ID is available
    if "PermitID" in df.columns:
        before = len(df)
        df = df.drop_duplicates(subset=["PermitID"])
        print(f"Removed {before - len(df)} duplicate PermitID rows")

    # Persist cleaned data
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    print(f"✓ Cleaned {len(df)} residential permits (2020–2026)")
    print(f"✓ Date range: {df['year'].min()} to {df['year'].max()}")
    print(f"✓ Saved to {output_path}")

    return df


if __name__ == "__main__":
    clean_permit_data()
