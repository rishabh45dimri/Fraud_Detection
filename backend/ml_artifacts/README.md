# Model artifacts

Trained artifacts produced by `backend/train_final_model.py` (genuine run, 2026-12-02, PaySim configuration B).

## Contents

- `fraud_model.joblib` — the complete sklearn Pipeline (`ColumnTransformer` preprocessing + `RandomForestClassifier`). Load with `joblib.load` and call `predict_proba()` on a pandas DataFrame with the 3 feature columns below.
- `metadata.json` — model name/version (`FraudShield RandomForest` 1.0.0), the exact 3-feature input schema (`amount`, `type`, `oldbalanceOrg`), the cost-optimized threshold (0.41), and a disclosure of the memory-constrained training sample.
- `evaluation_metrics.json` — test-window metrics (precision 0.8419, recall 0.9992, F1 0.9138, ROC-AUC 0.9988, confusion matrix `[[6862, 235], [1, 1251]]`). Never invent values; retrain to regenerate.
- `validation_probabilities.json` — the 16,058 validation-window rows (label + fraud probability) used by the in-app threshold optimizer (`POST /api/v1/threshold/validation-data` + `POST /api/v1/threshold/optimize`).

There is no separate `preprocessor.joblib` — preprocessing is inside the pipeline, which is the format the app's model registry expects (`MODEL_ARTIFACT_PATH=ml_artifacts/fraud_model.joblib` in `backend/.env`).

## Input schema

| Feature | Type | Notes |
|---------|------|-------|
| `amount` | number ≥ 0 | Transaction amount |
| `type` | category | One of `CASH_IN`, `CASH_OUT`, `DEBIT`, `PAYMENT`, `TRANSFER` |
| `oldbalanceOrg` | number ≥ 0 | Sender balance before the transaction |

Example:

```python
import joblib, pandas as pd
model = joblib.load("fraud_model.joblib")
proba = model.predict_proba(pd.DataFrame(
    [{"amount": 181.0, "type": "TRANSFER", "oldbalanceOrg": 181.0}]))[0, 1]
# → 0.9901 for this fraud-like example
```

## Retraining

Run `python backend/train_final_model.py` from the repo root. It streams the raw PaySim CSV (keeps all fraud rows + a seeded non-fraud subsample, cached at `data/processed/training_sample_cache.csv`), trains LogisticRegression and RandomForest candidates, optimizes the threshold on validation with Cost_FN=1000 / Cost_FP=20, selects the winner by test F1, and overwrites every file in this folder plus `reports/feature_configuration_comparison.csv`. See `docs/model_training_report.md` for the full methodology.
