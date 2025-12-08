import pandas as pd
from pathlib import Path


def calculate_descriptive_stats():
    """Descriptive stats for cleaned residential permits."""

    input_path = Path("data/processed/permits_clean.csv")
    if not input_path.exists():
        raise FileNotFoundError(f"{input_path} not found. Run clean_permit_data.py first.")

    df = pd.read_csv(input_path, low_memory=False)
    print(df.shape)

    print("=" * 60)
    print("DESCRIPTIVE STATISTICS")
    print("=" * 60)

    # Ensure year column exists
    if "year" not in df.columns:
        if "IssuedDate" in df.columns:
            df["IssuedDate"] = pd.to_datetime(df["IssuedDate"], errors="coerce")
            df["year"] = df["IssuedDate"].dt.year
        else:
            print("No 'year' or 'IssuedDate' column; skipping year-based stats.")
            return df

    # Permits by year
    by_year = df["year"].value_counts().sort_index().rename("permits")
    print("\nPermits by year:")
    print(by_year)

    # Top permit types
    if "PermitType" in df.columns:
        print("\nTop PermitType categories:")
        print(df["PermitType"].value_counts().head(10))

    # Save summary
    output_dir = Path("outputs/analysis")
    output_dir.mkdir(parents=True, exist_ok=True)
    by_year.to_csv(output_dir / "permits_by_year.csv")

    print(f"\n✓ Descriptive stats written to {output_dir}")
    return df


if __name__ == "__main__":
    calculate_descriptive_stats()
