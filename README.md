K2 Exoplanet Classifier

This workspace contains a compact end-to-end pipeline for classifying K2/TESS/TOI exoplanet candidates.

Files of interest:
- `k2_pipeline.py` - single-file train + predict pipeline. Run `python k2_pipeline.py` to train (requires `k2_data.csv`). Use `--predict input.csv` to run predictions.
- `learn_k2.py` - a near-identical training script (non-CLI) demonstrating preprocessing, training, feature importance export, and REFUTED detector training.
- `k2_xgb_model.joblib` - (if present) saved model artifact created by training.
- `k2_refuted_logit.joblib` - REFUTED detector saved by training.
- `app.py` - minimal Streamlit web UI to upload CSVs and run predictions. Start with `streamlit run app.py`.
- `requirements.txt` - Python dependencies to install in a virtualenv.

Quick start:
1. Create a venv and install dependencies:

   python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt

2. Train the model (if you don't have a `k2_xgb_model.joblib`):

   python k2_pipeline.py

3. Run the web UI and upload CSVs for predictions:

   streamlit run app.py

Notes and suggested next steps:
- The current code trains on `k2_data.csv` and supports mapping common column aliases for other CSVs. It includes a conservative REFUTED fusion detector.
- There's no automated retrain-from-UI yet. Implementing that would require adding secure upload + background retrain endpoints and careful safeguards.
- Consider adding unit tests for mappings, adding a training status endpoint, and improving feature validation for uploaded CSVs.
