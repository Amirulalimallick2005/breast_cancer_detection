"""
LIME and SHAP helpers.
We create a LIME explainer from training data and expose a function that
returns the explanation in a JSON-friendly format and also a matplotlib figure.
"""

import numpy as np
import joblib
from lime.lime_tabular import LimeTabularExplainer
import shap

def build_lime_explainer(train_X):
    """
    train_X: 2D numpy array or DataFrame of training features (unscaled or scaled consistently
    with what the model expects for explanation to make sense).
    """
    if hasattr(train_X, "values"):
        X = train_X.values
        feature_names = list(train_X.columns)
    else:
        X = np.array(train_X)
        feature_names = [f"f{i}" for i in range(X.shape[1])]

    explainer = LimeTabularExplainer(X, feature_names=feature_names, class_names=["benign", "malignant"], discretize_continuous=True)
    return explainer

def explain_with_lime(explainer, model_predict_proba, instance_array, num_features=10):
    """
    instance_array: 1D numpy array of features for the instance.
    model_predict_proba: function that accepts 2D array -> probabilities.
    Returns: exp.as_list() and a matplotlib figure
    """
    exp = explainer.explain_instance(instance_array, model_predict_proba, num_features=num_features)
    explanation_list = exp.as_list()
    fig = exp.as_pyplot_figure()  # requires matplotlib
    return explanation_list, fig

# SHAP (optional) - global explainability
def explain_with_shap(model, X_background, X_to_explain=None):
    explainer = shap.Explainer(model.predict, X_background)
    shap_values = explainer(X_to_explain if X_to_explain is not None else X_background)
    return shap_values
