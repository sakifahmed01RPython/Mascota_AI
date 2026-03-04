# web_app.py
from flask import Flask, render_template, request, jsonify
import os
import sys

# Add current directory to path so we can import local modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import INPUT_FIELDS, COLORS, SAMPLE_VALUES
from ai_models import ModelHandler

app = Flask(__name__)

# 1. Load Models Once (When the server starts)
print("Loading AI Models...")
model_handler = ModelHandler()
if not model_handler.load():
    print("FATAL: Models could not be loaded.")
    sys.exit(1)
print("Models Loaded Successfully!")

@app.route('/')
def home():
    """Render the main page with the dynamic form"""
    # We pass the INPUT_FIELDS to the HTML so it builds the form automatically
    return render_template('index.html', fields=INPUT_FIELDS, sample=SAMPLE_VALUES)

@app.route('/predict', methods=['POST'])
def predict():
    """Handle the AJAX prediction request"""
    try:
        # Get JSON data from the frontend
        data = request.json
        
        # 1. Validate / Format inputs (Reusing logic logic_utils concept here for simplicity)
        clean_data = {}
        for field in INPUT_FIELDS:
            key = field[1] # The variable key
            val = float(data.get(key, 0))
            
            # Clamp values
            min_v, max_v = field[2], field[3]
            if val < min_v: val = min_v
            if val > max_v: val = max_v
            clean_data[key] = val
            
        # 2. Run Prediction
        results = model_handler.predict(clean_data)
        
        # 3. Prepare Response
        response = {
            'status': 'success',
            'palatability': round(float(results['palatability']), 2),
            'quality': results['quality'],
            'inputs': clean_data,
            # Prepare data for Chart.js
            'chart_labels': [k.replace('_', ' ').title() for k in clean_data.keys()],
            'chart_values': list(clean_data.values())
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    # Run the app. debug=True allows it to reload when you change code.
    app.run(debug=True, port=5000)