#!/usr/bin/env python3
# k2_pipeline.py
# Inference pipeline for KOI/TOI CSVs with optional fusion.
# Safe alias mapping: each target takes only the first matching source column.

import argparse
import json
import math
import os
import sys
from typing import List, Dict, Any, Tuple

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

# ------------------------------
# Configuration and constants
# ------------------------------

# Expected model features (example set; adjust to match your trained model)
FEATURE_COLS = [
    'koi_period', 'koi_prad', 'koi_ror', 'koi_impact',
    'koi_steff', 'koi_srad', 'koi_smass'
]

# Column alias map for flexible CSVs; extend as needed
MAPPER: Dict[str, List[str]] = {
    'koi_period':      ['koi_period', 'period', 'orbital_period', 'pl_orbper', 'toi_period'],
    'koi_prad':        ['koi_prad', 'planet_radius', 'radius', 'pl_rade', 'toi_prad'],
    'koi_ror':         ['koi_ror', 'rp_rs', 'radius_ratio', 'pl_ratror'],
    'koi_impact':      ['koi_impact', 'impact', 'b', 'impact_parameter'],
    'koi_steff':       ['koi_steff', 'st_teff', 'teff'],
    'koi_srad':        ['koi_srad', 'st_rad', 'rstar', 'radius_star'],
    'koi_smass':       ['koi_smass', 'st_mass', 'mstar', 'mass_star'],
}

# Disposition label names used in outputs
LABELS = ['CANDIDATE', 'CONFIRMED', 'REFUTED']

# Dummy model parameters for illustration; replace with your real model load
MODEL_COEF = np.array([[0.2, 0.6, -0.1, -0.2, 0.05, -0.05, 0.1]])
MODEL_INTERCEPT = np.array([0.0])

# ------------------------------
# Utilities
# ------------------------------

def log(msg: str) -> None:
    print(msg, flush=True)

def softmax(z: np.ndarray) -> np.ndarray:
    e = np.exp(z - np.max(z, axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)

def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-x))

# ------------------------------
# Robust column mapping
# ------------------------------

def map_columns(df: pd.DataFrame, expected_cols: List[str]) -> pd.DataFrame:
    """
    Map input DataFrame columns to expected feature names using alias lists.
    If multiple aliases for a target are present, select the first match only.
    Missing features are filled with NaN.
    """
    colmap: Dict[str, str] = {}
    lower_cols = {c.lower(): c for c in df.columns}

    for tgt, aliases in MAPPER.items():
        for a in aliases:
            al = a.lower()
            if al in lower_cols:
                if tgt not in colmap:  # keep first match only
                    colmap[tgt] = lower_cols[al]
                break

    out = pd.DataFrame(index=df.index)
    for c in expected_cols:
        if c in colmap:
            out[c] = df[colmap[c]]
        elif c in df.columns:
            out[c] = df[c]
        else:
            out[c] = np.nan
    return out

