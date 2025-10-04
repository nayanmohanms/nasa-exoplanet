# backend/app.py
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional
import io
import numpy as np
import pandas as pd
import os
import sys

# Ensure we can import k2_pipeline from the parent (nasa) folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.abspath(os.path.join(BASE_DIR, ".."))
if PARENT not in sys.path:
    sys.path.insert(0, PARENT)

# Import your pipeline pieces
from k2_pipeline import SimpleModel, FEATURE_COLS  # adjust if your file path differs

app = FastAPI(title="K2 Exoplanet API", version="1.0.0")

# CORS: allow local UI during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model once
_model = SimpleModel()

class Candidate(BaseModel):
    koi_period: Optional[float] = None
    koi_prad: Optional[float] = None
    koi_ror: Optional[float] = None
    koi_impact: Optional[float] = None
    koi_steff: Optional[float] = None
    koi_srad: Optional[float] = None
    koi_smass: Optional[float] = None

@app.get("/health")
def health():
    return {"ok": True, "features": FEATURE_COLS}

@app.post("/predict")
def predict(c: Candidate, fuse_threshold: float = 0.93):
    # Build feature frame with missing values allowed
    row = {name: getattr(c, name) for name in FEATURE_COLS}
    if all(v is None for v in row.values()):
        raise HTTPException(status_code=400, detail="No features provided.")
    X = pd.DataFrame([row])
    p = _model.predict_proba(X)[:, 1][0]
    label = "CONFIRMED" if p >= 0.5 else "CANDIDATE"
    fused = "REFUTED" if p < (1.0 - fuse_threshold) else label
    return {
        "label": label,
        "fused_label": fused,
        "p_confirmed": float(p),
        "used_features": {k: (None if pd.isna(v) else float(v)) for k, v in X.iloc[0].items()},
    }

@app.post("/predict-file")
async def predict_file(file: UploadFile = File(...), fuse_threshold: float = 0.93):
    try:
        df = pd.read_csv(file.file)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read CSV: {e}")

    # Align features; absent columns become NaN
    X = pd.DataFrame({c: df[c] if c in df.columns else np.nan for c in FEATURE_COLS})
    p = _model.predict_proba(X)[:, 1]
    pred = np.where(p >= 0.5, "CONFIRMED", "CANDIDATE")
    fused = np.where(p < (1.0 - fuse_threshold), "REFUTED", pred)
    out = df.copy()
    out["Prediction"] = pred
    out["Fused_Prediction"] = fused

    buf = io.StringIO()
    out.to_csv(buf, index=False)
    buf.seek(0)
    return StreamingResponse(
        iter([buf.read()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=predictions.csv"},
    )
