import pandas as pd
import numpy as np
from pathlib import Path

from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier


# ============================================================
# PCOS-Twin
# Step 4: Feature & Leakage Analysis
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "cleaned_pcos_data.csv"
)


print("=" * 70)
print("PCOS-Twin - Feature & Leakage Analysis")
print("=" * 70)


# ============================================================
# 1. Load cleaned dataset
# ============================================================

df = pd.read_csv(DATA_FILE)

TARGET = "PCOS (Y/N)"

print("\nDataset loaded.")
print(f"Rows    : {df.shape[0]}")
print(f"Columns : {df.shape[1]}")


# ============================================================
# 2. Separate target
# ============================================================

X = df.drop(columns=[TARGET])
y = df[TARGET]

print("\nTarget distribution:")
print(y.value_counts().sort_index())


# ============================================================
# 3. Identify ultrasound / clinical investigation columns
# ============================================================

ultrasound_columns = [
    "Follicle No. (L)",
    "Follicle No. (R)",
    "Avg. F size (L) (mm)",
    "Avg. F size (R) (mm)",
    "Endometrium (mm)"
]

ultrasound_columns = [
    col for col in ultrasound_columns
    if col in X.columns
]


print("\n" + "=" * 70)
print("ULTRASOUND / CLINICAL INVESTIGATION FEATURES")
print("=" * 70)

for col in ultrasound_columns:
    print(f"- {col}")


# ============================================================
# 4. Features excluded from main model
# ============================================================

# These features are not suitable for the main user-facing
# prediction model because they are identifiers or direct
# clinical investigation results.

excluded_from_main = ultrasound_columns.copy()


print("\n" + "=" * 70)
print("FEATURES EXCLUDED FROM MAIN MODEL")
print("=" * 70)

for col in excluded_from_main:
    print(f"- {col}")


# ============================================================
# 5. Main non-ultrasound dataset
# ============================================================

X_main = X.drop(
    columns=excluded_from_main,
    errors="ignore"
)


print("\nMain model feature count:")
print(X_main.shape[1])


# ============================================================
# 6. Correlation with target
# ============================================================

print("\n" + "=" * 70)
print("NUMERIC FEATURE RELATIONSHIP WITH PCOS")
print("=" * 70)

correlations = []

for col in X_main.columns:

    if pd.api.types.is_numeric_dtype(X_main[col]):

        correlation = X_main[col].corr(y)

        if pd.notna(correlation):

            correlations.append(
                (col, correlation, abs(correlation))
            )

correlations.sort(
    key=lambda x: x[2],
    reverse=True
)

print("\nTop features by absolute correlation:")

for col, corr, abs_corr in correlations[:20]:

    print(
        f"{col:35s} "
        f"correlation = {corr:.4f}"
    )


# ============================================================
# 7. PCOS rate for binary features
# ============================================================

print("\n" + "=" * 70)
print("PCOS RATE FOR BINARY FEATURES")
print("=" * 70)

binary_features = []

for col in X_main.columns:

    unique_values = X_main[col].dropna().unique()

    if len(unique_values) <= 2:

        binary_features.append(col)


for col in binary_features:

    print(f"\n--- {col} ---")

    result = (
        pd.DataFrame({
            "feature": X_main[col],
            "target": y
        })
        .groupby("feature")["target"]
        .agg(["count", "mean"])
    )

    result["PCOS %"] = result["mean"] * 100

    print(
        result[["count", "PCOS %"]]
        .round(2)
        .to_string()
    )


# ============================================================
# 8. Prepare data for ML comparison
# ============================================================

numeric_features = X_main.select_dtypes(
    include=["number"]
).columns.tolist()

categorical_features = X_main.select_dtypes(
    exclude=["number"]
).columns.tolist()


print("\n" + "=" * 70)
print("FEATURE TYPES")
print("=" * 70)

print(f"Numeric features    : {len(numeric_features)}")
print(f"Categorical features: {len(categorical_features)}")


# ============================================================
# 9. Preprocessing
# ============================================================

numeric_pipeline = Pipeline([
    (
        "imputer",
        SimpleImputer(strategy="median")
    ),
    (
        "scaler",
        StandardScaler()
    )
])


categorical_pipeline = Pipeline([
    (
        "imputer",
        SimpleImputer(strategy="most_frequent")
    )
])


transformers = [
    (
        "numeric",
        numeric_pipeline,
        numeric_features
    )
]


if len(categorical_features) > 0:

    from sklearn.preprocessing import OneHotEncoder

    categorical_pipeline = Pipeline([
        (
            "imputer",
            SimpleImputer(strategy="most_frequent")
        ),
        (
            "onehot",
            OneHotEncoder(
                handle_unknown="ignore"
            )
        )
    ])

    transformers.append(
        (
            "categorical",
            categorical_pipeline,
            categorical_features
        )
    )


preprocessor = ColumnTransformer(
    transformers=transformers
)


# ============================================================
# 10. Models
# ============================================================

models = {

    "Logistic Regression":
        LogisticRegression(
            max_iter=2000,
            class_weight="balanced"
        ),

    "Random Forest":
        RandomForestClassifier(
            n_estimators=300,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1
        ),

    "Gradient Boosting":
        GradientBoostingClassifier(
            n_estimators=150,
            learning_rate=0.05,
            max_depth=3,
            random_state=42
        )
}


# ============================================================
# 11. Five-fold cross-validation
# ============================================================

print("\n" + "=" * 70)
print("5-FOLD CROSS-VALIDATION")
print("MAIN MODEL: WITHOUT ULTRASOUND")
print("=" * 70)


cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)


scoring = {
    "accuracy": "accuracy",
    "balanced_accuracy": "balanced_accuracy",
    "precision": "precision",
    "recall": "recall",
    "f1": "f1",
    "roc_auc": "roc_auc"
}


results = []


for name, model in models.items():

    print(f"\nRunning: {name}")

    pipeline = Pipeline([
        (
            "preprocessing",
            preprocessor
        ),
        (
            "model",
            model
        )
    ])

    scores = cross_validate(
        pipeline,
        X_main,
        y,
        cv=cv,
        scoring=scoring,
        n_jobs=1
    )

    row = {
        "Model": name,
        "Accuracy": scores["test_accuracy"].mean(),
        "Balanced Accuracy":
            scores["test_balanced_accuracy"].mean(),
        "Precision":
            scores["test_precision"].mean(),
        "Recall":
            scores["test_recall"].mean(),
        "F1":
            scores["test_f1"].mean(),
        "ROC-AUC":
            scores["test_roc_auc"].mean()
    }

    results.append(row)


# ============================================================
# 12. Display results
# ============================================================

results_df = pd.DataFrame(results)

print("\n" + "=" * 70)
print("MODEL RESULTS")
print("=" * 70)

print(
    results_df
    .round(4)
    .to_string(index=False)
)


# ============================================================
# 13. Save analysis report
# ============================================================

REPORT_DIR = BASE_DIR / "ml" / "model"

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

REPORT_FILE = (
    REPORT_DIR
    / "new_dataset_analysis.csv"
)

results_df.to_csv(
    REPORT_FILE,
    index=False
)


print("\n" + "=" * 70)
print("ANALYSIS COMPLETE")
print("=" * 70)

print("\nReport saved to:")
print(REPORT_FILE)

print("\nIMPORTANT:")
print("The original Excel dataset was not modified.")
print("Ultrasound features were excluded from the MAIN model.")
print("No final model has been trained or saved yet.")