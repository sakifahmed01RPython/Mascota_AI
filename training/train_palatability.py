"""
Trains Nutrition Score regressor (1.0–5.0) using only the 5 real measured columns.
No synthetic features. Saves best model to models/palatability_model.pkl.

Note: "Target Score" reflects FEDIAF nutritional compliance, not feeding-trial palatability.
"""
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, KFold, cross_val_score
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

try:
    from xgboost import XGBRegressor
    HAS_XGB = True
except ImportError:
    HAS_XGB = False

ROOT = Path(__file__).parent.parent
PROCESSED_CSV = ROOT / "data" / "processed" / "catfood_labeled.csv"
MODEL_OUT = ROOT / "models" / "palatability_model.pkl"

FEATURE_COLS = [
    "Protein (%)",
    "Fat (%)",
    "Carb (%)",
    "Phosphorus (mg/100kcal)",
    "Calories (kcal/5.5oz)",
]
TARGET_COL = "Target Score"


def run():
    print("Loading processed data...")
    df = pd.read_csv(PROCESSED_CSV)
    df = df.dropna(subset=FEATURE_COLS + [TARGET_COL])

    X = df[FEATURE_COLS].values
    y = df[TARGET_COL].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s  = scaler.transform(X_test)

    cv = KFold(n_splits=5, shuffle=True, random_state=42)

    candidates = {
        "RandomForest":     RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1),
        "GradientBoosting": GradientBoostingRegressor(n_estimators=200, random_state=42),
    }
    if HAS_XGB:
        candidates["XGBoost"] = XGBRegressor(n_estimators=200, random_state=42, verbosity=0)

    print("\nCross-validation (5-fold, neg RMSE):")
    best_name, best_rmse, best_model = None, float("inf"), None
    for name, reg in candidates.items():
        scores = cross_val_score(reg, X_train_s, y_train, cv=cv,
                                 scoring="neg_root_mean_squared_error", n_jobs=-1)
        mean_rmse = -scores.mean()
        print(f"  {name}: RMSE={mean_rmse:.4f} ± {scores.std():.4f}")
        if mean_rmse < best_rmse:
            best_rmse, best_name, best_model = mean_rmse, name, reg

    print(f"\nBest model: {best_name} (CV RMSE={best_rmse:.4f})")
    best_model.fit(X_train_s, y_train)
    y_pred = best_model.predict(X_test_s).clip(1.0, 5.0)

    test_rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))
    test_mae  = float(mean_absolute_error(y_test, y_pred))
    test_r2   = float(r2_score(y_test, y_pred))

    print(f"\nTest set results:")
    print(f"  RMSE: {test_rmse:.4f}")
    print(f"  MAE:  {test_mae:.4f}")
    print(f"  R²:   {test_r2:.4f}")

    feature_defaults = {col: float(df[col].median()) for col in FEATURE_COLS}

    MODEL_OUT.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({
        "model":            best_model,
        "scaler":           scaler,
        "feature_names":    FEATURE_COLS,
        "feature_defaults": feature_defaults,
        "metrics":          {"rmse": round(test_rmse, 4), "mae": round(test_mae, 4), "r2": round(test_r2, 4)},
        "n_train":          len(X_train),
        "model_name":       best_name,
    }, MODEL_OUT)
    print(f"\nSaved to {MODEL_OUT}")
    return test_rmse, test_r2


if __name__ == "__main__":
    run()
