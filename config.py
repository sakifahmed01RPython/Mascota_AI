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

# --- UPDATED: Full List of Parameters matching your CSV ---
INPUT_FIELDS = [
    ("Crude Protein (%)", "crude_protein", 15, 45, 25),
    ("Crude Oils & Fats (%)", "crude_oils_and_fats", 5, 25, 12),
    ("Crude Fibre (%)", "crude_fibre", 2, 10, 4),
    ("Crude Ash (%)", "crude_ash", 2, 12, 7),          # NEW
    ("Calcium (%)", "calcium", 0.5, 2.5, 1.0),         # NEW
    ("Phosphorus (%)", "phosphorus", 0.5, 2.0, 0.8),   # NEW
    ("Energy (kcal/kg)", "energy", 3000, 4500, 3600), # NEW
    ("Moisture (%)", "moisture", 8, 12, 10),
    ("Cooking Temp (°C)", "cooking_temp", 80, 120, 100),
    ("Cooking Time (min)", "cooking_time", 10, 30, 20),
    ("Drying Temp (°C)", "drying_temp", 60, 90, 75)
]

SAMPLE_VALUES = ['35', '16', '3', '7', '1', '0.8', '3600', '10', '100', '20', '75']
