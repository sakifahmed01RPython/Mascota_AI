# cost_config.py
# This file defines the cost to increase 1 unit of each nutritional component.
# These are hypothetical values in $ per ton per 1% inclusion.
# You can adjust these prices based on your real market data.

COST_PER_UNIT = {
    'crude_protein': 5.50,      # Cost to add 1% Protein
    'crude_oils_and_fats': 6.00, # Cost to add 1% Fat
    'crude_fibre': 1.50,        # Cost to add 1% Fiber
    'crude_ash': 0.50,          # Cost to add 1% Ash
    'calcium': 2.00,            # Cost to add 1% Calcium
    'phosphorus': 2.50,         # Cost to add 1% Phosphorus
    'energy': 0.10,             # Cost to add 1 kcal (negligible usually, but here for structure)
    'moisture': 0.10,           # Cost of moisture (drying cost)
    'cooking_temp': 0.00,       # Process variables don't have raw material cost
    'cooking_time': 0.00,
    'drying_temp': 0.00
}

# MAXIMUM ALLOWED SUM OF MAJOR COMPONENTS
# Protein + Fat + Fiber + Ash + Moisture must be <= this value.
# (The rest is assumed to be Carbohydrates/NFE)
MAX_MACRO_SUM = 95.0 