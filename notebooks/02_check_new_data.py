import pandas as pd
from pathlib import Path


# ==========================================
# PCOS-Twin
# Step 2: New Dataset Quality Check
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "raw" / "PCOS_data_without_infertility.xlsx"


print("=" * 70)
print("PCOS-Twin - New Dataset Quality Check")
print("=" * 70)

# Load original dataset
df = pd.read_excel(DATA_FILE, sheet_name="Full_new")

print(f"\nDataset: {DATA_FILE}")
print(f"Rows: {df.shape[0]}")
print(f"Columns: {df.shape[1]}")


# ==========================================
# 1. Check columns that should be removed
# ==========================================

print("\n" + "=" * 70)
print("1. USELESS / IDENTIFIER COLUMNS")
print("=" * 70)

possible_remove = [
    "Sl. No",
    "Patient File No.",
    "Unnamed: 44"
]

for col in possible_remove:
    if col in df.columns:
        print(f"Found: {col}")


# ==========================================
# 2. Check object columns
# ==========================================

print("\n" + "=" * 70)
print("2. OBJECT / TEXT COLUMNS")
print("=" * 70)

object_columns = df.select_dtypes(include=["object"]).columns

for col in object_columns:
    print(f"\nColumn: {col}")
    print("Unique values:")
    print(df[col].dropna().unique()[:30])


# ==========================================
# 3. Missing values
# ==========================================

print("\n" + "=" * 70)
print("3. MISSING VALUES")
print("=" * 70)

missing = df.isnull().sum()
missing = missing[missing > 0].sort_values(ascending=False)

if len(missing) == 0:
    print("No missing values.")
else:
    print(missing)


# ==========================================
# 4. Check unusual numerical values
# ==========================================

print("\n" + "=" * 70)
print("4. IMPORTANT NUMERICAL CHECKS")
print("=" * 70)

columns_to_check = [
    " Age (yrs)",
    "Weight (Kg)",
    "Height(Cm) ",
    "BMI",
    "Cycle length(days)",
    "Marraige Status (Yrs)",
    "BP _Systolic (mmHg)",
    "BP _Diastolic (mmHg)",
    "Follicle No. (L)",
    "Follicle No. (R)",
    "Avg. F size (L) (mm)",
    "Avg. F size (R) (mm)",
    "Endometrium (mm)"
]

for col in columns_to_check:

    if col not in df.columns:
        continue

    print(f"\n--- {col} ---")

    print("Minimum:", df[col].min())
    print("Maximum:", df[col].max())

    # Show unusually low values
    print("Lowest 10 values:")
    print(df[col].sort_values().head(10).to_list())

    # Show unusually high values
    print("Highest 10 values:")
    print(df[col].sort_values(ascending=False).head(10).to_list())


# ==========================================
# 5. Check binary columns
# ==========================================

print("\n" + "=" * 70)
print("5. BINARY / YES-NO COLUMNS")
print("=" * 70)

binary_columns = [
    "PCOS (Y/N)",
    "Pregnant(Y/N)",
    "Weight gain(Y/N)",
    "hair growth(Y/N)",
    "Skin darkening (Y/N)",
    "Hair loss(Y/N)",
    "Pimples(Y/N)",
    "Fast food (Y/N)",
    "Reg.Exercise(Y/N)"
]

for col in binary_columns:

    if col in df.columns:
        print(f"\n{col}")
        print(df[col].value_counts(dropna=False).sort_index())


# ==========================================
# 6. PCOS rate by important symptoms
# ==========================================

print("\n" + "=" * 70)
print("6. PCOS RATE BY IMPORTANT FEATURES")
print("=" * 70)

important_features = [
    "Weight gain(Y/N)",
    "hair growth(Y/N)",
    "Skin darkening (Y/N)",
    "Hair loss(Y/N)",
    "Pimples(Y/N)",
    "Fast food (Y/N)",
    "Reg.Exercise(Y/N)"
]

for col in important_features:

    if col not in df.columns:
        continue

    print(f"\n--- {col} ---")

    result = df.groupby(col)["PCOS (Y/N)"].agg(
        count="count",
        pcOS_rate="mean"
    )

    result["pcOS_rate"] = result["pcOS_rate"] * 100

    print(result)


# ==========================================
# 7. Final message
# ==========================================

print("\n" + "=" * 70)
print("QUALITY CHECK COMPLETE")
print("=" * 70)

print("\nIMPORTANT:")
print("The original Excel file was NOT modified.")
print("We will decide how to clean suspicious values after reviewing this output.")