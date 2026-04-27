# genetic_optimizer.py
import pygad
import numpy as np
import pandas as pd
import sys
import config
import cost_config
# IMPORT UNIFIED HANDLER
from ai_models import ModelHandler

class FormulationOptimizer:
    def __init__(self):
        print("Loading Optimizer Assets...")
        try:
            # Use the new Unified Handler
            self.model_handler = ModelHandler()
            
            if not self.model_handler.load():
                raise Exception("Could not load unified_model.pkl")
            
            # Extract components for PyGAD
            self.scaler = self.model_handler.scaler
            self.py_keys = self.model_handler.py_keys # Internal keys (crude_protein)
            
            # Map PyKeys -> CSV Headers
            # We need CSV Headers for DataFrame creation
            self.csv_headers = [config.FEATURE_MAP[k] for k in self.py_keys]
            
            print("Models loaded.")
        except Exception as e:
            print(f"Error loading models: {e}")
            sys.exit(1)

        self.ga_instance = None
        self.best_solution = None
        self.target_score = 0.0
        self.max_budget = 0.0

    def fitness_func(self, ga_instance, solution, solution_idx):
        """
        The Judge.
        Updated to use Unified Model Scaler.
        """
        # 1. Map solution array (PyGAD order) to dictionary
        # solution comes in order of config.INPUT_FIELDS
        recipe_dict = {}
        for i, field in enumerate(config.INPUT_FIELDS):
            key = field[1] # The variable name (crude_protein)
            recipe_dict[key] = solution[i]

        # --- CONSTRAINT CHECKS ---
        
        # A. Boundary Check
        for field in config.INPUT_FIELDS:
            key = field[1]
            val = recipe_dict[key]
            min_v, max_v = field[2], field[3]
            if val < min_v or val > max_v:
                return -10000 

        # B. Macro Sum Check
        # We use raw dict keys for summation
        # Keys: crude_protein, crude_fat, crude_carb (no fiber)
        macro_sum = (recipe_dict.get('crude_protein', 0) + 
                     recipe_dict.get('crude_fat', 0) + 
                     recipe_dict.get('crude_carb', 0))
        
        if macro_sum > cost_config.MAX_MACRO_SUM:
            return -5000

        # C. Cost Check
        current_cost = 0.0
        # We only sum up costs defined in cost_config.py
        for key in cost_config.COST_PER_UNIT.keys():
            if key in recipe_dict:
                unit_cost = cost_config.COST_PER_UNIT.get(key, 0)
                current_cost += (unit_cost * recipe_dict[key])

        if current_cost > self.max_budget:
            return -2000

        # --- PREDICTION (The Core) ---
        # We need to prepare data exactly as ModelHandler expects
        # 1. Create DataFrame with CSV Headers
        df_input = pd.DataFrame(columns=self.csv_headers)
        
        # 2. Fill data using recipe_dict
        for py_key, csv_header in config.FEATURE_MAP.items():
            if py_key in recipe_dict:
                df_input[csv_header] = [recipe_dict[py_key]]
            else:
                df_input[csv_header] = [0.0] # Default

        # 3. Scale
        scaled_input = self.scaler.transform(df_input)
        
        # 4. Predict Palatability (Heuristic from Unified Model)
        # Note: We assume unified model predict returns a dict with 'palatability'
        # Since we use heuristic inside ModelHandler, we need that logic here or access it.
        # Let's replicate the heuristic logic here for speed:
        
        # Get raw values
        p = recipe_dict.get('crude_protein', 0)
        f = recipe_dict.get('crude_fat', 0)
        c = recipe_dict.get('crude_carb', 0)
        kcal = recipe_dict.get('calories_serving', 0)
        
        # Heuristic Formula
        score = (p * 0.05) + (f * 0.08) + (kcal * 0.002) - (c * 0.01)
        
        # Clamp
        if score > 5.0: score = 5.0
        if score < 1.0: score = 1.0
        
        # Fitness = 1 / (1 + Error)
        target_error = abs(score - self.target_score)
        fitness = 1.0 / (1.0 + target_error)
        
        return fitness

    def run(self, target_palatability, budget):
        self.target_score = target_palatability
        self.max_budget = budget
        
        print(f"Starting Optimization... Target: {target_palatability}, Budget: ${budget}")

        # 1. Define Gene Space (Min/Max for each input)
        gene_space = []
        for field in config.INPUT_FIELDS:
            gene_space.append({'low': field[2], 'high': field[3]})

        # 2. Setup PyGAD
        self.ga_instance = pygad.GA(
            num_generations=50,           
            num_parents_mating=5,         
            fitness_func=self.fitness_func,
            sol_per_pop=20,               
            num_genes=len(config.INPUT_FIELDS),
            gene_space=gene_space,
            suppress_warnings=True,
            mutation_percent_genes=10,    
            parent_selection_type="sss",  
            crossover_type="single_point",
            mutation_type="random",
            keep_parents=1,               
            on_generation=None 
        )

        # 3. Run
        self.ga_instance.run()

        # 4. Get Solution
        solution, solution_fitness, _ = self.ga_instance.best_solution()
        
        print(f"Optimization complete. Best Fitness: {solution_fitness}")
        return solution