# learn_k2.py
# End-to-end K2 pipeline with conservative REFUTED fusion:
# - Trim comments for memory-safe loading
# - Select and engineer features
# - Robust preprocessing (impute + encode)
# - Oversample rare classes inside pipeline
# - Train XGBoost classifier
# - Metrics: accuracy, full report, confusion matrix
# - Export feature importance
# - Save model + label encoder + schema
# - Train conservative REFUTED one-vs-rest detector and report fused metrics

import os
import json
import pandas as pd
import numpy as np
from typing import List

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OrdinalEncoder, LabelEncoder
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier
import joblib

from imblearn.pipeline import Pipeline as ImbPipeline
from imblearn.over_sampling import RandomOverSampler

# ----------------------------
# Config
# ----------------------------
RAW_FILE = "k2_data.csv"
TRIMMED_FILE = "k2_data_trimmed.csv"
MODEL_FILE = "k2_xgb_model.joblib"
FEATURE_IMPORTANCE_CSV = "k2_feature_importance.csv"
CLASS_MAPPING_JSON = "k2_label_mapping.json"
REFUTED_DETECTOR_FILE = "k2_refuted_logit.joblib"

# Fusion controls
ENABLE_FUSION = True            # set False to skip fusion; detector still saved
FUSE_THRESHOLD = 0.90           # only flip when detector is very confident
CANDIDATE_ONLY_FLIPS = True     # only allow flipping when main model predicted CANDIDATE

LABEL_COL = "disposition"

# Target columns to use if present
WANTED_COLS = [
    # label
    "disposition",
    # baseline/meta
    "sy_snum","sy_pnum","sy_mnum","cb_flag","disc_year","discoverymethod","disc_facility",
    # detection flags
    "tran_flag","rv_flag","ttv_flag","pl_controv_flag",
    # orbital/geometry
    "pl_orbper","pl_orbsmax","pl_imppar","pl_ratror",
    # planet size/mass/density
    "pl_rade","pl_radj","pl_masse","pl_massj","pl_dens",
    # eccentricity/angles/time
    "pl_orbeccen","pl_orbtper","pl_orblper",
    # stellar context
    "st_teff","st_rad","st_mass","st_logg","st_met","st_dens",
]

CAT_COLS_BASE = ["discoverymethod","disc_facility"]  # categorical if present

# ----------------------------
# Utilities
# ----------------------------
def trim_comments(input_path: str, output_path: str):
    with open(input_path, "r", encoding="utf-8", errors="ignore") as fin, \
         open(output_path, "w", encoding="utf-8") as fout:
        for line in fin:
            if line.startswith("#"):
                continue
            fout.write(line)
    print(f"Wrote trimmed file: {output_path}")

def select_existing_columns(df_head: pd.DataFrame, wanted: List[str]) -> List[str]:
    return [c for c in df_head.columns if c in wanted]

def safe_log(x):
    return np.log1p(np.clip(x, a_min=0, a_max=None))

def add_engineered_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # 1) Estimated Rp/Rs heuristic
    if "pl_rade" in df.columns and "st_rad" in df.columns:
        df["feat_rp_over_rs_est"] = pd.to_numeric(df["pl_rade"], errors="coerce") / df["st_rad"].replace(0, np.nan)

    # 2) Planet vs star density ratio
    if "pl_dens" in df.columns and "st_dens" in df.columns:
        df["feat_pl_to_star_dens_ratio"] = pd.to_numeric(df["pl_dens"], errors="coerce") / df["st_dens"].replace(0, np.nan)

    # 3) Log transforms for skewed numeric features
    for col in ["pl_orbper","pl_orbsmax","st_teff","st_rad","st_mass","pl_masse","pl_massj","pl_rade","pl_radj","pl_dens"]:
        if col in df.columns:
            df[f"feat_log_{col}"] = safe_log(pd.to_numeric(df[col], errors="coerce"))

    # 4) High eccentricity flag
    if "pl_orbeccen" in df.columns:
        ecc = pd.to_numeric(df["pl_orbeccen"], errors="coerce")
        df["feat_high_ecc_flag"] = (ecc > 0.3).astype("Int64").fillna(0).astype(int)

    # 5) Detection synergy
    for f in ["tran_flag","rv_flag","ttv_flag"]:
        if f in df.columns:
            df[f] = pd.to_numeric(df[f], errors="coerce")
    if "tran_flag" in df.columns and "rv_flag" in df.columns:
        df["feat_tran_and_rv"] = ((df["tran_flag"] == 1) & (df["rv_flag"] == 1)).astype(int)

    # 6) Star compactness proxy
    if "st_mass" in df.columns and "st_rad" in df.columns:
        df["feat_star_mass_to_radius"] = pd.to_numeric(df["st_mass"], errors="coerce") / df["st_rad"].replace(0, np.nan)

    # 7) Period vs semi-major axis proxy
    if "pl_orbper" in df.columns and "pl_orbsmax" in df.columns:
        df["feat_period_per_smax"] = pd.to_numeric(df["pl_orbper"], errors="coerce") / df["pl_orbsmax"].replace(0, np.nan)

    return df

