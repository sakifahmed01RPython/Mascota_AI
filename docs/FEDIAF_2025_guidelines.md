# FEDIAF Nutritional Guidelines 2025 — Cats

Source: https://europeanpetfood.org/wp-content/uploads/2025/09/FEDIAF-Nutritional-Guidelines_2025-ONLINE.pdf

## Key Values Used in This Project (Adult Cat, per 100g DM)

| Nutrient          | Min (100 kcal MER) | Min (75 kcal MER) | Max           |
|-------------------|--------------------|-------------------|---------------|
| Crude Protein (g) | 25.00              | 33.30             | No max        |
| Crude Fat (g)     | 9.00               | 9.00              | No max        |
| Calcium (g)       | 0.40               | 0.53              | Ca:P ≤ 2:1   |
| Phosphorus (g)    | 0.26               | 0.35              | Pi ≤1.5 g/1000kcal (kidney risk) |
| Taurine wet (g)   | 0.20               | 0.27              | —             |
| Taurine dry (g)   | 0.10               | 0.13              | —             |
| Carbohydrates     | Not specified      | Not specified     | Not specified |

Ca:P ratio: minimum 1:1, maximum 2:1 (adult nutritional limit).

## Per 1000 kcal ME

| Nutrient       | Adult Min (100 kcal MER) | Adult Min (75 kcal MER) |
|----------------|--------------------------|-------------------------|
| Protein (g)    | 62.50                    | 83.30                   |
| Fat (g)        | 22.50                    | 22.50                   |
| Calcium (g)    | 1.00                     | 1.33                    |
| Phosphorus (g) | 0.64                     | 0.85                    |

## Conversion Factors

- Units/100g DM × 2.5 = units/1000 kcal
- Units/100g DM × 0.598 = units/MJ
- Assumed energy density: 16.7 kJ (4.0 kcal) ME/g DM

## Key Cat-Specific Notes

- **Obligate carnivore**: No minimum or maximum for carbohydrates. Cats have limited ability to regulate carbohydrate metabolism.
- **Taurine**: Wet/heat-processed food needs ~2–2.5x more taurine than dry. Minimum 0.2% DM for wet food.
- **Phosphorus safety**: Highly bioavailable inorganic phosphorus ≥1.5 g/1000 kcal ME can affect kidney function markers. 1 g Pi/1000 kcal shown safe long-term.
- **Protein digestibility**: If digestibility cannot be guaranteed ≥80%, increase essential amino acid levels by minimum 10%.
- **MER**: 100 kcal ME/kg BW^0.67 (typical household adult); 75 kcal/kg^0.67 (lower-activity adult).

## FEDIAF vs AAFCO Comparison

| Nutrient        | AAFCO 2023 Adult Min | FEDIAF 2025 Adult Min (100 kcal) |
|-----------------|----------------------|----------------------------------|
| Protein (% DM)  | 26.0%                | 25.0%                            |
| Fat (% DM)      | 9.0%                 | 9.0%                             |
| Phosphorus (%)  | 0.5%                 | 0.26%                            |
| Calcium (%)     | 0.6%                 | 0.40%                            |

FEDIAF and AAFCO are broadly aligned. FEDIAF 2025 phosphorus minimum is lower (0.26% vs 0.5% AAFCO).

## Scoring Implications for This Project

The `data_pipeline.py` piecewise quality scoring uses these FEDIAF/AAFCO values as ideal ranges:

- **Protein ideal**: 25–80% DM (FEDIAF min 25%, no max — cats thrive on high protein)
- **Fat ideal**: 9–60% DM (FEDIAF min 9%, no max)
- **Phosphorus ideal**: 120–400 mg/100kcal (safe range; avoids Pi kidney risk above 1.5g/1000kcal)
- **Calcium ideal**: 0.15–0.45% (FEDIAF: 0.40g/100g DM; Ca:P ratio 1:1 to 2:1)
- **Carbohydrates**: No FEDIAF standard. Cats digest poorly — lower is better. Penalty above 20% DM.
