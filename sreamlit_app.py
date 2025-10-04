# streamlit_app.py
import streamlit as st
import pandas as pd
import numpy as np
import joblib
import shap

MODEL_FILE = "k2_xgb_model.joblib"
REFUTED_FILE = "k2_refuted_logit.joblib"

st.set_page_config(page_title="Exoplanet Classifier", layout="wide")
st.title("Exoplanet Catalog Classifier")

@st.cache_resource
def load_artifacts():
    art = joblib.load(MODEL_FILE)
    ref = joblib.load(REFUTED_FILE)
    return art, ref

def predict_df(df, enable_fusion=True, fuse_threshold=0.90, candidate_only=True):
    art, ref = load_artifacts()
    model = art["model"]; le = art["label_encoder"]; feats = art["feature_cols"]
    # best-effort column alignment (assume same mapping as code)
    from k2_pipeline import map_columns
    X_in = map_columns(df, feats)
    pred_enc = model.predict(X_in)
    pred = le.inverse_transform(pred_enc)
    # fusion
    fused = pred.copy()
    if enable_fusion:
        X_pp = model.named_steps["prep"].transform(X_in)
        p_ref = ref.predict_proba(X_pp)[:, 1]
        for i in range(len(fused)):
            if candidate_only and fused[i] != "CANDIDATE":
                continue
            if p_ref[i] >= fuse_threshold:
                fused[i] = "REFUTED"
    # SHAP (single-row for speed)
    clf = model.named_steps["clf"]
    explainer = shap.TreeExplainer(clf)
    X_pp = model.named_steps["prep"].transform(X_in)
    shap_vals = explainer.shap_values(X_pp)  # list for multiclass
    return pred, fused, shap_vals, X_in

uploaded = st.file_uploader("Upload a catalog CSV (K2/KOI/TOI)", type=["csv"])
col1, col2 = st.columns(2)
with col1:
    enable_fusion = st.checkbox("Enable REFUTED fusion", value=True)
with col2:
    fuse_threshold = st.slider("Fusion threshold", 0.5, 0.99, 0.90, 0.01)

if uploaded:
    df = pd.read_csv(uploaded)
    st.write("Preview:", df.head())
    pred, fused, shap_vals, X_in = predict_df(df, enable_fusion, fuse_threshold)
    out = df.copy()
    out["Prediction"] = pred
    out["Fused_Prediction"] = fused
    st.download_button("Download predictions", data=out.to_csv(index=False), file_name="predictions.csv", mime="text/csv")
    st.subheader("Row explanation (first row)")
    st.write("Pred:", pred[0], "Fused:", fused[0])
    st.write("Top contributing features (absolute SHAP):")
    # map to feature names shown to model (preprocessed order)
    art, _ = load_artifacts()
    names = art["num_cols"] + art["cat_cols"]
    # pick class index of predicted label
    model = art["model"]; le = art["label_encoder"]
    class_idx = list(le.classes_).index(pred[0])
    row_shap = shap_vals[class_idx][0]
    top_idx = np.argsort(np.abs(row_shap))[::-1][:10]
    st.dataframe(pd.DataFrame({
        "feature": [names[i] for i in top_idx],
        "shap_value": row_shap[top_idx]
    }))
else:
    st.info("Upload a CSV to begin.")
