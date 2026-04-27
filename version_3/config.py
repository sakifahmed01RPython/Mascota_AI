# config.py

COLORS = {
    'bg': '#f0f0f0',
    'header': '#2c3e50',
    'header_fg': '#ecf0f1',
    'accent': '#3498db',
    'success': '#27ae60',
    'warning': '#f39c12',
    'danger': '#e74c3c',
    'panel': '#ecf0f1',
    'text_dark': '#2c3e50',
    'text_light': '#7f8c8d'
}

FONTS = {
    'h1': ('Arial', 24, 'bold'),
    'h2': ('Arial', 14, 'bold'),
    'body': ('Arial', 11),
    'small': ('Arial', 9),
    'btn': ('Arial', 10, 'bold')
}

# --- INPUT FIELDS (Updated for Wet Cat Food, Flavor Removed) ---
INPUT_FIELDS = [
    # ("Company Flavor/Style", "flavor_style", 0, 100, "Chicken Adult"), <-- REMOVED
    ("Protein (%)", "crude_protein", 15, 50, 25),
    ("Fat (%)", "crude_fat", 5, 30, 12),
    ("Carb (%)", "crude_carb", 10, 70, 40),
    ("Phosphorus (mg/100kcal)", "phosphorus_ratio", 100, 400, 250),
    ("Calories (kcal/5.5oz)", "calories_serving", 300, 600, 400)
]

SAMPLE_VALUES = ["25", "12", "40", "250", "400"]

# --- MAPPING CONFIGURATION ---
# Updated to remove Flavor
FEATURE_MAP = {
    # 'flavor_style': 'Company Flavor/Style', <-- REMOVED
    'crude_protein': 'Protein (%)',
    'crude_fat': 'Fat (%)',
    'crude_carb': 'Carb (%)',
    'phosphorus_ratio': 'Phosphorus (mg/100kcal)',
    'calories_serving': 'Calories (kcal/5.5oz)'
}