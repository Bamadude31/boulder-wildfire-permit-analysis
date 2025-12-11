import pandas as pd
from scipy.stats import chi2_contingency
from pathlib import Path

def chi_square_test():
    """Test if permit distribution differs by risk level (pre vs post Marshall Fire)."""
    
    df = pd.read_csv("data/processed/permits_with_risk.csv")
    
    # Create period column
    df["Period"] = df["PermitYear"].apply(lambda y: "Pre-Marshall" if y < 2022 else "Post-Marshall")
    
    # Contingency table: Period × Risk Level
    contingency = pd.crosstab(df["Period"], df["wildfire_risk_level"])
    print("Contingency Table (Period × Risk Level):")
    print(contingency)
    
    # Run chi-square test
    chi2, p_value, dof, expected = chi2_contingency(contingency)
    
    print(f"\n=== Chi-Square Test Results ===")
    print(f"Chi-square statistic: {chi2:.4f}")
    print(f"P-value: {p_value:.6f}")
    print(f"Degrees of freedom: {dof}")
    print(f"Significance level: α = 0.05")
    
    if p_value < 0.05:
        print(f"\n✓ REJECT H₀ (p = {p_value:.6f} < 0.05)")
        print("Conclusion: Permit distribution DIFFERS significantly by risk level")
    else:
        print(f"\n✗ FAIL TO REJECT H₀ (p = {p_value:.6f} ≥ 0.05)")
        print("Conclusion: Permit distribution is INDEPENDENT of risk level")
    
    # Save results
    results_df = pd.DataFrame({
        'Metric': ['Chi2_Statistic', 'P_Value', 'Degrees_of_Freedom'],
        'Value': [chi2, p_value, dof]
    })
    
    out_path = Path("outputs/reports/chi_square_results.csv")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    results_df.to_csv(out_path, index=False)
    print(f"\n✓ Saved results to {out_path}")

if __name__ == "__main__":
    chi_square_test()
