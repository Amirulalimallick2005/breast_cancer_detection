# app.py
import os
import time
import json
import hashlib
import joblib
import numpy as np
import pandas as pd
import streamlit as st
from lime.lime_tabular import LimeTabularExplainer

# ---- On/Off-chain helpers (your modules) ----
from integration.offchain import generate_key, encrypt_json, save_local, hash_ciphertext
from integration.onchain import add_record_onchain

# =================== CONFIG ===================
st.set_page_config(page_title="Breast Cancer — Private & Explainable", layout="wide")

# Absolute paths you showed earlier
DATA_PATH = "C:/Users/amiru/OneDrive/Documents/Desktop/fyf/data/Processed_breast_cancers.csv"
MODEL_PATH = "C:/Users/amiru/OneDrive/Documents/Desktop/fyf/model/breast_cancer_model.pkl"

MODEL_VERSION = "v1.0"
PATIENT_SALT = os.getenv("PATIENT_SALT", "dev_salt")  # put a secret in .env for prod

# EXACT feature names used during training (match your CSV header/model)
ORIGINAL_FEATURES = [
    'radius_mean', 'texture_mean', 'perimeter_mean', 'area_mean', 'smoothness_mean',
    'compactness_mean', 'concavity_mean', 'concave points_mean', 'symmetry_mean', 'fractal_dimension_mean',
    'radius_se', 'texture_se', 'perimeter_se', 'area_se', 'smoothness_se',
    'compactness_se', 'concavity_se', 'concave points_se', 'symmetry_se', 'fractal_dimension_se',
    'radius_worst', 'texture_worst', 'perimeter_worst', 'area_worst', 'smoothness_worst',
    'compactness_worst', 'concavity_worst', 'concave points_worst', 'symmetry_worst', 'fractal_dimension_worst'
]

PRETTY_NAMES = {
    'radius_mean': 'Mean Radius',
    'texture_mean': 'Mean Texture',
    'perimeter_mean': 'Mean Perimeter',
    'area_mean': 'Mean Area',
    'smoothness_mean': 'Mean Smoothness',
    'compactness_mean': 'Mean Compactness',
    'concavity_mean': 'Mean Concavity',
    'concave points_mean': 'Mean Concave Points',
    'symmetry_mean': 'Mean Symmetry',
    'fractal_dimension_mean': 'Mean Fractal Dimension',
    'radius_se': 'Radius Error',
    'texture_se': 'Texture Error',
    'perimeter_se': 'Perimeter Error',
    'area_se': 'Area Error',
    'smoothness_se': 'Smoothness Error',
    'compactness_se': 'Compactness Error',
    'concavity_se': 'Concavity Error',
    'concave points_se': 'Concave Points Error',
    'symmetry_se': 'Symmetry Error',
    'fractal_dimension_se': 'Fractal Dimension Error',
    'radius_worst': 'Worst Radius',
    'texture_worst': 'Worst Texture',
    'perimeter_worst': 'Worst Perimeter',
    'area_worst': 'Worst Area',
    'smoothness_worst': 'Worst Smoothness',
    'compactness_worst': 'Worst Compactness',
    'concavity_worst': 'Worst Concavity',
    'concave points_worst': 'Worst Concave Points',
    'symmetry_worst': 'Worst Symmetry',
    'fractal_dimension_worst': 'Worst Fractal Dimension'
}

# =================== LOAD DATA/MODEL ===================
@st.cache_resource
def _load_assets():
    df_train = pd.read_csv(DATA_PATH)  # must contain ORIGINAL_FEATURES
    model = joblib.load(MODEL_PATH)    # must support predict_proba
    return df_train, model

df_train, model = _load_assets()

# =================== LIME EXPLAINER ===================
# Use the exact features the model saw during training
explainer = LimeTabularExplainer(
    training_data=df_train[ORIGINAL_FEATURES].values,
    feature_names=ORIGINAL_FEATURES,
    class_names=["Benign", "Malignant"],
    mode="classification",
    discretize_continuous=True
)

# =================== UI ===================
st.title("🔬 Breast Cancer Detection — Private & Explainable")

