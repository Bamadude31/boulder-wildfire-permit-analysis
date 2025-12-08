import pandas as pd
import numpy as np
from scipy.stats import chi2_contingency
from pathlib import Path

def perform_chi_square_test():
    """Perform chi-square test of independence."""
    
    # Load data
    df = pd.read_csv("data/processed/permits_clean.csv", low_memory=False)
    print(df.shape)
    
    # Create period variable
    df['period'] = df['year'].apply(lambda x: 'Pre-2021' if x < 2021 else 'Post-2021')
    
    print("=" * 60)
    print("CHI-SQUARE TEST OF INDEPENDENCE")
    print("=" * 60)
    
    # Create contingency table
    contingency_table = pd.crosstab(df['period'], df['high_risk'])
    contingency_table.columns = ['Low Risk', 'High Risk']
    
    print("\nContingency Table:")
    print(contingency_table)
    
    # Perform chi-square test
    chi2, p_value, dof, expected_freq = chi2_contingency(contingency_table)
    
    print(f"\n📊 Test Results:")
    print(f"   Chi-square statistic: {chi2:.4f}")
    print(f"   Degrees of freedom: {dof}")
    print(f"   P-value: {p_value:.4f}")
    
    # Interpret results
    alpha = 0.05
    print(f"\n🔍 Interpretation (α = {alpha}):")
    
    if p_value < alpha:
        print(f"   ✓ REJECT null hypothesis (p = {p_value:.4f} < {alpha})")
        print(f"   ✓ Conclusion: Wildfire risk level DOES statistically")
        print(f"     significantly affect where permits are issued.")
    else:
        print(f"   ✗ FAIL TO REJECT null hypothesis (p = {p_value:.4f} >= {alpha})")
        print(f"   ✗ Conclusion: Wildfire risk level does NOT statistically")
        print(f"     significantly affect where permits are issued.")
    
    print(f"\nExpected Frequencies (if null hypothesis were true):")
    expected_df = pd.DataFrame(
        expected_freq,
        index=contingency_table.index,
        columns=contingency_table.columns
    )
    print(expected_df)
    
    # Save results
    output_path = Path('outputs/reports/chi_square_test_results.txt')
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        f.write("CHI-SQUARE TEST OF INDEPENDENCE\n")
        f.write("=" * 60 + "\n\n")
        f.write("Research Question:\n")
        f.write("To what extent does wildfire risk level affect where residential\n")
        f.write("building permits are issued in Boulder County (2020-2024)?\n\n")
        f.write("Null Hypothesis (H₀):\n")
        f.write("Wildfire risk level does NOT statistically significantly affect\n")
        f.write("where permits are issued.\n\n")
        f.write("Alternative Hypothesis (H₁):\n")
        f.write("Wildfire risk level DOES statistically significantly affect\n")
        f.write("where permits are issued.\n\n")
        f.write("Contingency Table:\n")
        f.write(contingency_table.to_string())
        f.write(f"\n\nChi-square statistic: {chi2:.4f}\n")
        f.write(f"Degrees of freedom: {dof}\n")
        f.write(f"P-value: {p_value:.4f}\n\n")
        
        if p_value < alpha:
            f.write(f"Decision: REJECT null hypothesis (p < {alpha})\n")
            f.write("Conclusion: Wildfire risk level DOES statistically significantly\n")
            f.write("affect where residential permits are issued in Boulder County.\n")
        else:
            f.write(f"Decision: FAIL TO REJECT null hypothesis (p >= {alpha})\n")
            f.write("Conclusion: Insufficient evidence that wildfire risk level\n")
            f.write("statistically significantly affects permit locations.\n")
    
    print(f"\n✓ Results saved to {output_path}")
    
    return chi2, p_value, contingency_table

if __name__ == "__main__":
    perform_chi_square_test()
