import os
import json
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

DATA_PATH = os.path.join(
    BASE_DIR,
    "data",
    "processed",
    "cleaned_pcos_data.csv"
)

MODEL_DIR = os.path.join(
    BASE_DIR,
    "ml",
    "model"
)

MODEL_PATH = os.path.join(
    MODEL_DIR,
    "pcos_random_forest.pkl"
)

METRICS_PATH = os.path.join(
    MODEL_DIR,
    "final_model_metrics.json"
)


# ============================================================
# LOAD DATA
# ============================================================

print("=" * 60)
print("PCOS-Twin - FINAL RANDOM FOREST MODEL")
print("=" * 60)

print("\nLoading cleaned dataset...")

df = pd.read_csv(DATA_PATH)

print(f"Dataset shape: {df.shape}")


# ============================================================
# TARGET
# ============================================================

TARGET = "PCOS (Y/N)"

if TARGET not in df.columns:
    raise ValueError(
        f"Target column '{TARGET}' was not found."
    )

y = df[TARGET].astype(int)

X = df.drop(columns=[TARGET])


# ============================================================
# REMOVE ULTRASOUND FEATURES
# ============================================================

ultrasound_features = [
    "Follicle No. (L)",
    "Follicle No. (R)",
    "Avg. F size (L) (mm)",
    "Avg. F size (R) (mm)",
    "Endometrium (mm)"
]

existing_ultrasound = [
    col for col in ultrasound_features
    if col in X.columns
]

if existing_ultrasound:

    X = X.drop(
        columns=existing_ultrasound
    )

print("\nUltrasound features excluded from main model:")

for feature in existing_ultrasound:
    print(f"  - {feature}")


# ============================================================
# CHECK DATA
# ============================================================

if X.isnull().sum().sum() > 0:
    raise ValueError(
        "Missing values still exist in the dataset."
    )

if y.isnull().sum() > 0:
    raise ValueError(
        "Missing target values found."
    )

print(f"\nFinal feature count: {X.shape[1]}")
print(f"Total patients: {len(X)}")

print("\nTarget distribution:")
print(y.value_counts().sort_index())

print("\nTarget percentages:")
print(
    (
        y.value_counts(
            normalize=True
        ).sort_index() * 100
    ).round(2)
)


# ============================================================
# TRAIN / TEST SPLIT
# ============================================================

print("\n" + "=" * 60)
print("CREATING UNSEEN TEST SET")
print("=" * 60)

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print(f"\nTraining patients: {len(X_train)}")
print(f"Testing patients:  {len(X_test)}")


# ============================================================
# TRAIN RANDOM FOREST
# ============================================================

print("\n" + "=" * 60)
print("TRAINING RANDOM FOREST")
print("=" * 60)

rf = RandomForestClassifier(
    n_estimators=300,
    max_depth=None,
    min_samples_split=2,
    min_samples_leaf=1,
    class_weight="balanced",
    random_state=42,
    n_jobs=1
)

print("\nTraining model...")

rf.fit(
    X_train,
    y_train
)

print("Training complete.")


# ============================================================
# TEST ON UNSEEN DATA
# ============================================================

print("\n" + "=" * 60)
print("FINAL TEST RESULTS")
print("=" * 60)

y_pred = rf.predict(X_test)

y_prob = rf.predict_proba(
    X_test
)[:, 1]


accuracy = accuracy_score(
    y_test,
    y_pred
)

balanced_accuracy = balanced_accuracy_score(
    y_test,
    y_pred
)

precision = precision_score(
    y_test,
    y_pred,
    zero_division=0
)

recall = recall_score(
    y_test,
    y_pred,
    zero_division=0
)

f1 = f1_score(
    y_test,
    y_pred,
    zero_division=0
)

roc_auc = roc_auc_score(
    y_test,
    y_prob
)

cm = confusion_matrix(
    y_test,
    y_pred
)


print(
    f"\nAccuracy:           "
    f"{accuracy:.4f} ({accuracy * 100:.2f}%)"
)

print(
    f"Balanced Accuracy:  "
    f"{balanced_accuracy:.4f} "
    f"({balanced_accuracy * 100:.2f}%)"
)

print(
    f"Precision:          "
    f"{precision:.4f} ({precision * 100:.2f}%)"
)

print(
    f"Recall:             "
    f"{recall:.4f} ({recall * 100:.2f}%)"
)

print(
    f"F1 Score:           "
    f"{f1:.4f} ({f1 * 100:.2f}%)"
)

print(
    f"ROC-AUC:            "
    f"{roc_auc:.4f} ({roc_auc * 100:.2f}%)"
)

print("\nConfusion Matrix:")
print(cm)

print("\nClassification Report:")

print(
    classification_report(
        y_test,
        y_pred,
        target_names=[
            "No PCOS",
            "PCOS"
        ],
        zero_division=0
    )
)


# ============================================================
# FEATURE IMPORTANCE
# ============================================================

feature_importance = pd.DataFrame({
    "Feature": X.columns,
    "Importance": rf.feature_importances_
})

feature_importance = feature_importance.sort_values(
    by="Importance",
    ascending=False
)

print("\nTop 15 important features:")

print(
    feature_importance.head(15).to_string(
        index=False
    )
)


# ============================================================
# TRAIN FINAL MODEL ON ALL 541 PATIENTS
# ============================================================

print("\n" + "=" * 60)
print("TRAINING FINAL DEPLOYMENT MODEL ON ALL 541 PATIENTS")
print("=" * 60)

final_model = RandomForestClassifier(
    n_estimators=300,
    max_depth=None,
    min_samples_split=2,
    min_samples_leaf=1,
    class_weight="balanced",
    random_state=42,
    n_jobs=1
)

final_model.fit(
    X,
    y
)

print(
    "Final model trained using ALL available patients."
)


# ============================================================
# SAVE MODEL
# ============================================================

os.makedirs(
    MODEL_DIR,
    exist_ok=True
)

joblib.dump(
    final_model,
    MODEL_PATH
)

print("\nModel saved to:")
print(MODEL_PATH)


# ============================================================
# SAVE METADATA
# ============================================================

metadata = {
    "model": "Random Forest",
    "target": TARGET,
    "total_patients": int(len(X)),
    "training_patients_for_evaluation": int(
        len(X_train)
    ),
    "testing_patients_for_evaluation": int(
        len(X_test)
    ),
    "features": list(X.columns),
    "feature_count": int(X.shape[1]),
    "ultrasound_excluded": existing_ultrasound,
    "n_estimators": 300,
    "class_weight": "balanced",
    "random_state": 42,
    "test_size": 0.20,
    "test_metrics": {
        "accuracy": float(accuracy),
        "balanced_accuracy": float(
            balanced_accuracy
        ),
        "precision": float(precision),
        "recall": float(recall),
        "f1_score": float(f1),
        "roc_auc": float(roc_auc)
    },
    "confusion_matrix": cm.tolist(),
    "top_features": feature_importance.head(
        15
    ).to_dict(
        orient="records"
    )
}

with open(
    METRICS_PATH,
    "w"
) as f:

    json.dump(
        metadata,
        f,
        indent=4
    )

print("\nMetrics saved to:")
print(METRICS_PATH)


# ============================================================
# DONE
# ============================================================

print("\n" + "=" * 60)
print("STEP 5 COMPLETE")
print("=" * 60)

print("\nWe now have:")
print("1. An honest evaluation on unseen test data.")
print("2. A final model trained on ALL 541 patients.")
print("3. The saved model ready for the Flask application.")