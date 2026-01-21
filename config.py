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

# --- Fonts ---
FONTS = {
    'h1': ('Arial', 24, 'bold'),
    'h2': ('Arial', 14, 'bold'),
    'body': ('Arial', 11),
    'small': ('Arial', 9),
    'btn': ('Arial', 10, 'bold')
}

# --- Formulation Parameters (Label, Key, Min, Max, Default) ---
INPUT_FIELDS = [
    ("Protein (%)", "protein", 15, 35, 25),
    ("Fat (%)", "fat", 5, 20, 12),
    ("Fiber (%)", "fiber", 2, 8, 4),
    ("Moisture (%)", "moisture", 8, 12, 10),
    ("Cooking Temp (°C)", "cooking_temp", 80, 120, 100),
    ("Cooking Time (min)", "cooking_time", 10, 30, 20),
    ("Drying Temp (°C)", "drying_temp", 60, 90, 75)
]

# Sample data
SAMPLE_VALUES = ['28', '15', '3.5', '9', '95', '18', '70']