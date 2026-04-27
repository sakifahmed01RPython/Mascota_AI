# ai_models_unified.py
import joblib
import config
import numpy as np

class ModelHandler:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.grade_map = {}
        self.features = None # This will store Python Keys (crude_protein, etc)
        self.is_loaded = False

    def load(self):
        try:
            print("Loading Unified Model...")
            # Load just ONE file
            data = joblib.load('unified_model.pkl')
            
            self.model = data['model']
            self.scaler = data['scaler']
            self.grade_map = data['grade_map']
            self.features = data['features'] # This is CSV Headers
            self.py_keys = data['py_keys']    # This is Internal Keys (crude_protein)
            
            self.metadata = {'n_data_points': data.get('n_points', 'Unknown')}
            self.is_loaded = True
            return True
        except Exception as e:
            print(f"Load Error: {e}")
            return False

    def predict(self, data_dict):
        if not self.is_loaded:
            raise Exception("Model not loaded")

        # 1. Prepare Inputs (Strict Order)
        # We use the keys found in the Model (py_keys)
        vals = []
        for key in self.py_keys:
            # Filter out text keys (if any) or handle them
            # Since we removed flavor, all keys should be numerical
            val = data_dict.get(key, 0)
            try:
                vals.append(float(val))
            except:
                vals.append(0.0)

        # 2. Scale & Predict
        scaled = self.scaler.transform([vals])
        cluster_id = self.model.predict(scaled)[0]
        quality_grade = self.grade_map.get(cluster_id, '?')

        # 3. Heuristic Palatability
        p = data_dict.get('crude_protein', 0)
        f = data_dict.get('crude_fat', 0)
        c = data_dict.get('crude_carb', 0)
        kcal = data_dict.get('calories_serving', 0)

        score = (p * 0.05) + (f * 0.08) + (kcal * 0.002) - (c * 0.01)
        if score > 5.0: score = 5.0
        if score < 1.0: score = 1.0

        return {
            'palatability': score,
            'quality': quality_grade,
            'inputs': data_dict
        }