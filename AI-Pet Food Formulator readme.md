# 🐶 AI-Pet Food Formulator: An AI-Powered Inverse Design Tool

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![PyGAD](https://img.shields.io/badge/PyGAD-2.18.0-9cf)](https://pygad.readthedocs.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Logo.](https://www.linkedin.com/in/sakif-ahmed-079768194/overlay/Project/409959590/treasury/?profileId=ACoAAC2ssF0B6d-PxRYUvCzYfUe2taHnh9ca5I8&lipi=urn%3Ali%3Apage%3Ad_flagship3_profile_view_base_projects_details%3Bxb3noqonSNG0i3%2FHBT%2B42g%3D%3D)

This project applies artificial intelligence to the complex world of pet food formulation. It features a dual-purpose application: a **predictive model** that estimates a recipe's palatability and quality grade, and an **"inverse designer"** powered by a genetic algorithm that can automatically generate new formulations to meet specific targets.

![Screenshot of the Pet Food AI Application](https://media.licdn.com/dms/image/v2/D4E2DAQFe0dX6Q-B2vQ/profile-treasury-image-shrink_1280_1280/B4EZ0kIKhNGkAQ-/0/1774427613750?e=1775034000&v=beta&t=qza4ytvZ8RHGOcaOG38rDP2cLIWEbd7gCpS7RQPe3DY)

## ✨ The Problem

Formulating a successful pet food product is a balancing act. Nutritionists must navigate:
- **Conflicting Goals:** Maximizing palatability and quality while minimizing cost.
- **Complex Constraints:** Adhering to macro-nutrient limits (e.g., protein + fat + fiber + ash + moisture ≤ 95%).
- **Vast Possibilities:** Manually exploring millions of possible ingredient combinations is impossible.

This tool was built to augment the expertise of food scientists, providing data-driven insights to accelerate innovation.

## 🛠️ The Solution: Two Powerful Modes

### 1. 📊 Predictor Mode
Enter a recipe's parameters, and the AI instantly predicts its performance based on a model trained on 321 commercial pet food formulations [citation:pet_food_data_template.csv].
- **Palatability Score:** A continuous score from 1-5.
- **Quality Grade:** Classified as A, B, or C.

### 2. 🧬 Inverse Designer Mode (Optimizer)
Define a goal (e.g., a palatability score of 4.5) and a budget, and the genetic algorithm goes to work. It iteratively generates and tests thousands of virtual recipes to find one that best meets your criteria, respecting all formulation constraints.

## 🏗️ System Architecture

The project is built with a clean, modular architecture:

```
├── app_no_viz.py          # Main Tkinter GUI application
├── ai_models.py            # Handles model loading and prediction logic
├── genetic_optimizer.py    # Contains the genetic algorithm (GA) logic
├── train_model.py          # Script to train and save models from CSV data
├── config.py                # Central configuration (UI fields, colors, feature maps)
├── cost_config.py           # Hypothetical cost data for ingredients
├── logic_utils.py           # Helper functions (input validation, recommendations)
├── *.pkl                    # Saved model artifacts (model, scaler, feature names)
└── pet_food_data_template.csv # Dataset used for training
```

## 💻 Key Technologies

- **Core Language:** Python 3.8+
- **Machine Learning:** Scikit-learn (Random Forest Regressor/Classifier)
- **Optimization:** PyGAD (Genetic Algorithm)
- **Data Handling:** Pandas, NumPy, Joblib
- **User Interface:** Tkinter
- **Configuration & Utilities:** Python modules

## 🚀 Getting Started

Follow these instructions to get a copy of the project up and running on your local machine for development and testing purposes.

### Prerequisites
- Python 3.8 or higher installed.
- `pip` package manager.

### Installation

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/your-username/ai-pet-food-formulator.git](https://github.com/your-username/ai-pet-food-formulator.git)
    cd ai-pet-food-formulator
    ```

2.  **Install required packages:**
    It's highly recommended to use a virtual environment.
    ```bash
    pip install -r requirements.txt
    ```
    *(You will need to create a `requirements.txt` file with: `pandas`, `numpy`, `scikit-learn`, `joblib`, `pygad`)*

3.  **(Optional) Retrain the models with your own data:**
    ```bash
    python train_model.py
    ```

4.  **Run the application:**
    ```bash
    python app_no_viz.py
    ```

## 🎯 Example: Running the Optimizer

In the application, you can use the "Inverse Designer" panel:
1.  Set a **Target Palatability** (e.g., 4.8).
2.  Set a **Max Budget** (e.g., \$600/ton).
3.  Click **"GENERATE FORMULATION"** .

The genetic algorithm will run in the background, and the resulting formulation will populate the input fields. You can then click "PREDICT" to see the AI's evaluation of the new recipe.

## 🔮 Future Work

- **Add more constraints:** Include limits on specific ingredient inclusions.
- **Deploy as a web app:** Use a framework like Streamlit or Flask for broader accessibility.
- **Improve the cost model:** Integrate real-time ingredient pricing data.
- **Add data visualization:** Show the GA's convergence or feature importance from the model.

## 📜 License

This project is licensed under the MIT License - see the `LICENSE` file for details.

## 🤝 Contact

**Sakif** - [Your LinkedIn Profile URL]

Project Link: [https://github.com/your-username/ai-pet-food-formulator](https://github.com/your-username/ai-pet-food-formulator)
