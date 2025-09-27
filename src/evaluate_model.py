"""
Evaluate saved classifiers on holdout set.
Useful to validate saved .pkl files.
"""

import joblib
from src.preprocessing import load_dataset, preprocess
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

def evaluate(model_path="models/stacking_model.pkl", csv_path=None):
    df = load_dataset(csv_path)
    X, y, scaler = preprocess(df, save_scaler=False)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = joblib.load(model_path)
    preds = model.predict(X_test)
    print("Accuracy:", accuracy_score(y_test, preds))
    print(classification_report(y_test, preds))

if __name__ == "__main__":
    evaluate()
