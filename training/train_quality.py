"""
Trains Quality Grade classifier (A/B/C) using only the 5 real measured columns.
No synthetic features. Saves best model to models/quality_model.pkl.
"""
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import f1_score, accuracy_score, confusion_matrix

try:
    from xgboost import XGBClassifier
    HAS_XGB = True
except ImportError:
    HAS_XGB = False

ROOT = Path(__file__).parent.parent
PROCESSED_CSV = ROOT / "data" / "processed" / "catfood_labeled.csv"
MODEL_OUT = ROOT / "models" / "quality_model.pkl"

FEATURE_COLS = [
    "Protein (%)",
    "Fat (%)",
    "Carb (%)",
    "Phosphorus (mg/100kcal)",
    "Calories (kcal/5.5oz)",
]
TARGET_COL = "Target Grade"


def run():
    print("Loading processed data...")
    df = pd.read_csv(PROCESSED_CSV)
    df = df.dropna(subset=FEATURE_COLS + [TARGET_COL])

    X = df[FEATURE_COLS].values
    le = LabelEncoder()
    y = le.fit_transform(df[TARGET_COL])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s  = scaler.transform(X_test)

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    candidates = {
        "RandomForest":      RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
        "LogisticRegression": LogisticRegression(max_iter=500, random_state=42),
    }
    if HAS_XGB:
        candidates["XGBoost"] = XGBClassifier(
            n_estimators=200, random_state=42,
            use_label_encoder=False, eval_metric="mlogloss", verbosity=0
        )

    print("\nCross-validation (5-fold, F1 macro):")
    best_name, best_score, best_model = None, -1, None
    for name, clf in candidates.items():
        scores = cross_val_score(clf, X_train_s, y_train, cv=cv, scoring="f1_macro", n_jobs=-1)
        mean_f1 = scores.mean()
        print(f"  {name}: {mean_f1:.4f} ± {scores.std():.4f}")
        if mean_f1 > best_score:
            best_score, best_name, best_model = mean_f1, name, clf

    print(f"\nBest model: {best_name} (CV F1={best_score:.4f})")
    best_model.fit(X_train_s, y_train)
    y_pred = best_model.predict(X_test_s)

    test_f1  = f1_score(y_test, y_pred, average="macro")
    test_acc = accuracy_score(y_test, y_pred)
    cm       = confusion_matrix(y_test, y_pred)

    print(f"\nTest set results:")
    print(f"  F1 (macro): {test_f1:.4f}")
    print(f"  Accuracy:   {test_acc:.4f}")
    print(f"  Confusion matrix:\n{cm}")
    print(f"  Classes: {le.classes_}")

    feature_defaults = {col: float(df[col].median()) for col in FEATURE_COLS}

    MODEL_OUT.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({
        "model":            best_model,
        "scaler":           scaler,
        "label_encoder":    le,
        "feature_names":    FEATURE_COLS,
        "feature_defaults": feature_defaults,
        "metrics":          {"f1_macro": round(test_f1, 4), "accuracy": round(test_acc, 4)},
        "n_train":          len(X_train),
        "model_name":       best_name,
    }, MODEL_OUT)
    print(f"\nSaved to {MODEL_OUT}")
    return test_f1


if __name__ == "__main__":
    run()
