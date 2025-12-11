import pandas as pd
from pathlib import Path

def descriptive_stats():
    """Generate summary statistics for permits by risk level and year."""
    
    df = pd.read_csv("data/processed/permits_with_risk.csv")
    print(f"Total permits: {len(df)}")
    
    # Overall risk distribution
    print("\n=== Risk Distribution ===")
    print(df["wildfire_risk_level"].value_counts())
    print(f"\nRisk percentages:")
    print(df["wildfire_risk_level"].value_counts(normalize=True).mul(100).round(2))
    
    # By year
    print("\n=== Permits by Year ===")
    print(df["PermitYear"].value_counts().sort_index())
    
    # Marshall Fire cutoff: January 1, 2022
    pre_marshall = df[df["PermitYear"] < 2022]
    post_marshall = df[df["PermitYear"] >= 2022]
    
    print(f"\n=== Pre-Marshall Fire (2014-2021) ===")
    print(f"Total: {len(pre_marshall)}")
    print(f"Risk distribution:")
    print(pre_marshall["wildfire_risk_level"].value_counts(normalize=True).mul(100).round(2))
    
    print(f"\n=== Post-Marshall Fire (2022+) ===")
    print(f"Total: {len(post_marshall)}")
    print(f"Risk distribution:")
    print(post_marshall["wildfire_risk_level"].value_counts(normalize=True).mul(100).round(2))
    
    # Save summary to CSV
    summary = pd.DataFrame({
        'Period': ['Overall', 'Pre-Marshall', 'Post-Marshall'],
        'Total_Permits': [len(df), len(pre_marshall), len(post_marshall)],
        'High_Risk_%': [
            df[df['wildfire_risk_level']=='High'].shape[0] / len(df) * 100,
            pre_marshall[pre_marshall['wildfire_risk_level']=='High'].shape[0] / len(pre_marshall) * 100 if len(pre_marshall) > 0 else 0,
            post_marshall[post_marshall['wildfire_risk_level']=='High'].shape[0] / len(post_marshall) * 100 if len(post_marshall) > 0 else 0,
        ]
    })
    
    out_path = Path("outputs/reports/descriptive_stats.csv")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out_path, index=False)
    print(f"\n✓ Saved summary to {out_path}")

if __name__ == "__main__":
    descriptive_stats()
