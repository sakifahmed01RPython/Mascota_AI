# train_model.py
import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, accuracy_score

def train_models():
    print("Loading data...")
    # Load your CSV
    try:
        df = pd.read_csv('pet_food_data_template.csv')
    except FileNotFoundError:
        print("Error: 'pet_food_data_template.csv' not found in the directory.")
        return

    # 1. Preprocessing
    # Remove rows where targets are missing (we can't train on empty targets)
    df = df.dropna(subset=['Palatability Score (Target)', 'Quality Grade (Target)'])
    
    # Map Quality Grades to Numbers for the Classifier
    grade_map = {'A': 2, 'B': 1, 'C': 0}
    df['Quality Target Encoded'] = df['Quality Grade (Target)'].map(grade_map)
    
    # Remove rows that didn't match the map (e.g. if someone typed "D")
    df = df.dropna(subset=['Quality Target Encoded'])

    # Define Features (X) and Targets (y)
    # We drop ID columns and Target columns
    feature_cols = [
        'Crude Protein (%)', 'Crude Oils and Fats (%)', 'Crude Fibre (%)', 
        'Crude Ash (%)', 'Calcium (%)', 'Phosphorus (%)', 'Energy (kcal/kg)', 
        'Moisture (%)', 'Cooking Temp (C)', 'Cooking Time (min)', 'Drying Temp (C)'
    ]
    
    X = df[feature_cols]
    y_reg = df['Palatability Score (Target)']
    y_clf = df['Quality Target Encoded']

    print(f"Training with {len(X)} data points...")

    # 2. Split Data (80% Train, 20% Test)
    X_train, X_test, y_reg_train, y_reg_test, y_clf_train, y_clf_test = train_test_split(
        X, y_reg, y_clf, test_size=0.2, random_state=42
    )

    # 3. Scaling
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # 4. Train Models (Random Forest)
    
    # -- Regressor (Palatability) --
    print("Training Palatability Model (Random Forest)...")
    reg_model = RandomForestRegressor(n_estimators=100, random_state=42)
    reg_model.fit(X_train_scaled, y_reg_train)
    
    # Check Regressor Accuracy
    reg_pred = reg_model.predict(X_test_scaled)
    rmse = np.sqrt(mean_squared_error(y_reg_test, reg_pred))
    print(f"Palatability RMSE: {rmse:.2f} (Lower is better)")

    # -- Classifier (Quality) --
    print("Training Quality Model (Random Forest)...")
    clf_model = RandomForestClassifier(n_estimators=100, random_state=42)
    clf_model.fit(X_train_scaled, y_clf_train)
    
    # Check Classifier Accuracy
    clf_pred = clf_model.predict(X_test_scaled)
    acc = accuracy_score(y_clf_test, clf_pred)
    print(f"Quality Accuracy: {acc*100:.2f}%")

    # 5. Save Artifacts
    print("Saving models to disk...")
    joblib.dump(reg_model, 'palatability_model.pkl')
    joblib.dump(clf_model, 'quality_model.pkl')
    joblib.dump(scaler, 'feature_scaler.pkl')
    joblib.dump(feature_cols, 'feature_names.pkl')
    
    print("--------------------------------------------------")
    print("Training Complete! You can now run the app.")

if __name__ == "__main__":
    train_models()