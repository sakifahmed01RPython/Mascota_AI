# app.py
import tkinter as tk
from tkinter import ttk, messagebox

# Import all our modules
from config import COLORS
from ai_models import ModelHandler
from logic_utils import validate_and_format_inputs
from ui_components import Header, InputForm
from ui_panels import ResultsPanel, VisualizationPanel

class PetFoodApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Pet Food Formulator - Modular Edition")
        self.root.geometry("1300x850")
        self.root.configure(bg=COLORS['bg'])
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # 1. Load AI
        self.ai = ModelHandler()
        if not self.ai.load():
            messagebox.showerror("Fatal Error", "Model files missing!")
            return

        # 2. Build UI
        Header(self.root)
        
        # Notebook for Tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # --- Tab 1: Formulator ---
        self.tab_main = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_main, text="Formulator")
        
        self.input_form = InputForm(self.tab_main, self.on_predict)
        self.results_panel = ResultsPanel(self.tab_main)
        
        # --- Tab 2: Visualization ---
        self.tab_viz = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_viz, text="Charts")
        
        self.viz_panel = VisualizationPanel(self.tab_viz, self.ai.regressor, self.ai.features)

    def on_predict(self):
        try:
            # 1. Validate
            inputs = validate_and_format_inputs(self.input_form.get_vars())
            
            # 2. Predict
            results = self.ai.predict(inputs)
            
            # 3. Update UI
            self.results_panel.update(results)
            self.viz_panel.update_data(results)
            
            messagebox.showinfo("Done", "Calculation complete!")
            
        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
        except Exception as e:
            messagebox.showerror("System Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = PetFoodApp(root)
    root.mainloop()