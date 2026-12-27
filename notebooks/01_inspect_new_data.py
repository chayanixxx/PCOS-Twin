import pandas as pd
from pathlib import Path


# ==============================
# PCOS-Twin
# Step 1: Inspect New Dataset
# ==============================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "raw" / "PCOS_data_without_infertility.xlsx"


print("=" * 60)
print("PCOS-Twin - New Dataset Inspection")
print("=" * 60)

print(f"\nLoading dataset:")
print(DATA_FILE)

# Load Excel file
df = pd.read_excel(DATA_FILE, sheet_name="Full_new")

print("\nDataset loaded successfully!")

# ------------------------------
# Basic information
# ------------------------------

print("\n" + "=" * 60)
print("1. DATASET SHAPE")
print("=" * 60)

print(f"Rows    : {df.shape[0]}")
print(f"Columns : {df.shape[1]}")


# ------------------------------
# Column names
# ------------------------------

print("\n" + "=" * 60)
print("2. COLUMN NAMES")
print("=" * 60)

for i, column in enumerate(df.columns, start=1):
    print(f"{i}. {column}")


# ------------------------------
# Target distribution
# ------------------------------

target = "PCOS (Y/N)"

print("\n" + "=" * 60)
print("3. TARGET DISTRIBUTION")
print("=" * 60)

if target in df.columns:
    print(df[target].value_counts(dropna=False))

    print("\nPercentage:")
    print(df[target].value_counts(normalize=True, dropna=False) * 100)

else:
    print(f"ERROR: Target column '{target}' was not found.")


# ------------------------------
# Missing values
# ------------------------------

print("\n" + "=" * 60)
print("4. MISSING VALUES")
print("=" * 60)

missing = df.isnull().sum()

missing = missing[missing > 0].sort_values(ascending=False)

if len(missing) == 0:
    print("No missing values found.")
else:
    print(missing)


# ------------------------------
# Duplicate rows
# ------------------------------

print("\n" + "=" * 60)
print("5. DUPLICATE ROWS")
print("=" * 60)

print(f"Duplicate rows: {df.duplicated().sum()}")


# ------------------------------
# Data types
# ------------------------------

print("\n" + "=" * 60)
print("6. DATA TYPES")
print("=" * 60)

print(df.dtypes)


# ------------------------------
# First 5 rows
# ------------------------------

print("\n" + "=" * 60)
print("7. FIRST 5 ROWS")
print("=" * 60)

print(df.head().to_string())


# ------------------------------
# Unique values of categorical
# columns
# ------------------------------

print("\n" + "=" * 60)
print("8. CATEGORICAL / YES-NO COLUMNS")
print("=" * 60)

for column in df.columns:
    unique_values = df[column].dropna().unique()

    if len(unique_values) <= 10:
        print(f"\n{column}")
        print(unique_values)


print("\n" + "=" * 60)
print("INSPECTION COMPLETE")
print("=" * 60)