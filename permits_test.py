import pandas as pd

df = pd.read_csv("data/processed/permits_with_risk.csv")
print("Columns in permits_with_risk.csv:")
print(df.columns.tolist())
print("\nFirst few rows:")
print(df.head())
print("\nData types:")
print(df.dtypes)