with st.form("predict_form", clear_on_submit=False):
    st.subheader("Enter 30 Features")
    cols = st.columns(3)
    user_vals = {}
    for i, feat in enumerate(ORIGINAL_FEATURES):
        with cols[i % 3]:
            default_val = float(df_train[feat].mean()) if feat in df_train.columns else 0.0
            user_vals[feat] = st.number_input(PRETTY_NAMES[feat], value=default_val, format="%.6f")

    patient_id = st.text_input("Patient ID (not stored on-chain; only salted & hashed)")
    submitted = st.form_submit_button("🔍 Predict & Securely Log")

if submitted:
    try:
        # -------- Prepare input for model (keep ORIGINAL feature names) --------
        df_in = pd.DataFrame([user_vals], columns=ORIGINAL_FEATURES)

        # If the model exposes feature_names_in_, follow that order strictly
        model_features = list(getattr(model, "feature_names_in_", ORIGINAL_FEATURES))
        # Add any missing columns expected by the model (safety)
        for f in model_features:
            if f not in df_in.columns:
                df_in[f] = 0.0
        df_in = df_in[model_features]

        # -------------------- Predict --------------------
        proba = model.predict_proba(df_in)[0]
        pred_idx = int(np.argmax(proba))
        label = "Malignant" if pred_idx == 1 else "Benign"
        confidence = float(proba[pred_idx])

        st.success(f"Prediction: {label}  (Confidence: {confidence*100:.2f}%)")
        st.write(f"🔵 Benign Probability: {proba[0]:.4f}")
        st.write(f"🔴 Malignant Probability: {proba[1]:.4f}")

        # -------------------- LIME -----------------------
        exp = explainer.explain_instance(
            data_row=df_in.iloc[0].values,
            predict_fn=model.predict_proba,
            num_features=10
        )
        lime_label = list(exp.local_exp.keys())[0]
        fig = exp.as_pyplot_figure(label=lime_label)
        st.pyplot(fig)
        with st.expander("📄 Feature Contribution Table"):
            st.table(pd.DataFrame(exp.as_list(label=lime_label), columns=["Feature", "Weight"]))

        # -------------------- Build payload ----------------
        salted = (patient_id or "anonymous") + PATIENT_SALT
        patient_hash_hex = hashlib.sha256(salted.encode()).hexdigest()  # 64 hex chars (no 0x)
        payload = {
            "patient_hash": "0x" + patient_hash_hex,
            "prediction": label,
            "probabilities": {"Benign": float(proba[0]), "Malignant": float(proba[1])},
            "model_version": MODEL_VERSION,
            "timestamp": int(time.time()),
            "features": user_vals  # keep ORIGINAL feature names
        }

        # -------------------- Encrypt & save ---------------
        key = generate_key()
        if not key:
            st.error("❌ Encryption key generation failed.")
            st.stop()

        enc = encrypt_json(payload, key)
        if enc is None:
            st.error("❌ Encryption failed (encrypt_json returned None).")
            st.stop()

        uri = save_local(enc)  # e.g., a file path like "encrypted/record_...json"
        if not uri:
            st.error("❌ Failed to save encrypted payload (save_local returned None).")
            st.stop()

        rec_hash_bytes = hash_ciphertext(enc)
        if rec_hash_bytes is None or not isinstance(rec_hash_bytes, (bytes, bytearray)):
            st.error("❌ Hashing failed (hash_ciphertext did not return bytes).")
            st.stop()

        record_hash_hex = "0x" + rec_hash_bytes.hex()

        # -------------------- On-chain store ----------------
        # add_record_onchain(patient_hash_hex, record_hash_hex, uri, model_version)
        tx_hash, receipt = add_record_onchain(
            patient_hash_hex="0x" + patient_hash_hex,
            record_hash_hex=record_hash_hex,
            uri=str(uri),
            model_version=MODEL_VERSION
        )

        st.info("🔐 Save this decryption key securely. It is shown only once.")
        try:
            st.code(key.hex(), language="text")
        except Exception:
            # In case key is not bytes
            st.code(str(key), language="text")

        st.success("✅ Anchored on-chain")
        st.write("Transaction hash:", tx_hash)
        st.write("Record hash:", record_hash_hex)
        st.write("Encrypted payload location:", uri)

    except Exception as e:
        st.error(f"Error: {e}")
