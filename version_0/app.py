import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import os
import sys
import pandas as pd
import numpy as np
import joblib

# --- 1. DEPENDENCY CHECK ---
print("--- Checking Dependencies ---")
try:
    import pandas as pd
    import numpy as np
    import joblib
    print("[OK] Pandas, Numpy, Joblib found.")
except ImportError as e:
    print(f"[FATAL] Missing core library: {e}")
    sys.exit(1)

# --- 2. LOADER & DIAGNOSTIC CLASS ---
class SystemLoader:
    """Handles all file loading and validation before the UI starts"""
    def __init__(self):
        self.config = None
        self.models = {}
        self.metadata = {} # Stores data point count
        self.errors = []

    def load(self):
        self.log("Starting System Load...")
        
        # 1. Load Config
        try:
            if not os.path.exists('config.py'):
                raise FileNotFoundError("config.py not found. Run auto_update_config.py.")
            
            import config
            self.config = config
            self.log(f"Config loaded. {len(config.INPUT_FIELDS)} inputs found.")
            
            if not hasattr(config, 'FEATURE_MAP'):
                self.errors.append("Config missing FEATURE_MAP. Run auto_update_config.py.")
                return False
                
        except Exception as e:
            self.errors.append(f"Config Error: {e}")
            return False

        # 2. Load Models
        try:
            model_files = ['palatability_model.pkl', 'quality_model.pkl', 'feature_scaler.pkl', 'feature_names.pkl']
            for f in model_files:
                if not os.path.exists(f):
                    raise FileNotFoundError(f"{f} missing.")
            
            self.models['reg'] = joblib.load('palatability_model.pkl')
            self.models['clf'] = joblib.load('quality_model.pkl')
            self.models['scaler'] = joblib.load('feature_scaler.pkl')
            self.models['features'] = joblib.load('feature_names.pkl')
            self.log("Models loaded successfully.")
            
        except Exception as e:
            self.errors.append(f"Model Error: {e}")
            return False

        # 3. Load Metadata (Data Count)
        try:
            if os.path.exists('model_metadata.pkl'):
                self.metadata = joblib.load('model_metadata.pkl')
                count = self.metadata.get('n_data_points', 'Unknown')
                self.log(f"Metadata loaded. Model trained on {count} data points.")
            else:
                self.log("WARN: model_metadata.pkl not found. Data count unknown.")
                self.metadata['n_data_points'] = "Unknown"
                
        except Exception as e:
            self.log(f"WARN: Could not load metadata: {e}")
            self.metadata['n_data_points'] = "Unknown"

        # 4. Validate Alignment
        try:
            missing = []
            for feat in self.models['features']:
                found = False
                for ui_key, csv_header in self.config.FEATURE_MAP.items():
                    if csv_header == feat:
                        found = True
                        break
                if not found:
                    missing.append(feat)
            
            if missing:
                raise ValueError(f"Model features missing in Config Map: {missing}")
            
            self.log("Data Alignment Verified.")
            
        except Exception as e:
            self.errors.append(f"Alignment Error: {e}")
            return False

        return True

    def log(self, message):
        print(f"[SYSTEM] {message}")

