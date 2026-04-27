# train_unified.py
import pandas as pd
import numpy as np
import joblib
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import os
import re
import config

def clean_number(text):
    """Cleans '38-40%' to 39.0"""
    if pd.isna(text): return np.nan
    text = str(text).strip()
    text = text.replace('%', '').replace('kcals', '').replace('kcal', '').replace('mg', '').strip()
    range_match = re.match(r'(\d+\.?\d*)\s*-\s*(\d+\.?\d*)', text)
    if range_match:
        try:
            num1 = float(range_match.group(1))
            num2 = float(range_match.group(2))
            return (num1 + num2) / 2.0
        except ValueError: pass
    try: return float(text)
    except ValueError: return np.nan

def main():
    filename = 'wet_catfood_data.csv'
    if not os.path.exists(filename):
        print(f"Error: {filename} not found.")
        return

    print("Loading data...")
    df = pd.read_csv(filename)
    
    # 1. Get Feature Columns (Numerical Only)
    num_csv_cols = []
    for py_key, csv_header in config.FEATURE_MAP.items():
        if csv_header in df.columns:
            num_csv_cols.append(csv_header)
    
    print(f"Training on: {num_csv_cols}")
    
    # 2. Clean Data
    X = df[num_csv_cols].copy()
    for col in X.columns:
        X[col] = X[col].apply(clean_number)
    X = X.fillna(0).astype(float)

    # 3. Train KMeans
    print("Training KMeans...")
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    kmeans = KMeans(n_clusters=3, random_state=42)
    clusters = kmeans.fit_predict(X_scaled)

    # 4. Map Clusters to Grades
    df['Cluster'] = clusters
    first_col = num_csv_cols[0]
    cluster_means = df.groupby('Cluster')[first_col].mean()
    sorted_indices = cluster_means.sort_values().index
    
    grade_map = {
        sorted_indices[0]: 'C',
        sorted_indices[1]: 'B',
        sorted_indices[2]: 'A'
    }
    print(f"Grade Mapping: {grade_map}")

    # 5. SAVE EVERYTHING TO ONE FILE
    print("Saving Unified Model...")
    unified_data = {
        'model': kmeans,
        'scaler': scaler,
        'grade_map': grade_map,
        'features': num_csv_cols,      # CSV Headers used for training
        'py_keys': list(config.FEATURE_MAP.keys()), # Python keys for app
        'n_points': len(X)
    }
    
    joblib.dump(unified_data, 'unified_model.pkl')
    print("Saved to: unified_model.pkl")

if __name__ == "__main__":
    main()