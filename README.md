# Pet Food AI Formulator

An AI-powered tool that generates optimal wet cat food formulas by balancing nutritional quality, palatability, and production cost. Built for pet food manufacturers seeking data-driven formulation decisions.

## Value Proposition

Pet food companies spend weeks iterating on formulas through trial-and-error. This tool replaces that process with two ML models trained on 1,067 commercial wet cat food products:

- **Quality Classifier** (XGBoost, F1=0.9647): Predicts FEDIAF/AAFCO-based quality grade (A/B/C) from macronutrient composition.
- **Nutrition Score Regressor** (Gradient Boosting, RMSE=0.036, R²=0.997): Predicts a FEDIAF-aligned nutrition score (1–5) based on published feline dietary standards.
- **Genetic Optimizer** (PyGAD, 100 generations): Finds the formula that maximizes the nutrition score while staying within a production cost budget.

## Honest Assessment of the Current Model

The current models are trained entirely on **real nutritional data** from 1,067 commercial wet cat food products (protein, fat, carbohydrates, phosphorus, calories). No synthetic columns are used.

However, the target labels (`Target Grade`, `Target Score`) are derived from **FEDIAF 2025 and AAFCO 2023 nutritional guidelines** — not from actual feeding trials with cats. This means:

- The model correctly identifies whether a formula meets published feline nutritional standards.
- The model **does not** predict whether cats will actually prefer one formula over another.
- Current confidence for nutritional compliance scoring: **~85%**.
- Confidence for real palatability prediction: **not yet achievable** without feeding trial data.

See `docs/ROADMAP_TO_REAL_ML.md` for the plan to reach 95% real-world confidence.

## Two Modes of Operation

### Inverse Design (Primary)

Set a target nutrition score (1–5) and maximum production budget ($/ton). The genetic algorithm runs 100 generations and returns the optimal protein/fat/carb mix that hits your target within cost constraints.

### Manual Prediction

Enter specific formula parameters and instantly see the predicted quality grade, nutrition score, estimated production cost, and FEDIAF-based breakdown per nutrient.

## Quality Labeling Methodology

Quality grades use a composite scoring system aligned with **FEDIAF 2025** and **AAFCO 2023** for adult cat maintenance:

| Nutrient | Ideal Range | Weight | Source |
|---|---|---|---|
| Protein | 25–80% DM | 0.35 | FEDIAF 2025 min 25%, obligate carnivore — higher is better |
| Fat | 9–60% DM | 0.25 | FEDIAF 2025 min 9% |
| Phosphorus | 120–400 mg/100kcal | 0.20 | Safe range; >600 mg risks kidney issues |
| Carbohydrates | <15% ideal | 0.15 | Not required by FEDIAF; cats digest poorly |
| Calories | 150–250 kcal/5.5oz | 0.05 | Typical wet food energy density |

Grades assigned by percentile: top 35% = A, next 45% = B, bottom 20% = C.

## Quick Start

```bash
git clone https://github.com/rulop2e/Mascota_AI.git
cd Mascota_AI
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python train.py
python -m src.app
```

> **Note:** Always activate `.venv` before running. The genetic optimizer (`pygad`) and ML libraries are installed inside it.

Training takes approximately 6 seconds and produces two model files in `models/`.

## Project Structure

```
Mascota_AI/
├── src/
│   ├── app.py                 # Main application (tkinter UI, macOS-style)
│   ├── ai_models.py           # Model loading and prediction handler
│   ├── genetic_optimizer.py   # PyGAD-based formula optimizer
│   ├── config.py              # Input fields, FEDIAF-aligned ranges
│   ├── cost_config.py         # Production cost coefficients ($/ton)
│   ├── logic_utils.py         # Input validation
│   └── _paths.py              # Path resolution
├── training/
│   ├── data_pipeline.py       # Data cleaning + FEDIAF/AAFCO label generation
│   ├── train_quality.py       # Quality classifier (RF vs XGBoost vs LR)
│   └── train_palatability.py  # Nutrition score regressor (RF vs GBR vs XGBoost)
├── data/
│   ├── raw/                   # Source dataset: 1,067 real commercial products
│   └── processed/             # Labeled dataset (5 real features + 2 labels)
├── models/                    # Trained model artifacts (.pkl)
├── docs/
│   ├── AAFCO_labeling.md      # Label methodology
│   ├── FEDIAF_2025_guidelines.md  # Full FEDIAF 2025 nutrient tables
│   └── ROADMAP_TO_REAL_ML.md  # Plan to reach 95% real-world confidence
├── train.py                   # Single entry point: pipeline + training
└── requirements.txt
```

## Model Performance

| Model | Task | Metric | Value |
|---|---|---|---|
| XGBoost | Quality Grade (A/B/C) | F1 macro | 0.9647 |
| Gradient Boosting | Nutrition Score (1–5) | RMSE | 0.036 |
| Gradient Boosting | Nutrition Score (1–5) | R² | 0.997 |

> High R² reflects that the score is a deterministic function of the input features (FEDIAF rules). Real palatability prediction requires feeding trial data — see roadmap.

## Requirements

- Python 3.9+
- scikit-learn, pandas, numpy, joblib, xgboost
- pygad (genetic optimization)
- tkinter (standard Python — on macOS: `brew install python-tk@<version>`)

## License

MIT
