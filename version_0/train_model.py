# train_model.py
import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, accuracy_score
import os

def train_models():
    filename = 'pet_food_data_template.csv'
    
    if not os.path.exists(filename):
        print(f"Error: {filename} not found. Please run the template generator first.")
        return

    print("Loading data...")
    try:
        df = pd.read_csv(filename)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    # 1. Preprocessing
    # Remove rows where targets are missing
    df = df.dropna(subset=['Palatability Score (Target)', 'Quality Grade (Target)'])
    
    # Map Quality Grades to Numbers (A=2, B=1, C=0)
    grade_map = {'A': 2, 'B': 1, 'C': 0}
    df['Quality Target Encoded'] = df['Quality Grade (Target)'].map(grade_map)
    
    # Remove rows that didn't match the map (e.g., typos)
    df = df.dropna(subset=['Quality Target Encoded'])

    # Define Features (X) - Ensure these match your CSV headers exactly
    feature_cols = [
        'Crude Protein (%)', 
        'Crude Oils and Fats (%)', 
        'Crude Fibre (%)', 
        'Crude Ash (%)', 
        'Calcium (%)', 
        'Phosphorus (%)', 
        'Energy (kcal/kg)', 
        'Moisture (%)', 
        'Cooking Temp (C)', 
        'Cooking Time (min)', 
        'Drying Temp (C)'
    ]
    
    # Check if all features exist in CSV
    missing_features = [f for f in feature_cols if f not in df.columns]
    if missing_features:
        print(f"Error: The following columns are missing from your CSV: {missing_features}")
        return

    X = df[feature_cols]
    y_reg = df['Palatability Score (Target)']
    y_clf = df['Quality Target Encoded']

    print(f"Dataset prepared. Total rows: {len(X)}")

    # 2. Split Data
    # X_train is DEFINED HERE
    X_train, X_test, y_reg_train, y_reg_test, y_clf_train, y_clf_test = train_test_split(
        X, y_reg, y_clf, test_size=0.2, random_state=42
    )

    print(f"Training set size: {len(X_train)} rows")

    # 3. Scaling
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # 4. Train Models (Random Forest)
    
    # -- Regressor (Palatability) --
    print("Training Palatability Model...")
    reg_model = RandomForestRegressor(n_estimators=100, random_state=42)
    reg_model.fit(X_train_scaled, y_reg_train)
    
    # Evaluate
    reg_pred = reg_model.predict(X_test_scaled)
    rmse = np.sqrt(mean_squared_error(y_reg_test, reg_pred))
    print(f"Palatability RMSE: {rmse:.2f}")

    # -- Classifier (Quality) --
    print("Training Quality Model...")
    clf_model = RandomForestClassifier(n_estimators=100, random_state=42)
    clf_model.fit(X_train_scaled, y_clf_train)
    
    # Evaluate
    clf_pred = clf_model.predict(X_test_scaled)
    acc = accuracy_score(y_clf_test, clf_pred)
    print(f"Quality Accuracy: {acc*100:.2f}%")

    # 5. Save Artifacts
    print("Saving models to disk...")
    joblib.dump(reg_model, 'palatability_model.pkl')
    joblib.dump(clf_model, 'quality_model.pkl')
    joblib.dump(scaler, 'feature_scaler.pkl')
    joblib.dump(feature_cols, 'feature_names.pkl')
    
    # 6. Save Metadata (The Data Count)
    # We use len(X_train) because that is how many points were actually used to teach the model
    metadata = {
        'n_data_points': len(X_train), 
        'model_version': '1.0',
        'last_trained_on': len(df) # Total rows in file
    }
    joblib.dump(metadata, 'model_metadata.pkl')
    
    print("--------------------------------------------------")
    print(f"Training Complete! Model trained on {len(X_train)} data points.")
    print("You can now run 'app.py'")

if __name__ == "__main__":
    train_models()