# ----------------------------
# 1) Trim and load
# ----------------------------
if not os.path.exists(RAW_FILE):
    raise SystemExit(f"File not found: {RAW_FILE}")

trim_comments(RAW_FILE, TRIMMED_FILE)

df_head = pd.read_csv(TRIMMED_FILE, nrows=3)
keep_cols = select_existing_columns(df_head, WANTED_COLS)
if LABEL_COL not in keep_cols:
    raise SystemExit(f"{LABEL_COL} not found after trimming. Verify your CSV header.")
print("Keeping columns:", keep_cols)

df = pd.read_csv(TRIMMED_FILE, usecols=keep_cols)
print("Loaded shape:", df.shape)
print("Columns:", df.columns.tolist())

# ----------------------------
# 2) Clean + engineer
# ----------------------------
df = df.dropna(subset=[LABEL_COL]).reset_index(drop=True)
df = add_engineered_features(df)

feature_cols = [c for c in df.columns if c != LABEL_COL]
cat_cols = [c for c in CAT_COLS_BASE if c in feature_cols]
num_cols = [c for c in feature_cols if c not in cat_cols]

print(f"Total features: {len(feature_cols)} | Numeric: {len(num_cols)} | Categorical: {len(cat_cols)}")

# ----------------------------
# 3) Label encoding
# ----------------------------
le = LabelEncoder()
y_enc = le.fit_transform(df[LABEL_COL])
X = df[feature_cols].copy()

print("Classes mapping:", dict(zip(le.classes_, le.transform(le.classes_))))

# ----------------------------
# 4) Preprocess
# ----------------------------
numeric_tf = Pipeline(steps=[("imputer", SimpleImputer(strategy="most_frequent"))])
categorical_tf = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1))
])

preprocess = ColumnTransformer(
    transformers=[
        ("num", numeric_tf, num_cols),
        ("cat", categorical_tf, cat_cols),
    ],
    remainder="drop"
)

# ----------------------------
# 5) Split
# ----------------------------
X_train, X_test, y_train_enc, y_test_enc = train_test_split(
    X, y_enc, test_size=0.2, random_state=42, stratify=y_enc
)

# ----------------------------
# 6) Model with oversampling + XGBoost
# ----------------------------
sampler = RandomOverSampler(random_state=42)
xgb = XGBClassifier(
    n_estimators=900,
    max_depth=6,
    learning_rate=0.04,
    subsample=0.9,
    colsample_bytree=0.9,
    reg_lambda=1.0,
    reg_alpha=0.0,
    random_state=42,
    tree_method="hist",
    n_jobs=-1,
)

model = ImbPipeline(steps=[
    ("prep", preprocess),
    ("samp", sampler),
    ("clf", xgb),
])

# ----------------------------
# 7) Train main model
# ----------------------------
model.fit(X_train, y_train_enc)

# ----------------------------
# 8) Predict + metrics
# ----------------------------
pred_enc = model.predict(X_test)
pred = le.inverse_transform(pred_enc)
y_test = le.inverse_transform(y_test_enc)