def validate_koi_like(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    missing = [c for c in FEATURE_COLS if c not in df.columns]
    return (len(missing) == 0, missing)

# ------------------------------
# Model loading and inference
# ------------------------------

class SimpleModel:
    """
    Placeholder binary model that outputs P(CONFIRMED).
    Replace with your actual model deserialization and predict_proba.
    """
    def __init__(self):
        self.scaler = StandardScaler(with_mean=True, with_std=True)
        self.lr = LogisticRegression()
        # Fit a dummy scaler/model on zeros to initialize shapes; replace in real code
        X0 = np.zeros((10, len(FEATURE_COLS)))
        y0 = np.zeros(10)
        self.scaler.fit(X0)
        self.lr.coef_ = MODEL_COEF
        self.lr.intercept_ = MODEL_INTERCEPT
        self.lr.classes_ = np.array([0, 1])

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        Xv = X.fillna(X.mean(numeric_only=True)).values
        # In a real pipeline: Xs = self.scaler.transform(Xv)
        logits = Xv @ MODEL_COEF.T + MODEL_INTERCEPT  # shape (n,1)
        p1 = sigmoid(logits.ravel())
        return np.vstack([1 - p1, p1]).T  # columns: [P(0), P(1)]

# ------------------------------
# Fusion logic
# ------------------------------

def fuse_disposition(pred_label: str, prob_confirmed: float, threshold: float, candidate_only_flips: bool) -> str:
    """
    Flip to REFUTED if P(CONFIRMED) < (1 - threshold). Optionally only flip candidates.
    """
    if candidate_only_flips and pred_label != 'CANDIDATE':
        return pred_label
    if prob_confirmed < (1.0 - threshold):
        return 'REFUTED'
    return pred_label

# ------------------------------
# File prediction
# ------------------------------

def predict_file(path: str,
                 out_path: str,
                 enable_fusion: bool = True,
                 fuse_threshold: float = 0.93,
                 candidate_only_flips: bool = True) -> None:
    # Load CSV
    raw = pd.read_csv(path)
    # Remove comment rows if present (start with '#')
    if raw.columns[0].startswith('#') or (raw.columns[0] == raw.iloc[0, 0] and isinstance(raw.iloc[0, 0], str) and raw.iloc[0, 0].startswith('#')):
        # If header is polluted, reload with comment filter
        raw = pd.read_csv(path, comment='#')

    # Build features via mapping
    raw_aug = raw.copy()
    X_in = map_columns(raw_aug, FEATURE_COLS)

    ok, missing = validate_koi_like(X_in)
    if not ok:
        raise SystemExit(
            f"KOI file has no usable columns after mapping. Missing typical KOI fields: {missing}. "
            f"Re-export KOI/TOI as plain CSV with these columns."
        )

    # Load/instantiate model
    model = SimpleModel()

    # Predict
    probs = model.predict_proba(X_in)  # [:,1] is P(CONFIRMED)
    p_confirmed = probs[:, 1]
    pred = np.where(p_confirmed >= 0.5, 'CONFIRMED', 'CANDIDATE')

    out_df = raw.copy()
    out_df['Prediction'] = pred

    if enable_fusion:
        fused = []
        for pl, pc in zip(pred, p_confirmed):
            fused.append(fuse_disposition(pl, pc, fuse_threshold, candidate_only_flips))
        out_df['Fused_Prediction'] = fused
    else:
        out_df['Fused_Prediction'] = pred

    out_df.to_csv(out_path, index=False)
    log(f"Wrote predictions with fusion to {out_path}")

# ------------------------------
# Built-in dataset helpers
# ------------------------------

def default_koi_file() -> str:
    # Common default name; adjust if needed
    return 'koi_clean.csv'

def default_toi_file() -> str:
    return 'toi_data.csv'

# ------------------------------
# CLI
# ------------------------------

def main():
    p = argparse.ArgumentParser(description="K2 KOI/TOI prediction pipeline with fusion.")
    g = p.add_mutually_exclusive_group(required=False)
    g.add_argument('--predict-koi', action='store_true', help='Predict on default KOI file (koi_clean.csv)')
    g.add_argument('--predict-toi', action='store_true', help='Predict on default TOI file (toi_data.csv)')
    p.add_argument('--predict', type=str, default=None, help='Path to a CSV to predict')
    p.add_argument('--out', type=str, default='predictions.csv', help='Output CSV path')
    p.add_argument('--no-fusion', action='store_true', help='Disable fusion step')
    p.add_argument('--allow-all-flips', action='store_true', help='Allow fusion to flip any class (not only candidates)')
    p.add_argument('--fuse-threshold', type=float, default=0.93, help='Fusion threshold (0-1)')
    args = p.parse_args()

    path = None
    if args.predict is not None:
        path = args.predict
    elif args.predict_koi:
        path = default_koi_file()
    elif args.predict_toi:
        path = default_toi_file()

    if path is None:
        # Prefer KOI if present; else TOI
        if os.path.exists(default_koi_file()):
            path = default_koi_file()
        elif os.path.exists(default_toi_file()):
            path = default_toi_file()
        else:
            p.error("No input provided. Use --predict <file> or --predict-koi/--predict-toi with default filenames present.")

    out_path = args.out
    if out_path is None or out_path == 'predictions.csv':
        # auto name by input
        stem = os.path.splitext(os.path.basename(path))[0]
        out_path = f"{stem}_predictions.csv"

    predict_file(
        path,
        out_path,
        enable_fusion=not args.no_fusion,
        fuse_threshold=args.fuse_threshold,
        candidate_only_flips=not args.allow_all_flips
    )

if __name__ == '__main__':
    main()
