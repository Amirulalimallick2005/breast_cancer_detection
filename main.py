import streamlit as st
import pandas as pd
import numpy as np
import pickle

# Load model
@st.cache_resource
def load_model():
    with open('C:/Users/amiru/OneDrive/Documents/Desktop/fyf/model/breast_cancer_model.pkl', "rb") as file:
        return pickle.load(file)

# Load dataset to extract feature names
@st.cache_data
def load_features():
    df = pd.read_csv('C:/Users/amiru/OneDrive/Documents/Desktop/fyf/model/breast-cancers.csv')
    # Drop ID and target column
    features = df.drop(columns=["id", "diagnosis"]).columns.tolist()
    return features

model = load_model()
features = load_features()

# Streamlit app config
st.set_page_config(page_title="🎗️ Breast Cancer Prediction", layout="wide")
st.title("🎗️ Breast Cancer Diagnosis Predictor")
st.markdown("Enter all diagnostic parameters to predict **Benign (B)** or **Malignant (M)**.")

# Split features into columns for layout
n = len(features)
cols = st.columns(3)
input_data = []

# Auto-generate input fields
for i, feature in enumerate(features):
    with cols[i % 3]:
        val = st.number_input(f"{feature.replace('_', ' ').title()}", value=0.0)
        input_data.append(val)

# Convert input to NumPy array
input_array = np.array([input_data])

# Predict
if st.button("🔍 Predict Diagnosis"):
    try:
        prediction = model.predict(input_array)[0]
        proba = model.predict_proba(input_array)[0]

        label = "Malignant (M)" if prediction == 1 else "Benign (B)"
        st.markdown(f"""
        ### 🧪 Diagnosis: **{label}**
        - Malignant Probability: **{proba[1]*100:.2f}%**
        - Benign Probability: **{proba[0]*100:.2f}%**
        """)
    except Exception as e:
        st.error(f"⚠️ Prediction Error: {e}")

# Footer
st.markdown("---")
st.caption("📊 Model trained on 30 diagnostic features | Created by *Amirul Ali Mallick*")
