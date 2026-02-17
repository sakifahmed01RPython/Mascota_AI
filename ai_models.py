# ai_models.py
import joblib
import numpy as np
import pandas as pd

class ModelHandler:
    def __init__(self):
        self.regressor = None
        self.classifier = None
        self.scaler = None
        self.features = None # The ordered list of columns the model expects
        self.is_loaded = False

    def load(self):
        try:
            # Load the artifacts created by train_model.py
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
        
        # 1. Create a DataFrame to ensure columns match exactly
        input_df = pd.DataFrame([data_dict])
        
        # 2. Reindex to match the training columns order
        # This ensures 'protein' is column 0, 'fat' is column 1, etc.
        input_ordered = input_df[self.features]
        
        # 3. Scale
        scaled_input = self.scaler.transform(input_ordered)
        
        # 4. Predict
        pal_score = self.regressor.predict(scaled_input)[0]
        q_encoded = self.classifier.predict(scaled_input)[0]
        
        # Decode Quality
        grade_map = {2: 'A', 1: 'B', 0: 'C'} # Note: Ensure your CSV uses 0,1,2 or we map strings
        
        return {
            'palatability': pal_score,
            'quality': grade_map[q_encoded],
            'inputs': data_dict
        }
