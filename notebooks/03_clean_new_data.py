import pandas as pd
from pathlib import Path


# ==========================================
# PCOS-Twin
# Step 3: Clean New Dataset
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "raw"
    / "PCOS_data_without_infertility.xlsx"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "cleaned_pcos_data.csv"


print("=" * 70)
print("PCOS-Twin - Cleaning New Dataset")
print("=" * 70)


# ==========================================
# 1. Load original Excel file
# ==========================================

print("\nLoading original dataset...")

df = pd.read_excel(
    INPUT_FILE,
    sheet_name="Full_new"
)

print(f"Original rows    : {df.shape[0]}")
print(f"Original columns : {df.shape[1]}")


# ==========================================
# 2. Remove useless columns
# ==========================================

columns_to_remove = [
    "Sl. No",
    "Patient File No.",
    "Unnamed: 44"
]

existing_columns = [
    col for col in columns_to_remove
    if col in df.columns
]

df = df.drop(columns=existing_columns)

print("\nRemoved columns:")
for col in existing_columns:
    print(f"  - {col}")


# ==========================================
# 3. Clean column names
# ==========================================

df.columns = (
    df.columns
    .str.strip()
    .str.replace(r"\s+", " ", regex=True)
)

print("\nColumn names cleaned.")


# ==========================================
# 4. Convert text-numeric columns
# ==========================================

numeric_columns = [
    "II beta-HCG(mIU/mL)",
    "AMH(ng/mL)"
]

for col in numeric_columns:

    if col in df.columns:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

        print(f"Converted to numeric: {col}")


# ==========================================
# 5. Handle missing values
# ==========================================

print("\nMissing values before handling:")

missing_before = df.isnull().sum()
missing_before = missing_before[missing_before > 0]

if len(missing_before) == 0:
    print("  None")
else:
    print(missing_before)


# Fill numeric missing values using median
numeric_cols = df.select_dtypes(
    include=["number"]
).columns

for col in numeric_cols:

    if df[col].isnull().any():

        median_value = df[col].median()

        df[col] = df[col].fillna(median_value)

        print(
            f"Filled missing numeric value in "
            f"'{col}' using median: {median_value}"
        )


# ==========================================
# 6. Check duplicate rows
# ==========================================

duplicates = df.duplicated().sum()

print(f"\nDuplicate rows: {duplicates}")

if duplicates > 0:
    df = df.drop_duplicates()

    print(
        f"Removed {duplicates} duplicate rows."
    )


# ==========================================
# 7. Basic validation
# ==========================================

print("\n" + "=" * 70)
print("VALIDATION")
print("=" * 70)

print(f"Final rows    : {df.shape[0]}")
print(f"Final columns : {df.shape[1]}")

print("\nRemaining missing values:")

remaining_missing = df.isnull().sum()
remaining_missing = remaining_missing[
    remaining_missing > 0
]

if len(remaining_missing) == 0:
    print("  None")
else:
    print(remaining_missing)


# ==========================================
# 8. Validate target
# ==========================================

target = "PCOS (Y/N)"

print("\nTarget distribution:")

if target in df.columns:

    print(
        df[target]
        .value_counts()
        .sort_index()
    )

else:

    raise ValueError(
        f"Target column '{target}' was not found."
    )


# ==========================================
# 9. Save cleaned dataset
# ==========================================

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\n" + "=" * 70)
print("CLEANING COMPLETE")
print("=" * 70)

print(f"\nCleaned dataset saved to:")
print(OUTPUT_FILE)

print("\nOriginal Excel file was NOT modified.")