# --- 3. MAIN APPLICATION ---
class PetFoodApp:
    def __init__(self, root, loader):
        self.root = root
        self.loader = loader
        self.root.title("Pet Food AI (No Viz)")
        self.root.geometry("1000x800") # Reduced width since no charts
        
        # Styles
        bg = loader.config.COLORS.get('bg', '#f0f0f0')
        self.root.configure(bg=bg)
        
        self.input_vars = {}

        self.setup_ui()

    def setup_ui(self):
        # --- HEADER ---
        header = tk.Frame(self.root, bg=loader.config.COLORS.get('header', '#2c3e50'), height=70)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        tk.Label(header, text="Pet Food AI Formulator", font=('Arial', 20, 'bold'), 
                 bg=loader.config.COLORS.get('header', '#2c3e50'), fg='white').pack(side=tk.LEFT, padx=20, pady=15)

        # --- MAIN CONTENT AREA (No Tabs) ---
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Create Input Section
        self.create_input_section()
        
        # Create Results Section
        self.create_results_section()

    def create_input_section(self):
        # Scrollable Frame for inputs
        container = tk.LabelFrame(self.main_frame, text="Parameters", font=('Arial', 12, 'bold'), padx=10, pady=10)
        container.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(container)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Input Grid
        fields = self.loader.config.INPUT_FIELDS
        items_per_row = 3 
        
        for i, (label, key, min_v, max_v, default) in enumerate(fields):
            r = i // items_per_row
            c = (i % items_per_row) * 4
            
            tk.Label(scrollable_frame, text=label, font=('Arial', 10, 'bold')).grid(row=r, column=c, padx=10, pady=10, sticky='e')
            
            var = tk.StringVar(value=str(default))
            self.input_vars[key] = var
            
            entry = tk.Entry(scrollable_frame, textvariable=var, width=10, font=('Arial', 10))
            entry.grid(row=r, column=c+1, padx=5)
            
            tk.Label(scrollable_frame, text=f"({min_v}-{max_v})", fg='gray', font=('Arial', 8)).grid(row=r, column=c+2, sticky='w')

        # Buttons
        btn_frame = tk.Frame(scrollable_frame)
        last_row = (len(fields) // items_per_row) + 1
        btn_frame.grid(row=last_row, column=0, columnspan=12, pady=20)
        
        tk.Button(btn_frame, text="PREDICT", command=self.predict, bg='green', fg='white', font=('Arial', 12, 'bold'), width=15).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="RESET", command=self.reset, bg='red', fg='white', width=10).pack(side=tk.LEFT)

    def create_results_section(self):
        # Results Frame
        self.res_frame = tk.LabelFrame(self.main_frame, text="Analysis Results", font=('Arial', 14, 'bold'), padx=20, pady=20)
        self.res_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Dynamic Data Point Text
        n_points = self.loader.metadata.get('n_data_points', 'Unknown')
        self.lbl_info = tk.Label(self.res_frame, text=f"Ready to analyze based on {n_points} historical formulations.", 
                                 font=('Arial', 11), fg='#555', bg=self.loader.config.COLORS.get('panel', '#ecf0f1'))
        self.lbl_info.pack(pady=(0, 10))

        # Score and Grade
        self.lbl_pal = tk.Label(self.res_frame, text="Score: -", font=('Arial', 16, 'bold'))
        self.lbl_pal.pack(anchor='w')
        self.lbl_qual = tk.Label(self.res_frame, text="Grade: -", font=('Arial', 16, 'bold'))
        self.lbl_qual.pack(anchor='w')

    def predict(self):
        try:
            # 1. Gather Data
            raw_data = {}
            for label, key, min_v, max_v, default in self.loader.config.INPUT_FIELDS:
                val = float(self.input_vars[key].get())
                if val < min_v: val = min_v
                if val > max_v: val = max_v
                raw_data[key] = val

            # 2. Map to Model Names
            mapped_data = {self.loader.config.FEATURE_MAP[k]: v for k, v in raw_data.items()}
            
            # 3. Create DataFrame
            df_input = pd.DataFrame(columns=self.loader.models['features'])
            for col, val in mapped_data.items():
                df_input[col] = [val]
            
            # 4. Scale & Predict
            scaled = self.loader.models['scaler'].transform(df_input)
            
            pal = self.loader.models['reg'].predict(scaled)[0]
            q_enc = self.loader.models['clf'].predict(scaled)[0]
            
            g_map = {2:'A', 1:'B', 0:'C'}
            grade = g_map.get(q_enc, '?')
            
            # 5. Update UI
            self.lbl_pal.config(text=f"Palatability: {pal:.2f}", fg='green' if pal>4 else 'orange')
            self.lbl_qual.config(text=f"Quality: Grade {grade}", fg='green' if grade=='A' else 'red')
            
            # Update Info Text
            n_points = self.loader.metadata.get('n_data_points', 'Unknown')
            self.lbl_info.config(text=f"Result predicted after analyzing {n_points} data points.", fg='black')

        except Exception as e:
            messagebox.showerror("Prediction Error", str(e))

    def reset(self):
        for label, key, min_v, max_v, default in self.loader.config.INPUT_FIELDS:
            self.input_vars[key].set(str(default))
        self.lbl_pal.config(text="Score: -")
        self.lbl_qual.config(text="Grade: -")
        n_points = self.loader.metadata.get('n_data_points', 'Unknown')
        self.lbl_info.config(text=f"Ready to analyze based on {n_points} historical formulations.", fg='#555')

# --- 4. ENTRY POINT ---
if __name__ == "__main__":
    root = tk.Tk()
    
    loader = SystemLoader()
    if not loader.load():
        print("\n--- SYSTEM FAILURE ---")
        for err in loader.errors:
            print(err)
        try:
            err_win = tk.Tk()
            err_win.withdraw()
            messagebox.showerror("Startup Failed", "\n".join(loader.errors))
        except:
            pass
        sys.exit(1)
    
    app = PetFoodApp(root, loader)
    root.mainloop()
