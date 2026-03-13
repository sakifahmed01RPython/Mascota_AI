# config.py

# --- Color Scheme ---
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

# --- CRITICAL: The Translation Map ---
# Maps the UI Variable Name (Key) to the CSV/Model Column Name (Value)
FEATURE_MAP = {
    'crude_protein': 'Crude Protein (%)',
    'crude_oils_and_fats': 'Crude Oils and Fats (%)',
    'crude_fibre': 'Crude Fibre (%)',
    'crude_ash': 'Crude Ash (%)',
    'calcium': 'Calcium (%)',
    'phosphorus': 'Phosphorus (%)',
    'energy': 'Energy (kcal/kg)',
    'moisture': 'Moisture (%)',
    'cooking_temp': 'Cooking Temp (C)',
    'cooking_time': 'Cooking Time (min)',
    'drying_temp': 'Drying Temp (C)'
}

# Input Fields (Using the UI Variable Names as keys)
INPUT_FIELDS = [
    ("Crude Protein (%)", "crude_protein", 15, 45, 25),
    ("Crude Oils & Fats (%)", "crude_oils_and_fats", 5, 25, 12),
    ("Crude Fibre (%)", "crude_fibre", 2, 10, 4),
    ("Crude Ash (%)", "crude_ash", 2, 12, 7),
    ("Calcium (%)", "calcium", 0.5, 2.5, 1.0),
    ("Phosphorus (%)", "phosphorus", 0.5, 2.0, 0.8),
    ("Energy (kcal/kg)", "energy", 3000, 4500, 3600),
    ("Moisture (%)", "moisture", 8, 12, 10),
    ("Cooking Temp (°C)", "cooking_temp", 80, 120, 100),
    ("Cooking Time (min)", "cooking_time", 10, 30, 20),
    ("Drying Temp (°C)", "drying_temp", 60, 90, 75)
]

SAMPLE_VALUES = ['35', '16', '3', '7', '1', '0.8', '3600', '10', '100', '20', '75']
