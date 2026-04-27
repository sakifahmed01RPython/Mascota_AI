import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys
import pandas as pd
import numpy as np
import joblib
import cost_config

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
        self.models = {} # Container for compatibility if app needs specific parts
        self.metadata = {} 
        self.model_handler = None # The Unified Handler
        self.errors = []
        
        # Import the new Unified Handler
        try:
            from ai_models import ModelHandler
            self.model_handler = ModelHandler()
        except ImportError as e:
            self.errors.append(f"Could not import ModelHandler: {e}")
            return

    def load(self):
        self.log("Starting Unified Model Load...")
        
        # 1. Load Config
        try:
            import config
            self.config = config
            self.log(f"Config loaded. {len(config.INPUT_FIELDS)} inputs found.")
            
            if not hasattr(config, 'FEATURE_MAP'):
                self.errors.append("Config missing FEATURE_MAP.")
                return False
                
        except Exception as e:
            self.errors.append(f"Config Error: {e}")
            return False

        # 2. Load Unified Models (The Fix)
        # We delegate to ModelHandler which reads unified_model.pkl
        if not self.model_handler.load():
            self.errors.append("Failed to load unified_model.pkl. Did you run train_unified.py?")
            return False

        # 3. Extract Info for App Compatibility
        # We put unified data into self.models so app doesn't crash if it looks for parts
        try:
            # Get keys/features
            self.models['features'] = self.model_handler.features
            
            # Metadata
            self.metadata = {
                'n_data_points': self.model_handler.metadata.get('n_data_points', 'Unknown'),
                'model_type': 'Unified'
            }
            
            self.log("Unified Models loaded successfully.")
            
        except Exception as e:
            self.errors.append(f"Mapping Error: {e}")
            return False

        return True

    def log(self, message):
        print(f"[SYSTEM] {message}")

