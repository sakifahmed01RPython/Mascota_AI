# ai_models.py
import joblib
import numpy as np
import pandas as pd
# Import the map so we know how to translate names
from config import FEATURE_MAP 

class ModelHandler:
    def __init__(self):
        self.regressor = None
        self.classifier = None
        self.scaler = None
        self.features = None 
        self.is_loaded = False

    def load(self):
        try:
            self.regressor = joblib.load('palatability_model.pkl')
            self.classifier = joblib.load('quality_model.pkl')
            self.scaler = joblib.load('feature_scaler.pkl')
            self.features = joblib.load('feature_names.pkl')
            self.is_loaded = True
            return True
        except Exception as e:
            print(f"Model Load Error: {e}")
            return False

    def predict(self, data_dict):
        if not self.is_loaded:
            raise Exception("Models not loaded")
        
        # 1. Create DataFrame from UI input (Keys are like 'crude_protein')
        input_df = pd.DataFrame([data_dict])
        
        # 2. TRANSLATE: Rename columns using the map
        # This changes 'crude_protein' to 'Crude Protein (%)'
        input_df = input_df.rename(columns=FEATURE_MAP)
        
        # 3. Reindex to match the model's expected column order
        # Now the column names should match self.features perfectly
        try:
            input_ordered = input_df[self.features]
        except KeyError as e:
            # If this still fails, it means the CSV headers don't match the map values
            raise Exception(f"Column mismatch. Check if CSV headers match the values in FEATURE_MAP. Missing: {e}")

        # 4. Scale
        scaled_input = self.scaler.transform(input_ordered)
        
        # 5. Predict
        pal_score = self.regressor.predict(scaled_input)[0]
        q_encoded = self.classifier.predict(scaled_input)[0]
        
        # Decode Quality
        grade_map = {2: 'A', 1: 'B', 0: 'C'}
        
        return {
            'palatability': pal_score,
            'quality': grade_map[q_encoded],
            'inputs': data_dict
        }
