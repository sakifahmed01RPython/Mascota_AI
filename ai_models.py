# ai_models.py
import joblib
import numpy as np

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
        
        # Order data correctly for the model
        ordered_values = [data_dict[f] for f in self.features]
        input_array = np.array([ordered_values])
        scaled_input = self.scaler.transform(input_array)
        
        # Make predictions
        pal_score = self.regressor.predict(scaled_input)[0]
        q_encoded = self.classifier.predict(scaled_input)[0]
        
        # Decode Quality
        grade_map = {2: 'A', 1: 'B', 0: 'C'}
        
        return {
            'palatability': pal_score,
            'quality': grade_map[q_encoded],
            'inputs': data_dict
        }