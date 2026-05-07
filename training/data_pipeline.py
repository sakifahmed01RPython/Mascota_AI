"""
Data pipeline: loads raw wet cat food CSV and generates FEDIAF/AAFCO-based
Target Grade and Target Score labels using only the 5 real measured columns.

No synthetic columns. No random data.
Label methodology documented in docs/AAFCO_labeling.md.
"""
import pandas as pd
import numpy as np
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
RAW_CSV = ROOT / "data" / "raw" / "wet_catfood_data.csv"
OUT_CSV = ROOT / "data" / "processed" / "catfood_labeled.csv"

REAL_COLS = [
    "Protein (%)",
    "Fat (%)",
    "Carb (%)",
    "Phosphorus (mg/100kcal)",
    "Calories (kcal/5.5oz)",
]


def clean_number(text):
    """Convert '38-40%' → 39.0, handle units and NaN."""
    if pd.isna(text):
        return np.nan
    text = str(text).strip()
    text = text.replace("%", "").replace("kcals", "").replace("kcal", "").replace("mg", "").strip()
    m = re.match(r"(\d+\.?\d*)\s*-\s*(\d+\.?\d*)", text)
    if m:
        try:
            return (float(m.group(1)) + float(m.group(2))) / 2.0
        except ValueError:
            pass
    try:
        return float(text)
    except ValueError:
        return np.nan


def label_quality(df: pd.DataFrame) -> pd.Series:
    """
    Composite quality score → Grade A/B/C.
    Uses FEDIAF 2025 / AAFCO 2023 standards for adult cat wet food.
    Only uses the 5 real measured columns — no synthetic data.

    Grading uses percentile-based cutoffs:
      A = top 35%, B = next 45%, C = bottom 20%
    """
    protein = df["Protein (%)"].values
    fat     = df["Fat (%)"].values
    phos    = df["Phosphorus (mg/100kcal)"].values
    carb    = df["Carb (%)"].values
    kcal    = df["Calories (kcal/5.5oz)"].values

    def piecewise(s, lo, ideal_lo, ideal_hi, hi):
        """Trapezoidal membership: 1 in ideal range, 0 outside [lo, hi]."""
        score = np.zeros(len(s))
        score = np.where(s < lo, 0.0, score)
        score = np.where((s >= lo) & (s < ideal_lo), (s - lo) / (ideal_lo - lo + 1e-9), score)
        score = np.where((s >= ideal_lo) & (s <= ideal_hi), 1.0, score)
        score = np.where((s > ideal_hi) & (s <= hi), (hi - s) / (hi - ideal_hi + 1e-9), score)
        score = np.where(s > hi, 0.0, score)
        return score

    # Protein: FEDIAF 2025 min 25% DM, no max — obligate carnivores thrive on high protein
    p_score  = piecewise(protein, 15, 25, 80, 90)

    # Fat: FEDIAF 2025 min 9% DM
    f_score  = piecewise(fat, 5, 9, 60, 65)

    # Phosphorus: FEDIAF safe range 120–400 mg/100kcal; >600 risks kidney issues
    ph_score = piecewise(phos, 80, 120, 400, 650)

    # Carbohydrates: not required by FEDIAF — lower is better for obligate carnivores
    c_score  = np.where(carb <= 15, 1.0,
               np.where(carb <= 30, 1.0 - (carb - 15) / 15.0 * 0.3,
               np.where(carb <= 45, 0.7 - (carb - 30) / 15.0 * 0.5,
               np.where(carb <= 60, 0.2 - (carb - 45) / 15.0 * 0.2, 0.0))))

    # Calories: typical wet food 150–250 kcal/5.5oz
    k_score  = piecewise(kcal, 100, 150, 250, 350)

    # Weighted composite — no calcium (was synthetic), calories added instead
    composite = (p_score * 0.35 + f_score * 0.25 + ph_score * 0.20
                 + c_score * 0.15 + k_score * 0.05)

    q80 = np.percentile(composite, 65)   # top 35% → A
    q20 = np.percentile(composite, 20)   # bottom 20% → C

    grades = pd.Series("B", index=df.index)
    grades[composite >= q80] = "A"
    grades[composite < q20] = "C"
    return grades


def label_nutrition_score(df: pd.DataFrame) -> pd.Series:
    """
    FEDIAF-based Nutrition Score (1.0–5.0).
    Reflects how well a formula matches FEDIAF 2025 ideal ranges for adult cats.
    Based only on real measured columns — NOT from feeding trials.

    Named "Nutrition Score" (not palatability) to reflect what it actually measures.
    """
    p    = df["Protein (%)"]
    f    = df["Fat (%)"]
    c    = df["Carb (%)"]
    kcal = df["Calories (kcal/5.5oz)"]
    phos = df["Phosphorus (mg/100kcal)"]

    def norm(s):
        return (s - s.min()) / (s.max() - s.min() + 1e-9)

    # FEDIAF-aligned weighting:
    # protein and fat are the primary nutritional drivers for cats
    # carbs penalized (obligate carnivore), phosphorus penalized if extreme
    score = (
        norm(p)    * 2.0   # protein: strongest positive for cats
        + norm(f)  * 1.0   # fat: energy and coat health
        - norm(c)  * 1.5   # carbs: strong negative (obligate carnivore)
        + norm(kcal) * 0.3 # calories: mild positive
        - np.abs(norm(phos) - 0.4) * 0.5  # phosphorus: penalize extremes
    )

    # Scale to 1–5
    score = 1.0 + (score - score.min()) / (score.max() - score.min() + 1e-9) * 4.0
    return score.clip(1.0, 5.0).round(2)


def run():
    print("Loading raw data...")
    df = pd.read_csv(RAW_CSV)

    for col in REAL_COLS:
        df[col] = df[col].apply(clean_number)

    # Fill 22 null calories with median (only real imputation needed)
    df["Calories (kcal/5.5oz)"] = df["Calories (kcal/5.5oz)"].fillna(
        df["Calories (kcal/5.5oz)"].median()
    )

    # Drop rows with nulls in any real column
    before = len(df)
    df = df.dropna(subset=REAL_COLS)
    if before - len(df):
        print(f"Dropped {before - len(df)} rows with nulls.")

    print(f"Loaded {len(df)} rows. Generating FEDIAF labels...")
    df["Target Grade"] = label_quality(df)
    df["Target Score"] = label_nutrition_score(df)

    # Save only real columns + labels (no synthetic columns)
    out_cols = REAL_COLS + ["Target Grade", "Target Score"]
    df = df[["Company Flavor/Style"] + out_cols] if "Company Flavor/Style" in df.columns else df[out_cols]

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_CSV, index=False)

    grade_dist  = df["Target Grade"].value_counts(normalize=True).round(3)
    score_stats = df["Target Score"].describe().round(3)
    print(f"\nSaved {len(df)} rows → {OUT_CSV}")
    print(f"Columns: {list(df.columns)}")
    print(f"Grade distribution:\n{grade_dist}")
    print(f"Score stats:\n{score_stats[['mean','std','min','max']]}")


if __name__ == "__main__":
    run()
