from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_FILE = PROJECT_ROOT / "data" / "processed" / "cleaned_pcos_data.csv"

df = pd.read_csv(PROCESSED_FILE)

print("\n--- DATASET COLUMNS & UNIQUE VALUES ---")
for col in df.columns:
    print(f"Column: '{col}' | Unique Values Count: {df[col].nunique()} | Sample Values: {df[col].unique()[:3]}")
print("---------------------------------------\n")