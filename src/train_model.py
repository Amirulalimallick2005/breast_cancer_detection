"""
Train a stacking ensemble and save model artifacts.
We assume preprocess has been run or we call it here.
"""

import joblib
import os
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, StackingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import xgboost as xgb
from preprocessing import load_dataset, preprocess


MODEL_PATH = "C:/Users/amiru/OneDrive/Documents/Desktop/fyf/model/Stacking_models.pkl"

def build_and_train(csv_path=None, target_col=None):
    df = load_dataset(csv_path)
    X, y, scaler = preprocess(df, target_col=target_col, save_scaler=True)

    # Train/test split for quick evaluation (we'll train on full set for final model)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    estimators = [
        ("rf", RandomForestClassifier(n_estimators=200, random_state=42)),
        ("gb", GradientBoostingClassifier(n_estimators=200, random_state=42)),
        ("xgb", xgb.XGBClassifier(use_label_encoder=False, eval_metric="logloss", verbosity=0))
    ]
    final_estimator = LogisticRegression(max_iter=2000)
    stack = StackingClassifier(estimators=estimators, final_estimator=final_estimator, cv=5, n_jobs=-1, passthrough=False)

    stack.fit(X_train, y_train)
    preds = stack.predict(X_test)
    print("Test accuracy:", accuracy_score(y_test, preds))
    print(classification_report(y_test, preds))

    os.makedirs("models", exist_ok=True)
    joblib.dump(stack, MODEL_PATH)
    print("Saved stacking model to", MODEL_PATH)
    return stack

if __name__ == "__main__":
    build_and_train()
