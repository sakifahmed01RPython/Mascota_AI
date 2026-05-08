# 🐱 User Guide: Pet Food AI Formulator for Sakif

## What is this?

An AI-powered tool that helps you create optimal cat food formulas in 3 key aspects:
- ✅ **Nutritional Quality** (follows FEDIAF/AAFCO standards)
- ✅ **Palatability** (how tasty the food is for cats)
- ✅ **Production Cost** (budget in $/ton)

---

## How to Run the Program

### Step 1: Set Up the Environment

```bash
# Navigate to the project folder
cd /Users/ruloqs/Projects/Mascota_AI

# Activate the virtual environment (IMPORTANT: always do this)
source .venv/bin/activate
```

**What do you see when it works?** The terminal should show `(.venv)` at the beginning of the line.

---

### Step 2: Train the AI Models (run ONCE only)

```bash
python train.py
```

**What does it do?**
1. Processes real data from 1,067 commercial cat food products
2. Trains 2 AI models:
   - **Quality Classifier** (predicts if it's grade A, B, or C)
   - **Nutrition Score Predictor** (predicts quality 1–5)
3. Saves the models in the `models/` folder

**Time:** ~6 seconds

**What you'll see:**
```
============================================================
  Pet Food AI Formulator — Training Pipeline
============================================================

[1/3] Running data pipeline...
[2/3] Training quality grade classifier...
[3/3] Training palatability regressor...
```

---

### Step 3: Open the Interactive Application

```bash
python -m src.app
```

**What happens?** A window opens on your Mac with two modes:

#### **Mode 1: Inverse Design (most useful)**
1. Set your target **nutrition score** (1–5)
2. Set your **maximum budget** ($/ton)
3. The genetic algorithm tests 100 different combinations
4. Returns the **best formula**: % protein, % fat, % carbohydrates

**Example:**
- Target: Score 5 (maximum quality)
- Budget: $800/ton
- Result: 40% protein, 12% fat, 8% carbohydrates

#### **Mode 2: Manual Prediction**
1. Enter a specific formula (% protein, fat, etc.)
2. Get instantly:
   - Quality grade (A/B/C)
   - Nutrition score (1–5)
   - Estimated cost ($/ton)

---

## Complete Flow: Start to Finish

```bash
# 1. Open Terminal on macOS
# 2. Copy and paste this:

cd /Users/ruloqs/Projects/Mascota_AI && \
source .venv/bin/activate && \
python train.py

# 3. Wait for it to finish (you'll see "Training Complete!")
# 4. Then run:

python -m src.app

# 5. The GUI opens!
```

---

## Key Parameters You'll See

| Parameter | Unit | Ideal Range | What It Is |
|-----------|------|-------------|-----------|
| **Crude Protein** | % DM | 35–80% | Meat/nutrients for the cat (mandatory) |
| **Crude Fat** | % DM | 15–60% | Energy and coat health |
| **Carbohydrates** | % DM | <20% | Keep low (cats don't digest well) |
| **Phosphorus** | mg/100 kcal | 120–400 | Kidney health (>600 is risky) |
| **Calories** | kcal/5.5oz | 150–250 | Energy per typical serving |

---

## Quality Grades

- **Grade A** (Top 35%): Premium, maximum nutritional quality
- **Grade B** (45%): Good, meets FEDIAF/AAFCO standards
- **Grade C** (Bottom 20%): Basic, minimum allowed

---

## Troubleshooting

### Error: `ModuleNotFoundError: No module named 'src'`
→ Make sure you're in `/Users/ruloqs/Projects/Mascota_AI` and have activated `.venv`

### Error: `pip: command not found`
→ Use: `python -m pip install -r requirements.txt`

### App won't open
→ Make sure you have Python 3.8+ and macOS 10.14+

---

## Important Files

```
Mascota_AI/
├── train.py                    ← Run this first
├── src/app.py                  ← Run this second
├── models/                     ← Where trained models are saved
├── data/processed/             ← Processed data
└── docs/                       ← Detailed documentation
```

---

## Quick Summary

```bash
# Activate environment
source .venv/bin/activate

# Train (ONE time only)
python train.py

# Open app
python -m src.app
```

**That's it!** 🎉

---

## For More Details

- See `FEDIAF_2025_guidelines.md` for the rating methodology
- See `ROADMAP_TO_REAL_ML.md` for improving accuracy with real feeding trial data

---

*Created for Sakif | Pet Food AI Formulator*
