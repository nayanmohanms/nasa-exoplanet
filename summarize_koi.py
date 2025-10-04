# summarize_koi.py
# Summarize predictions from koi_predictions.csv

import pandas as pd

# Read only the two columns needed; fallback to full read if needed
try:
    df = pd.read_csv('koi_predictions.csv', usecols=['Prediction','Fused_Prediction'])
except Exception:
    df = pd.read_csv('koi_predictions.csv')

# Ensure required columns exist
for col in ['Prediction','Fused_Prediction']:
    if col not in df.columns:
        raise SystemExit(f"Missing column: {col} in koi_predictions.csv")

# Compute counts
by_fused = df['Fused_Prediction'].value_counts(dropna=False).to_dict()
by_pred  = df['Prediction'].value_counts(dropna=False).to_dict()
flips = int((df['Prediction'] != df['Fused_Prediction']).sum())

# Save a compact summary CSV
pd.DataFrame([
    {'metric':'flips','value':flips},
    {'metric':'by_fused','value':by_fused},
    {'metric':'by_pred','value':by_pred},
]).to_csv('koi_summary.csv', index=False)

# Also write a small sample of flipped rows for quick inspection
flipped_sample = df[df['Prediction'] != df['Fused_Prediction']].head(50)
if not flipped_sample.empty:
    flipped_sample.to_csv('koi_flips_sample.csv', index=False)

print(f"flips: {flips} | fused: {by_fused} | pred: {by_pred}")
