import joblib
import numpy as np
from src._paths import MODELS_DIR
from src import config


class ModelHandler:
    def __init__(self):
        self.quality_model = None
        self.quality_scaler = None
        self.quality_label_encoder = None
        self.quality_feature_names = None
        self.quality_defaults = {}
        self.pal_model = None
        self.pal_scaler = None
        self.pal_feature_names = None
        self.pal_defaults = {}
        self.metadata = {}
        self.is_loaded = False
        self._fallback_mode = False
        self._reverse_feature_map = {v: k for k, v in config.FEATURE_MAP.items()}

    def load(self):
        quality_path = MODELS_DIR / "quality_model.pkl"
        pal_path = MODELS_DIR / "palatability_model.pkl"

        if quality_path.exists() and pal_path.exists():
            return self._load_supervised(quality_path, pal_path)

        # Fallback to legacy unified model if supervised models not yet trained
        unified_path = MODELS_DIR / "unified_model.pkl"
        if unified_path.exists():
            print("[WARN] Supervised models not found. Using legacy model. Run 'python train.py' for real ML.")
            return self._load_legacy(unified_path)

        print("[ERROR] No models found. Run 'python train.py' to train models first.")
        return False

    def _load_supervised(self, quality_path, pal_path):
        try:
            q_data = joblib.load(quality_path)
            self.quality_model = q_data["model"]
            self.quality_scaler = q_data["scaler"]
            self.quality_label_encoder = q_data.get("label_encoder")
            self.quality_feature_names = q_data["feature_names"]
            self.quality_defaults = q_data.get("feature_defaults", {})
            q_metrics = q_data.get("metrics", {})

            p_data = joblib.load(pal_path)
            self.pal_model = p_data["model"]
            self.pal_scaler = p_data["scaler"]
            self.pal_feature_names = p_data["feature_names"]
            self.pal_defaults = p_data.get("feature_defaults", {})
            p_metrics = p_data.get("metrics", {})

            self.metadata = {
                "n_data_points": q_data.get("n_train", "Unknown"),
                "model_type": "Supervised (RF/XGBoost)",
                "quality_f1": q_metrics.get("f1_macro", "?"),
                "palatability_rmse": p_metrics.get("rmse", "?"),
            }
            self._fallback_mode = False
            self.is_loaded = True
            print(f"[OK] Supervised models loaded. Quality F1={self.metadata['quality_f1']}, Palatability RMSE={self.metadata['palatability_rmse']}")
            return True
        except Exception as e:
            print(f"[ERROR] Failed to load supervised models: {e}")
            return False

    def _load_legacy(self, unified_path):
        import pandas as pd
        try:
            data = joblib.load(unified_path)
            self._legacy_model = data["model"]
            self._legacy_scaler = data["scaler"]
            self._legacy_grade_map = data["grade_map"]
            self._legacy_features = data["features"]
            self._legacy_py_keys = data["py_keys"]
            self.metadata = {"n_data_points": data.get("n_points", "Unknown"), "model_type": "Legacy KMeans"}
            self._fallback_mode = True
            self.is_loaded = True
            return True
        except Exception as e:
            print(f"[ERROR] Failed to load legacy model: {e}")
            return False

    def predict(self, data_dict):
        if not self.is_loaded:
            raise RuntimeError("Models not loaded. Run 'python train.py' first.")

        if self._fallback_mode:
            return self._predict_legacy(data_dict)
        return self._predict_supervised(data_dict)

    def _predict_supervised(self, data_dict):
        def build_array(feature_names, defaults):
            row = []
            for feat in feature_names:
                key = self._csv_key(feat)
                val = data_dict.get(key, defaults.get(feat, 0.0))
                try:
                    row.append(float(val))
                except (TypeError, ValueError):
                    row.append(defaults.get(feat, 0.0))
            return np.array([row])

        # --- Quality prediction ---
        q_arr = build_array(self.quality_feature_names, self.quality_defaults)
        q_scaled = self.quality_scaler.transform(q_arr)
        q_proba = self.quality_model.predict_proba(q_scaled)[0]
        q_idx = int(np.argmax(q_proba))
        quality_grade = self.quality_label_encoder.inverse_transform([q_idx])[0] if self.quality_label_encoder else str(q_idx)
        quality_confidence = float(q_proba[q_idx])

        # --- Palatability prediction ---
        p_arr = build_array(self.pal_feature_names, self.pal_defaults)
        p_scaled = self.pal_scaler.transform(p_arr)
        pal_score = float(self.pal_model.predict(p_scaled)[0])
        pal_score = max(1.0, min(5.0, pal_score))

        # Confidence proxy: std across ensemble trees
        try:
            tree_preds = np.array([t.predict(p_scaled)[0] for t in self.pal_model.estimators_])
            pal_confidence = max(0.0, 1.0 - float(np.std(tree_preds)) / 2.0)
        except Exception:
            pal_confidence = 0.8

        return {
            "palatability": round(pal_score, 2),
            "palatability_confidence": round(pal_confidence, 2),
            "quality": quality_grade,
            "quality_confidence": round(quality_confidence, 2),
        }

    def _predict_legacy(self, data_dict):
        import pandas as pd
        row = {}
        for py_key, csv_header in zip(self._legacy_py_keys, self._legacy_features):
            val = data_dict.get(py_key, 0)
            try:
                row[csv_header] = float(val)
            except (TypeError, ValueError):
                row[csv_header] = 0.0
        df = pd.DataFrame([row])[self._legacy_features]
        scaled = self._legacy_scaler.transform(df)
        cluster_id = self._legacy_model.predict(scaled)[0]
        quality_grade = self._legacy_grade_map.get(cluster_id, "?")

        p = data_dict.get("crude_protein", 0)
        f = data_dict.get("crude_fat", 0)
        c = data_dict.get("crude_carb", 0)
        kcal = data_dict.get("calories_serving", 0)
        score = max(1.0, min(5.0, (p * 0.05) + (f * 0.08) + (kcal * 0.002) - (c * 0.01)))

        return {
            "palatability": round(score, 2),
            "palatability_confidence": None,
            "quality": quality_grade,
            "quality_confidence": None,
        }

    def _csv_key(self, feature_name):
        return self._reverse_feature_map.get(feature_name, feature_name)