# --- 3. MAIN APPLICATION ---
class PetFoodApp:
    def __init__(self, root, loader):
        self.root = root
        self.loader = loader
        self.root.title("Pet Food AI (Inverse Designer)")
        self.root.geometry("1100x850") # Slightly wider for controls
        
        bg = loader.config.COLORS.get('bg', '#f0f0f0')
        self.root.configure(bg=bg)
        
        self.input_vars = {}
        
        # Load the Optimizer
        try:
            from genetic_optimizer import FormulationOptimizer
            self.optimizer = FormulationOptimizer()
            print("[OK] Genetic Optimizer loaded.")
        except Exception as e:
            print(f"[WARN] Could not load optimizer: {e}")
            self.optimizer = None

        self.setup_ui()

    def setup_ui(self):
        # --- HEADER ---
        header = tk.Frame(self.root, bg=self.loader.config.COLORS.get('header', '#2c3e50'), height=70)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        tk.Label(header, text="Pet Food AI Formulator", font=('Arial', 20, 'bold'), 
                 bg=self.loader.config.COLORS.get('header', '#2c3e50'), fg='white').pack(side=tk.LEFT, padx=20, pady=15)

        # --- MAIN CONTENT ---
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # --- INVERSE DESIGNER CONTROL PANEL (NEW) ---
        self.create_designer_panel()

        # --- INPUT SECTION ---
        self.create_input_section()
        
        # --- RESULTS SECTION ---
        self.create_results_section()

    def create_designer_panel(self):
        # Panel for "Inverse Design"
        design_frame = tk.LabelFrame(self.main_frame, text="🤖 Inverse Designer (Auto-Generate)", 
                                     font=('Arial', 11, 'bold'), padx=10, pady=5, fg='#2c3e50')
        design_frame.pack(fill=tk.X, pady=(0, 10))

        # Inputs
        tk.Label(design_frame, text="Target Palatability (1-5):").pack(side=tk.LEFT, padx=5)
        self.target_var = tk.DoubleVar(value=4.5)
        tk.Entry(design_frame, textvariable=self.target_var, width=5).pack(side=tk.LEFT, padx=5)

        tk.Label(design_frame, text="Max Budget ($/ton):").pack(side=tk.LEFT, padx=5)
        self.budget_var = tk.DoubleVar(value=500.0)
        tk.Entry(design_frame, textvariable=self.budget_var, width=8).pack(side=tk.LEFT, padx=5)

        # Generate Button
        btn_gen = tk.Button(design_frame, text="GENERATE FORMULATION", command=self.run_optimizer, 
                            bg='#8e44ad', fg='white', font=('Arial', 10, 'bold'), padx=10)
        btn_gen.pack(side=tk.LEFT, padx=20)

        # Status Label
        self.opt_status = tk.Label(design_frame, text="", fg='gray')
        self.opt_status.pack(side=tk.LEFT, padx=10)

    def create_input_section(self):
        container = tk.LabelFrame(self.main_frame, text="Parameters", font=('Arial', 12, 'bold'), padx=10, pady=10)
        container.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(container)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(container)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        fields = self.loader.config.INPUT_FIELDS
        # Reduced items_per_row since we have fewer fields
        items_per_row = 2 
        
        for i, (label, key, min_v, max_v, default) in enumerate(fields):
            r = i // items_per_row
            c = (i % items_per_row) * 4
            
            tk.Label(scrollable_frame, text=label, font=('Arial', 10, 'bold')).grid(row=r, column=c, padx=10, pady=10, sticky='e')
            
            # SPECIAL HANDLING FOR TEXT INPUT
            if isinstance(default, str) and not default.replace('.', '').isdigit():
                # It's text
                var = tk.StringVar(value=str(default))
                entry = tk.Entry(scrollable_frame, textvariable=var, width=15, font=('Arial', 10))
            else:
                # It's number
                var = tk.StringVar(value=str(default))
                entry = tk.Entry(scrollable_frame, textvariable=var, width=10, font=('Arial', 10))
            
            self.input_vars[key] = var
            entry.grid(row=r, column=c+1, padx=5)
            
            # Only show range for numbers
            if not (isinstance(default, str) and not default.replace('.', '').isdigit()):
                tk.Label(scrollable_frame, text=f"({min_v}-{max_v})", fg='gray', font=('Arial', 8)).grid(row=r, column=c+2, sticky='w')

        # Buttons
        btn_frame = tk.Frame(scrollable_frame)
        last_row = (len(fields) // items_per_row) + 1
        btn_frame.grid(row=last_row, column=0, columnspan=12, pady=20)
        
        tk.Button(btn_frame, text="PREDICT", command=self.predict, bg='green', fg='white', font=('Arial', 12, 'bold'), width=15).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="RESET", command=self.reset, bg='red', fg='white', width=10).pack(side=tk.LEFT)
        
    def create_results_section(self):
        self.res_frame = tk.LabelFrame(self.main_frame, text="Analysis Results", font=('Arial', 14, 'bold'), padx=20, pady=20)
        self.res_frame.pack(fill=tk.X, padx=10, pady=10)
        
        n_points = self.loader.metadata.get('n_data_points', 'Unknown')
        self.lbl_info = tk.Label(self.res_frame, text=f"Ready to analyze based on {n_points} historical formulations.", 
                                 font=('Arial', 11), fg='#555', bg=self.loader.config.COLORS.get('panel', '#ecf0f1'))
        self.lbl_info.pack(pady=(0, 10))

        # --- NEW: Cost Label ---
        self.lbl_cost = tk.Label(self.res_frame, text="Est. Cost: $0.00 / ton", font=('Arial', 14, 'bold'), fg='purple')
        self.lbl_cost.pack(pady=5)

        self.lbl_pal = tk.Label(self.res_frame, text="Score: -", font=('Arial', 16, 'bold'))
        self.lbl_pal.pack(anchor='w')
        self.lbl_qual = tk.Label(self.res_frame, text="Grade: -", font=('Arial', 16, 'bold'))
        self.lbl_qual.pack(anchor='w')

    # --- LOGIC ---

    def run_optimizer(self):
        if not self.optimizer:
            messagebox.showerror("Error", "Optimizer not loaded.")
            return

        try:
            target = self.target_var.get()
            budget = self.budget_var.get()
            
            self.opt_status.config(text="Optimizing... please wait...", fg='orange')
            self.root.update() # Force UI update before blocking

            # Run the GA
            solution = self.optimizer.run(target, budget)
            
            # Populate Inputs
            for i, (label, key, min_v, max_v, default) in enumerate(self.loader.config.INPUT_FIELDS):
                val = round(solution[i], 2) # Round for cleanliness
                self.input_vars[key].set(str(val))
            
            self.opt_status.config(text="Optimization Complete!", fg='green')
            
            # Auto-run prediction to show results
            self.predict()
            
        except Exception as e:
            messagebox.showerror("Optimization Error", str(e))
            self.opt_status.config(text="Error", fg='red')

    def predict(self):
        print("\n--- DEBUG: Starting Prediction ---")
        try:
            raw_data = {}
            
            # 1. Gather Data from UI
            print("Step 1: Gathering UI Inputs...")
            for label, key, min_v, max_v, default in self.loader.config.INPUT_FIELDS:
                val_input = self.input_vars[key].get()
                print(f"   UI Field: {key} = {val_input}")
                
                # Check if it's text (Flavor) - Removed in new version, but keeping safety check
                if isinstance(default, str) and not default.replace('.', '').isdigit():
                    val = str(val_input)
                else:
                    # Number
                    try:
                        val = float(val_input)
                        if val < min_v: val = min_v
                        if val > max_v: val = max_v
                    except ValueError:
                        val = 0.0 # Default if conversion fails
                
                raw_data[key] = val

            # 2. Send to Model
            print("Step 2: Sending to Model Handler...")
            print(f"   Data sent: {raw_data}")
            
            # The Unified Model Handler expects internal keys (crude_protein, etc.)
            # It returns results dict
            results = self.loader.model_handler.predict(raw_data)
            
            pal = results['palatability']
            grade = results['quality']
            
            print(f"   Received: Palatability={pal}, Grade={grade}")

            # 3. Update UI
            self.lbl_pal.config(text=f"Palatability: {pal:.2f}", fg='green' if pal>4 else 'orange')
            self.lbl_qual.config(text=f"Quality: Grade {grade}", fg='green' if grade=='A' else 'red')
            
            # Update Cost Label
            current_cost = 0.0
            cost_keys = ['crude_protein', 'crude_fat', 'crude_carb']
            for key in cost_keys:
                if key in raw_data:
                    unit_cost = cost_config.COST_PER_UNIT.get(key, 0)
                    current_cost += (unit_cost * raw_data[key])
            
            self.lbl_cost.config(text=f"Est. Cost: ${current_cost:.2f} / ton", 
                                 fg='red' if current_cost > self.budget_var.get() else 'purple')

            n_points = self.loader.metadata.get('n_data_points', 'Unknown')
            self.lbl_info.config(text=f"Result calculated based on {n_points} nutritional profiles.", fg='black')
            
            print("--- DEBUG: Prediction Successful ---")

        except Exception as e:
            print(f"--- DEBUG: Prediction Failed ---")
            print(f"Error: {e}")
            import traceback
            traceback.print_exc() # This prints full computer error
            messagebox.showerror("Prediction Error", str(e))
            
    def reset(self):
        for label, key, min_v, max_v, default in self.loader.config.INPUT_FIELDS:
            self.input_vars[key].set(str(default))
        self.lbl_pal.config(text="Score: -")
        self.lbl_qual.config(text="Grade: -")
        self.lbl_cost.config(text="Est. Cost: $0.00 / ton") # Reset cost
        n_points = self.loader.metadata.get('n_data_points', 'Unknown')
        self.lbl_info.config(text=f"Ready to analyze based on {n_points} historical formulations.", fg='#555')
        self.opt_status.config(text="")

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