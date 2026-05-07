import pygad
import numpy as np
from src import config, cost_config
from src.ai_models import ModelHandler


class FormulationOptimizer:
    def __init__(self):
        print("Loading Optimizer Assets...")
        self.model_handler = ModelHandler()
        if not self.model_handler.load():
            raise RuntimeError("Could not load models for optimizer. Run 'python train.py' first.")
        self.target_score = 0.0
        self.max_budget = 0.0
        print("Optimizer ready.")

    def fitness_func(self, ga_instance, solution, solution_idx):
        recipe_dict = {field[1]: solution[i] for i, field in enumerate(config.INPUT_FIELDS)}

        # Boundary check
        for field in config.INPUT_FIELDS:
            key, min_v, max_v = field[1], field[2], field[3]
            if recipe_dict[key] < min_v or recipe_dict[key] > max_v:
                return -10000

        # Macro sum check
        macro_sum = sum(recipe_dict.get(k, 0) for k in ("crude_protein", "crude_fat", "crude_carb"))
        if macro_sum > cost_config.MAX_MACRO_SUM:
            return -5000

        # Budget check
        current_cost = sum(cost_config.COST_PER_UNIT.get(k, 0) * recipe_dict.get(k, 0)
                           for k in cost_config.COST_PER_UNIT)
        if current_cost > self.max_budget:
            return -2000

        score = self.model_handler.predict(recipe_dict)["palatability"]
        return 1.0 / (1.0 + abs(score - self.target_score))

    def run(self, target_palatability, budget):
        self.target_score = target_palatability
        self.max_budget = budget
        print(f"Starting Optimization... Target: {target_palatability}, Budget: ${budget}")

        gene_space = [{"low": field[2], "high": field[3]} for field in config.INPUT_FIELDS]

        ga = pygad.GA(
            num_generations=100,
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
        )
        ga.run()
        solution, fitness, _ = ga.best_solution()
        print(f"Optimization complete. Best Fitness: {fitness:.4f}")
        return solution
