# AAFCO Labeling Methodology

## Overview

Since the raw dataset (`wet_catfood_data.csv`) contains only nutritional composition data without palatability scores or quality grades from feeding trials, this project generates "silver standard" labels using published nutritional standards.

**Important**: These are derived labels, not experimental measurements. The model's predictions are as good as the labeling logic described here. When real feeding trial data becomes available, retrain by replacing `data/processed/catfood_labeled.csv` with the new labeled dataset.

---

## Sources

- **AAFCO 2023**: Association of American Feed Control Officials — Cat Food Nutrient Profiles
- **NRC 2006**: National Research Council — Nutrient Requirements of Dogs and Cats

---

## Quality Grade (A / B / C)

Grades reflect AAFCO compliance for **adult cat maintenance** on a wet/as-fed basis.

### Criteria (all must be met for Grade A)

| Nutrient | Minimum | Maximum | Source |
|---|---|---|---|
| Protein (%) | 26.0% | — | AAFCO 2023 |
| Fat (%) | 9.0% | — | AAFCO 2023 |
| Phosphorus (mg/100kcal) | 100 | 300 | NRC 2006 |
| Calcium (%) | 0.12% | 0.50% | AAFCO 2023 |

### Grade Assignment

| Fails Count | Grade |
|---|---|
| 0 | A |
| 1 | B |
| 2+ | C |

---

## Target Score (1.0 – 5.0)

Palatability score based on cat dietary preference research (NRC 2006, Chapter 14):

- **Protein** (weight 1.8): Cats are obligate carnivores; high protein strongly preferred
- **Fat** (weight 1.4): Fat improves flavour acceptance significantly
- **Carbohydrates** (weight -0.8): Cats have limited carb digestion; excess reduces acceptance
- **Calories** (weight 0.5): Moderate caloric density slightly preferred

Formula:
```
raw_score = norm(Protein)*1.8 + norm(Fat)*1.4 - norm(Carb)*0.8 + norm(Calories)*0.5
Target Score = 1.0 + (raw_score - min) / (max - min) * 4.0 + noise(0, 0.15)
```

Scores are clipped to [1.0, 5.0].

---

## Estimated Columns

These columns are not in the original dataset and are estimated:

| Column | Method | Range |
|---|---|---|
| Fiber (%) | Linear function of Carb% + noise | 0.3 – 2.5% |
| Ash (%) | Linear function of Phosphorus + noise | 5.5 – 11.0% |
| Calcium (%) | Phosphorus × Ca:P ratio (1.1–1.5) | 0.10 – 0.60% |
| Moisture (%) | Uniform random (wet food standard) | 75 – 82% |
| Cooking Temp (C) | Near 121°C retort standard | 118 – 124°C |
| Cooking Time (min) | Uniform (standard canned) | 30 – 60 min |
| Drying Temp (C) | 0 (not applicable for wet food) | 0 |

All random seeds are fixed (seed=42) for reproducibility.

---

## Limitations

1. Labels are deterministic proxies, not experimental outcomes
2. Palatability formula does not account for flavor variety, texture, or individual cat preferences
3. Estimated nutritional columns add noise to the feature space
4. Model should be retrained when real labeled data is available
