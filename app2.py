import streamlit as st
import pandas as pd
import numpy as np
import lime
import lime.lime_tabular
import joblib
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler

# 🎯 Load Data and Model
df = pd.read_csv("C:/Users/amiru/OneDrive/Documents/Desktop/fyf/data/Processed_breast_cancers.csv")
X = df.drop("diagnosis", axis=1)
y = df["diagnosis"]
feature_names = X.columns.tolist()
class_names = ['Benign', 'Malignant']

# 📊 Scaling
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 🧠 Load Stacking Model (full StackingClassifier)
try:
    stacking_model = joblib.load("C:/Users/amiru/OneDrive/Documents/Desktop/fyf/model/Stacking_models.pkl")
except ValueError as e:
    if "BitGenerator" in str(e):
        import numpy.random
        numpy.random.__BitGenerator = numpy.random.Generator
        numpy.random.__MT19937 = numpy.random.MT19937
        stacking_model = joblib.load("C:/Users/amiru/OneDrive/Documents/Desktop/fyf/model/Stacking_models.pkl")
    else:
        raise e

# 🔍 LIME Explainer
lime_explainer = lime.lime_tabular.LimeTabularExplainer(
    training_data=np.array(X),
    feature_names=feature_names,
    class_names=class_names,
    discretize_continuous=True,
    mode='classification'
)

# 🖼 Streamlit UI
st.set_page_config(page_title="Breast Cancer Prediction", layout="wide")
st.title("🔬 Breast Cancer Prediction & LIME Explanation")

st.markdown("### 🧪 Enter Feature Values:")

# 📥 User Inputs
user_input = []
cols = st.columns(3)
for i, feature in enumerate(feature_names):
    with cols[i % 3]:
        val = st.number_input(f"{feature}", value=float(X[feature].mean()), format="%.4f")
        user_input.append(val)

if st.button("🔍 Predict & Explain"):
    instance = pd.DataFrame([user_input], columns=feature_names)

    # Scale input
    instance_scaled = scaler.transform(instance)

    # Prediction
    proba = stacking_model.predict_proba(instance_scaled)[0]
    pred = np.argmax(proba)
    pred_class_name = class_names[pred]

    st.write(f"## 🎯 Prediction: {pred_class_name}")
 


    # LIME Explanation
    sample_x = instance.iloc[0].values
    exp = lime_explainer.explain_instance(
        data_row=sample_x,
        predict_fn=lambda x: stacking_model.predict_proba(scaler.transform(x)),
        num_features=10,
        labels=[pred]
    )

    lime_label = pred if pred in exp.available_labels() else exp.available_labels()[0]

    fig = exp.as_pyplot_figure(label=lime_label)
    st.pyplot(fig)

    with st.expander("📄 See Feature Contribution Table"):
        st.table(pd.DataFrame(exp.as_list(label=lime_label), columns=["Feature", "Weight"]))
