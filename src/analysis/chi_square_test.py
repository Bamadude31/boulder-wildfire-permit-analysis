import pandas as pd
from pathlib import Path
from scipy.stats import chi2_contingency


def run_chi_square(alpha: float = 0.05):
    """
    Temporary chi-square test using cleaned permits only.
    For now: year × PermitType.
    Later: replace with period × risk_category once permits_with_risk exists.
    """

    input_path = Path("data/processed/permits_clean.csv")
    if not input_path.exists():
        raise FileNotFoundError(f"{input_path} not found. Run clean_permit_data.py first.")

    df = pd.read_csv(input_path, low_memory=False)

    # Ensure year
    if "year" not in df.columns:
        if "IssuedDate" in df.columns:
            df["IssuedDate"] = pd.to_datetime(df["IssuedDate"], errors="coerce")
            df["year"] = df["IssuedDate"].dt.year
        else:
            raise KeyError("Need 'year' or 'IssuedDate' in permits_clean.csv")

    # Choose a categorical variable for now; later this will be risk_category
    if "PermitType" not in df.columns:
        raise KeyError("Need 'PermitType' column for this placeholder chi-square test.")

    df = df.dropna(subset=["year", "PermitType"])

    # Build contingency table: year × PermitType
    contingency_table = pd.crosstab(df["year"], df["PermitType"])
    print("Contingency table (year × PermitType):")
    print(contingency_table)

    chi2, p_value, dof, expected = chi2_contingency(contingency_table)
    expected_df = pd.DataFrame(expected, index=contingency_table.index, columns=contingency_table.columns)

    output_dir = Path("outputs/analysis")
    output_dir.mkdir(parents=True, exist_ok=True)
    results_path = output_dir / "chi_square_results.txt"

    with open(results_path, "w") as f:
        f.write("CHI-SQUARE TEST OF INDEPENDENCE\n")
        f.write("=" * 40 + "\n\n")
        f.write("Contingency Table (year × PermitType):\n")
        f.write(contingency_table.to_string() + "\n\n")
        f.write("Test Results:\n")
        f.write(f"   Chi-square statistic: {chi2:.4f}\n")
        f.write(f"   Degrees of freedom: {dof}\n")
        f.write(f"   P-value: {p_value:.4f}\n\n")
        f.write(f"Interpretation (α = {alpha}):\n")
        if p_value < alpha:
            f.write(f"   REJECT null hypothesis (p = {p_value:.4f} < {alpha})\n")
            f.write("   Conclusion: Year and PermitType are NOT independent.\n")
        else:
            f.write(f"   FAIL TO REJECT null hypothesis (p = {p_value:.4f} >= {alpha})\n")
            f.write("   Conclusion: Year and PermitType are independent.\n\n")
        f.write("Expected Frequencies (if null hypothesis were true):\n")
        f.write(expected_df.to_string() + "\n")

    print(f"\n✓ Chi-square results written to {results_path}")
    return chi2, p_value, dof


if __name__ == "__main__":
    run_chi_square()
