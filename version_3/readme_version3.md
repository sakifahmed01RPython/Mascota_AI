Pet Food AI Formulator
An AI-powered tool to optimize wet cat food formulations. The application uses Unsupervised Clustering (KMeans) to learn nutritional profiles and Genetic Algorithms to generate new recipes that meet specific quality and budget targets.

Features
AI Prediction: Analyzes nutritional profiles to assign Quality Grades (A/B/C) and Palatability Scores.
Inverse Designer (Generative AI): Automatically generates a formulation based on a target Palatability score and Budget limit.
Dynamic Configuration: Automatically adapts to your data structure via config.py.
Data Cleaning: Robust handling of PDF and CSV data sources.
Prerequisites
Python 3.8 or higher
pandas
numpy
scikit-learn
joblib
pygad (For Genetic Optimization)
tkinter (Included with standard Python installation)
Installation
Clone the repository.
Install required libraries:
pip install pandas numpy scikit-learn joblib pygad
Project Structure
text

petfood_ai/
│
├── app_no_viz.py          # The main GUI Application
├── train_unified.py       # Script to train the AI model
├── ai_models.py            # The AI logic handler
├── genetic_optimizer.py     # The Generative AI optimizer
├── config.py              # Configuration file (Inputs, Colors, Mappings)
├── cost_config.py         # Costing rules for ingredients
├── wet_catfood_data.csv   # Your training data source
└── unified_model.pkl       # (Generated) The trained AI model
Quick Start
1. Prepare Your Data
Place your training data (CSV format) in the root folder and name it wet_catfood_data.csv.

Required Columns in CSV:

Protein (%), Fat (%), Carb (%)
Phosphorus (mg/100kcal), Calories (kcal/5.5oz)
2. Train the Model
Run the training script to generate the AI model based on your data.

bash

python train_unified.py
Output: The script will clean the data, perform clustering, and save the model as unified_model.pkl.

3. Run the Application
Launch the GUI.

bash

python app_no_viz.py
Workflow
A. Predicting Formulations
Enter nutritional parameters (Protein, Fat, etc.) in the "Formulation" tab.
Click Predict.
The AI calculates the Palatability Score and Quality Grade.
The Est. Cost is calculated based on cost_config.py.
B. Generating Formulations (Inverse Design)
Go to the "Formulation" tab.
Set your target:
Target Palatability: (e.g., 4.5)
Max Budget: (e.g., $500)
Click GENERATE FORMULATION.
The Genetic Algorithm (PyGAD) runs in the background.
The inputs will be automatically filled with the best recipe found.
Configuration (config.py)
The behavior of the application is controlled by config.py.

INPUT_FIELDS: Defines the input sliders, min/max limits, and variable names.
FEATURE_MAP: Connects internal code variables to your CSV column headers.
COLORS / FONTS: Controls the look and feel of the UI.
Troubleshooting
Error: unified_model.pkl missing

Fix: Run python train_unified.py.
Error: Column 'Protein %' not found

Fix: Ensure your CSV headers exactly match the values in config.FEATURE_MAP. Use the diagnose_csv.py tool (if included in the repo) to check your data structure.
Error: KeyError: 'crude_protein'

Fix: Delete unified_model.pkl file and __pycache__ folder, then run train_unified.py again. This ensures the model aligns with your current config.py.
License
This project is for educational and research purposes.
```