print("\nAccuracy:", accuracy_score(y_test, pred))
print("\nReport:\n", classification_report(y_test, pred, zero_division=0))

labels_order = ["CONFIRMED","CANDIDATE","FALSE POSITIVE","REFUTED"]
cm = confusion_matrix(y_test, pred, labels=labels_order)
cm_df = pd.DataFrame(
    cm,
    index=[f"true_{l}" for l in labels_order],
    columns=[f"pred_{l}" for l in labels_order]
)
print("\nConfusion matrix:\n", cm_df)

# ----------------------------
# 9) Feature importance export
# ----------------------------
try:
    Xt_train = model.named_steps["prep"].transform(X_train)
    clf = model.named_steps["clf"]
    if hasattr(clf, "feature_importances_"):
        importances = clf.feature_importances_
        # ColumnTransformer order is exactly [num_cols] + [cat_cols] with OrdinalEncoder -> one column per cat feature.
        transformed_feature_names = num_cols + cat_cols
        if len(importances) == len(transformed_feature_names):
            fi_df = pd.DataFrame({"feature": transformed_feature_names, "importance": importances})
            fi_df = fi_df.sort_values("importance", ascending=False)
            fi_df.to_csv(FEATURE_IMPORTANCE_CSV, index=False)
            print(f"\nSaved feature importance to {FEATURE_IMPORTANCE_CSV}")
        else:
            print("\nSkipped feature importance export (shape mismatch).")
    else:
        print("\nClassifier has no feature_importances_.")
except Exception as e:
    print("\nFeature importance export skipped:", e)

# ----------------------------
# 10) Save model + encoder + schema
# ----------------------------
artifact = {
    "model": model,
    "label_encoder": le,
    "feature_cols": feature_cols,
    "cat_cols": cat_cols,
    "num_cols": num_cols,
    "labels": list(le.classes_)
}
joblib.dump(artifact, MODEL_FILE)
print(f"Saved model to {MODEL_FILE}")

with open(CLASS_MAPPING_JSON, "w", encoding="utf-8") as f:
    json.dump({"classes": list(le.classes_)}, f, indent=2)
print(f"Saved class mapping to {CLASS_MAPPING_JSON}")

# ----------------------------
# 11) REFUTED one-vs-rest detector + conservative fusion
# ----------------------------
print("\nTraining REFUTED detector and computing conservative fused metrics...")
y_refuted_bin = (df[LABEL_COL] == "REFUTED").astype(int).values

# Fit preprocessing on full data for detector
preprocess.fit(X)
X_all_pp = preprocess.transform(X)

refuted_clf = LogisticRegression(
    max_iter=3000,
    class_weight="balanced",
    solver="lbfgs",
    C=0.2,  # stronger regularization to tame spurious highs
)
refuted_clf.fit(X_all_pp, y_refuted_bin)
joblib.dump(refuted_clf, REFUTED_DETECTOR_FILE)
print(f"Saved REFUTED detector to {REFUTED_DETECTOR_FILE}")

if ENABLE_FUSION:
    # Conservative fusion on the same test split (CANDIDATE-only flips at 0.90 threshold)
    X_test_pp = preprocess.transform(X_test)
    p_ref = refuted_clf.predict_proba(X_test_pp)[:, 1]
    fused_pred = pred.copy()

    for i in range(len(fused_pred)):
        if CANDIDATE_ONLY_FLIPS and fused_pred[i] != "CANDIDATE":
            continue
        if p_ref[i] >= FUSE_THRESHOLD:
            fused_pred[i] = "REFUTED"

    print("\nFusion Accuracy (conservative):", accuracy_score(y_test, fused_pred))
    print("\nFusion Report (conservative):\n", classification_report(y_test, fused_pred, zero_division=0))
    cm_fused = confusion_matrix(y_test, fused_pred, labels=labels_order)
    cm_fused_df = pd.DataFrame(
        cm_fused,
        index=[f"true_{l}" for l in labels_order],
        columns=[f"pred_{l}" for l in labels_order]
    )
    print("\nFusion Confusion matrix (conservative):\n", cm_fused_df)
else:
    print("\nFusion disabled. Detector artifact saved; baseline metrics reported above.")
