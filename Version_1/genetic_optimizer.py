# genetic_optimizer.py
import pygad
import numpy as np
import pandas as pd
import joblib
import sys

# Import configs
import config
import cost_config

class FormulationOptimizer:
    def __init__(self):
        print("Loading Optimizer Assets...")
        try:
            self.regressor = joblib.load('palatability_model.pkl')
            self.scaler = joblib.load('feature_scaler.pkl')
            self.features = joblib.load('feature_names.pkl')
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
        Evaluates a 'solution' (recipe) and returns a fitness score.
        Higher is better.
        """
        # 1. Map solution array to dictionary keys
        # Solution comes in order of config.INPUT_FIELDS
        recipe_dict = {}
        for i, field in enumerate(config.INPUT_FIELDS):
            key = field[1] # The variable name
            recipe_dict[key] = solution[i]

        # --- CONSTRAINT CHECKS ---
        
        # A. Boundary Check (Already handled by gene_space, but double check)
        for field in config.INPUT_FIELDS:
            key = field[1]
            val = recipe_dict[key]
            min_v, max_v = field[2], field[3]
            if val < min_v or val > max_v:
                return -10000 # Heavy penalty for out of bounds

        # B. Macro Sum Check (The "Carb Filler" Rule)
        # Protein + Fat + Fiber + Ash + Moisture <= 95%
        macro_sum = (recipe_dict['crude_protein'] + 
                     recipe_dict['crude_oils_and_fats'] + 
                     recipe_dict['crude_fibre'] + 
                     recipe_dict['crude_ash'] + 
                     recipe_dict['moisture'])
        
        if macro_sum > cost_config.MAX_MACRO_SUM:
            return -5000 # Penalty for impossible formula (over 100%)

        # C. Cost Check
        current_cost = 0
        for key, val in recipe_dict.items():
            cost_per_unit = cost_config.COST_PER_UNIT.get(key, 0)
            # Calculate cost: (Unit Cost * Value)
            # Note: This is a simplified cost model based on % inclusion
            if key in ['crude_protein', 'crude_oils_and_fats', 'crude_fibre', 'crude_ash', 'calcium', 'phosphorus']:
                current_cost += (cost_per_unit * val)

        if current_cost > self.max_budget:
            return -2000 # Penalty for over budget

        # --- PREDICTION ---
        
        # Map UI keys to Model Headers
        mapped_data = {config.FEATURE_MAP[k]: v for k, v in recipe_dict.items()}
        
        # Prepare DataFrame
        df_input = pd.DataFrame(columns=self.features)
        for col, val in mapped_data.items():
            df_input[col] = [val]
            
        # Scale
        scaled_input = self.scaler.transform(df_input)
        
        # Predict
        predicted_score = self.regressor.predict(scaled_input)[0]

        # --- FITNESS CALCULATION ---
        # We want predicted_score to be as close to target_score as possible
        error = abs(predicted_score - self.target_score)
        
        # Fitness = 1 / (1 + error). 
        # If error is 0, fitness is 1.0. If error is huge, fitness is near 0.
        fitness = 1.0 / (1.0 + error)
        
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
            num_generations=50,           # How many loops
            num_parents_mating=5,         # Number of parents to keep
            fitness_func=self.fitness_func,
            sol_per_pop=20,               # Population size (keep low for speed)
            num_genes=len(config.INPUT_FIELDS),
            gene_space=gene_space,
            suppress_warnings=True,
            mutation_percent_genes=10,    # 10% mutation rate
            parent_selection_type="sss",  # Steady State Selection
            crossover_type="single_point",
            mutation_type="random",
            keep_parents=1,               # Keep best parent in next gen
            on_generation=None # Optional: Add callback for progress bar
        )

        # 3. Run
        self.ga_instance.run()

        # 4. Get Solution
        solution, solution_fitness, _ = self.ga_instance.best_solution()
        
        print(f"Optimization complete. Best Fitness: {solution_fitness}")
        return solution

# For testing
if __name__ == "__main__":
    opt = FormulationOptimizer()
    # Test: Find recipe for score 4.0 with budget 500
    best_recipe = opt.run(target_palatability=4.0, budget=500)
    print("Best Recipe Found:", best_recipe)