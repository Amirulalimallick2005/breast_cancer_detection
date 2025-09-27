"""
Dataset loading & preprocessing helpers.
Designed to work with sklearn breast cancer or a CSV with a target column.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
import joblib
import os

SCALER_PATH = "models/scaler.joblib"
FEATURES_PATH = "models/feature_names.npy"

def load_dataset(csv_path=None):
    """
    If csv_path is provided and exists, load it.
    Otherwise loads sklearn.datasets.load_breast_cancer sample dataset.
    """
    if csv_path and os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        return df
    else:
        from sklearn.datasets import load_breast_cancer
        data = load_breast_cancer()
        df = pd.DataFrame(data.data, columns=data.feature_names)
        df["target"] = data.target
        return df

def preprocess(df, target_col=None, save_scaler=True):
    """
    Basic preprocessing: impute numeric missing values with mean, separate X,y, scale features.
    Saves scaler and feature names for later serving.
    """
    df = df.copy()
    # Fill numeric missing values
    for c in df.columns:
        if df[c].dtype.kind in 'biufc':  # numeric
            df[c].fillna(df[c].mean(), inplace=True)
        else:
            df[c].fillna(df[c].mode().iloc[0] if not df[c].mode().empty else "", inplace=True)

    if target_col is None:
        if "target" in df.columns:
            target_col = "target"
        elif "diagnosis" in df.columns:
            target_col = "diagnosis"
        else:
            raise ValueError("No target column specified in preprocess() and no default found.")

    y = df[target_col].map(lambda v: 1 if str(v).lower() in ("m", "yes", "1", "true") else 0) if df[target_col].dtype == object else df[target_col]
    X = df.drop(columns=[target_col])

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    if save_scaler:
        os.makedirs("models", exist_ok=True)
        joblib.dump(scaler, SCALER_PATH)
        # save feature names order
        import numpy as np
        np.save(FEATURES_PATH, X.columns.values)

    return pd.DataFrame(X_scaled, columns=X.columns), pd.Series(y), scaler
