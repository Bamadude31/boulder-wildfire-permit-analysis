import pandas as pd
from pathlib import Path


def calculate_descriptive_stats():
    """Descriptive stats for permits, with optional wildfire risk summaries."""

    # Prefer richer files, but skip if they are empty or missing key columns
    candidates = [
        Path("data/final/permits_with_risk_and_history.csv"),
        Path("data/processed/permits_with_risk.csv"),
        Path("data/processed/permits_clean.csv"),
    ]

    df = None
    used_path = None
    for path in candidates:
        if path.exists():
            tmp = pd.read_csv(path, low_memory=False)
            # Require at least some rows
            if len(tmp) == 0:
                continue
            df = tmp
            used_path = path
            break

    if df is None:
        raise FileNotFoundError("No non-empty permits file found in expected locations.")

    print(f"Loading {used_path}...")
    print(f"Rows: {len(df)}, Columns: {len(df.columns)}")

    # ---- Ensure year column exists ----
    if "year" not in df.columns:
        if "IssuedDate" in df.columns:
            df["IssuedDate"] = pd.to_datetime(df["IssuedDate"], errors="coerce")
            df["year"] = df["IssuedDate"].dt.year
        else:
            # For now, just skip year-based stats if no date is present
            print("\nNo 'year' or 'IssuedDate' column; skipping year-based summaries.")
            can_do_year = False
        can_do_year = True
    else:
        can_do_year = True

    # ---- Time-based summaries ----
    if can_do_year:
        by_year = df["year"].value_counts().sort_index().rename("permits")
        print("\nPermits by year:")
        print(by_year)

    # ---- Risk-based summaries (if available) ----
    if "risk_category" in df.columns:
        print("\nPermits by risk_category:")
        by_risk = df["risk_category"].value_counts(dropna=False)
        print(by_risk)

        # Derive high_risk flag for convenience
        df["high_risk"] = (df["risk_category"] == "high").astype(int)
        high_risk_permits = df["high_risk"].sum()
        total_permits = len(df)
        print(
            f"\nHigh risk permits: {high_risk_permits} "
            f"({high_risk_permits / total_permits:.1%} of all permits)"
        )

        if can_do_year:
            crosstab_year_risk = pd.crosstab(df["year"], df["risk_category"])
            print("\nYear × risk_category crosstab:")
            print(crosstab_year_risk)
    else:
        print("\nNo 'risk_category' column found; skipping risk-based summaries.")

    # ---- Optional period summaries (pre/post cutoff) ----
    if can_do_year and "risk_category" in df.columns:
        cutoff_year = 2021  # adjust for your research question
        df_valid = df.dropna(subset=["year"])
        df_valid["period"] = (df_valid["year"] >= cutoff_year).map(
            {False: "pre", True: "post"}
        )
        print("\nPermits by period (pre/post cutoff year):")
        print(df_valid["period"].value_counts())

        ct_period_risk = pd.crosstab(df_valid["period"], df_valid["risk_category"])
        print("\nPeriod × risk_category crosstab:")
        print(ct_period_risk)

    # ---- Save summary tables when they exist ----
    output_dir = Path("outputs/analysis")
    output_dir.mkdir(parents=True, exist_ok=True)

    if can_do_year:
        by_year.to_csv(output_dir / "permits_by_year.csv")

    if "risk_category" in df.columns:
        by_risk.to_csv(output_dir / "permits_by_risk_category.csv")
        if can_do_year:
            crosstab_year_risk.to_csv(output_dir / "year_by_risk_category.csv")

    print(f"\n✓ Descriptive stats written to {output_dir}")
    return df


if __name__ == "__main__":
    calculate_descriptive_stats()
